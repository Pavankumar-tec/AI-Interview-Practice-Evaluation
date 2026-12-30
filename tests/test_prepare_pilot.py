"""Exercise the isolated pilot generator without importing the application."""

import csv
from html import unescape
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("prepare_pilot", ROOT / "scripts" / "prepare_pilot.py")
pilot = module_from_spec(spec)
spec.loader.exec_module(pilot)


class PacketTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.out = Path(directory.name)
        data = ROOT / "data"
        bank = json.loads((data / "concepts.json").read_text(encoding="utf-8"))
        self.packs = {pack["id"]: pack for pack in bank}
        lines = (data / "pilot.draft.jsonl").read_text(encoding="utf-8").splitlines()
        self.samples = [json.loads(line) for line in lines]

    def test_blind_complete_packets_in_different_orders(self):
        root = pilot.prepare(self.out, 1)
        samples = {item["sample_id"]: item for item in self.samples}
        orders = []
        for reviewer, other in (("reviewer_1", "reviewer_2"), ("reviewer_2", "reviewer_1")):
            sheet = root / reviewer / "worksheet.csv"
            with sheet.open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            order = [row["sample_id"] for row in rows]
            orders.append(order)
            self.assertCountEqual(order, list(samples))
            self.assertNotEqual(order, list(samples))
            guide = (root / reviewer / "guide.html").read_text(encoding="utf-8")
            pages = re.findall(r'<article id="([^"]+)">(.*?)</article>', guide, re.S)
            self.assertEqual([sid for sid, _ in pages], order)
            combined = (sheet.read_text(encoding="utf-8") + guide).lower()
            for word in (other, other.replace("_", " "), "synthetic", "source_type",
                         "provenance", "evaluation", "expected_grade"):
                self.assertNotIn(word, combined)
            for row, (sid, page) in zip(rows, pages):
                sample = samples[sid]
                pack, stage = self.packs[sample["concept_id"]], sample["stage"]
                self.assertEqual(row["reviewer_id"], reviewer)
                self.assertEqual(row["answer"], sample["answer"])
                self.assertEqual(row["question"], pack[stage])
                self.assertEqual(row["reference_material"], pack["lesson"])
                self.assertEqual(json.loads(row["rubric"]), pack["rubrics"][stage])
                for key in ("correctness", "reasoning", "application", "overall_score", "notes"):
                    self.assertEqual(row[key], "")
                for key in ("question", "answer", "reference_material"):
                    self.assertIn(row[key], unescape(page))
                for criterion in pack["rubrics"][stage]:
                    self.assertIn(criterion["description"], unescape(page))
        self.assertNotEqual(*orders)

    def test_rejects_wrong_inputs(self):
        for change in (dict(split="test"), dict(source_type="student"),
                       dict(sample_id="S-002"), dict(sample_id="strong"),
                       dict(stage="learn"), dict(concept_id="other"), dict(answer=" ")):
            with self.subTest(change=change), self.assertRaises(ValueError):
                pilot.select_items(self.packs, [dict(self.samples[0], **change), *self.samples[1:]])
        with self.assertRaises(ValueError):
            pilot.select_items(self.packs, self.samples[:-1])
        self.packs["indexes"]["rubrics"]["explain"][0]["max_score"] = 5
        with self.assertRaises(ValueError):
            pilot.select_items(self.packs, self.samples)

    def test_preserves_existing_packet_and_reproduces_order(self):
        packet = pilot.prepare(self.out, 1)
        original = packet / "reviewer_1" / "worksheet.csv"
        before = original.read_bytes()
        with self.assertRaises(FileExistsError):
            pilot.prepare(self.out, 1)
        self.assertEqual(original.read_bytes(), before)
        next_packet = pilot.prepare(self.out, 2)
        self.assertEqual((next_packet / "reviewer_1" / "worksheet.csv").read_bytes(), before)

    def test_check_is_read_only_and_handles_platform_line_endings(self):
        root = pilot.prepare(self.out, 2)
        guide = root / "reviewer_1" / "guide.html"
        lf = guide.read_bytes().replace(b"\r\n", b"\n")
        for content in (lf, lf.replace(b"\n", b"\r\n")):
            guide.write_bytes(content)
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            self.assertEqual(pilot.check_packets(self.out, 2), root)
            self.assertEqual({p: p.read_bytes() for p in root.rglob("*") if p.is_file()}, before)
        with self.assertRaisesRegex(ValueError, "directory"):
            pilot.check_packets(self.out, 1)
        self.assertFalse((self.out / "pilot-review-v1").exists())

    def test_check_rejects_missing_or_extra_material_without_listing_private_files(self):
        root = pilot.prepare(self.out, 1)
        for folder in (root, root / "reviewer_1", root / "reviewer_2"):
            extra = folder / "unrelated.txt"
            extra.write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "unexpected") as error:
                pilot.check_packets(self.out, 1)
            self.assertNotIn(extra.name, str(error.exception))
            extra.unlink()
        (root / "reviewer_2" / "worksheet.csv").unlink()
        with self.assertRaisesRegex(ValueError, "Missing"):
            pilot.check_packets(self.out, 1)

    def test_check_rejects_changed_guide_and_nonblank_worksheet_without_replacing_either(self):
        root = pilot.prepare(self.out, 1)
        for name, old, new in (("guide.html", b"Pilot v1", b"Pilot v2"),
                               ("worksheet.csv", b",,,,,,", b",0,,,,,")):
            path = root / "reviewer_2" / name
            original = path.read_bytes()
            changed = original.replace(old, new, 1)
            self.assertNotEqual(original, changed)
            path.write_bytes(changed)
            with self.assertRaisesRegex(ValueError, "differs"):
                pilot.check_packets(self.out, 1)
            self.assertEqual(path.read_bytes(), changed)
            path.write_bytes(original)

    def test_zip_files_are_isolated_exact_copies_and_cannot_be_overwritten(self):
        root = pilot.prepare(self.out, 3)
        folder = pilot.package(self.out, 3)
        self.assertEqual(len(list(folder.iterdir())), 2)
        for reviewer in pilot.REVIEWERS:
            archive = folder / f"pilot-v3-{reviewer}.zip"
            with ZipFile(archive) as bundle:
                self.assertCountEqual(bundle.namelist(),
                                      [f"{reviewer}/guide.html", f"{reviewer}/worksheet.csv"])
                for name in bundle.namelist():
                    self.assertEqual(bundle.read(name), (root / name).read_bytes())
        with self.assertRaises(FileExistsError):
            pilot.package(self.out, 3)
        self.assertEqual(pilot.check_packets(self.out, 3), root)

    def test_no_archives_created_for_changed_packet(self):
        root = pilot.prepare(self.out, 1)
        (root / "reviewer_2" / "guide.html").write_bytes(b"changed")
        with self.assertRaisesRegex(ValueError, "differs"):
            pilot.package(self.out, 1)
        self.assertEqual(list(self.out.iterdir()), [root])

    def test_text_stays_inert_in_both_formats(self):
        items = pilot.load_items()
        items[0]["answer"] = "  =1+2 <b>example</b>"
        sheet, guide = self.out / "test.csv", self.out / "test.html"
        pilot.write_sheet(sheet, items, "reviewer_1")
        pilot.write_guide(guide, items, "reviewer_1", 1)
        with sheet.open(encoding="utf-8", newline="") as stream:
            self.assertEqual(next(csv.DictReader(stream))["answer"], "'" + items[0]["answer"])
        self.assertIn("&lt;b&gt;example&lt;/b&gt;", guide.read_text(encoding="utf-8"))

    def test_internal_notes_do_not_follow_answers_or_criteria(self):
        self.samples[0]["note"] = "private annotation"
        self.packs["indexes"]["rubrics"]["explain"][0]["note"] = "private annotation"
        items = pilot.select_items(self.packs, self.samples)
        self.assertNotIn("private annotation", json.dumps(items))


class ReturnTests(unittest.TestCase):
    """Exercise the coordinator checks using disposable CSV fixtures only."""

    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        out = Path(temp.name)
        self.packet = pilot.prepare(out, 1)
        self.paths = []
        self.rows = []
        for reviewer in pilot.REVIEWERS:
            self.paths.append(out / f"{reviewer}.csv")
            with (self.packet / reviewer / "worksheet.csv").open(encoding="utf-8", newline="") as f:
                self.rows.append([dict(row, correctness="0", reasoning="0", application="0",
                                       overall_score="0", notes="test fixture") for row in csv.DictReader(f)])
        self.target = self.rows[0][0]

    def write_copies(self):
        for path, rows in zip(self.paths, self.rows):
            with path.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=pilot.FIELDS)
                writer.writeheader()
                writer.writerows(rows)

    def test_join_by_id_including_zero_decimals_and_equal_total_disagreements(self):
        sid = self.target["sample_id"]
        self.target.update(correctness="0.1", reasoning=".2", overall_score="0.3")
        other = next(row for row in self.rows[1] if row["sample_id"] == sid)
        other.update(correctness="0.2", reasoning="0.1", overall_score="0.3")
        self.rows[1].reverse()
        self.write_copies()
        original = [p.read_bytes() for p in self.paths]
        self.assertEqual(pilot.check_returns(self.packet, self.paths),
                         ([], [f"{sid}: correctness, reasoning"]))
        self.assertEqual([p.read_bytes() for p in self.paths], original)

    def test_missing_scores_and_notes_block_comparison_without_zero_filling(self):
        self.target.update(application="", overall_score="", notes=" ")
        self.rows[1][0].update(application="2", overall_score="2")
        self.write_copies()
        missing, differences = pilot.check_returns(self.packet, self.paths)
        self.assertEqual(missing, [f"reviewer_1 {self.target['sample_id']}: missing application, overall_score, notes"])
        self.assertEqual(differences, [])

    def test_rejects_out_of_bounds_invalid_values_and_totals(self):
        for change in (dict(correctness="4.1"), dict(reasoning="5"), dict(application="3"),
                       dict(overall_score="11"), dict(correctness="-1"), dict(reasoning="NaN"),
                       dict(application="inf"), dict(overall_score="=SUM(B2:D2)"),
                       dict(overall_score="1"), dict(reasoning="")):
            with self.subTest(change=change):
                self.rows[0][0] = dict(self.target, **change)
                self.write_copies()
                with self.assertRaises(ValueError):
                    pilot.check_returns(self.packet, self.paths)

    def test_rejects_missing_duplicate_unknown_ids_and_changed_material_privately(self):
        original = self.rows[0]
        replacements = [original[1:], [*original, self.target]]
        for field in ("sample_id", "reviewer_id", "question", "answer", "rubric", "reference_material"):
            replacements.append([{**self.target, field: "changed cell"}, *original[1:]])
        for rows in replacements:
            self.rows[0] = rows
            self.write_copies()
            with self.assertRaises(ValueError) as error:
                pilot.check_returns(self.packet, self.paths)
            self.assertNotIn("changed cell", str(error.exception))
            self.assertNotIn("test fixture", str(error.exception))

    def test_rejects_swapped_reviewers_and_malformed_sheets(self):
        self.write_copies()
        with self.assertRaisesRegex(ValueError, "reviewer_id"):
            pilot.check_returns(self.packet, self.paths[::-1])
        for content in ("sample_id,notes\n", ",".join(pilot.FIELDS) + "\n" + self.target["sample_id"] + "\n"):
            self.paths[0].write_text(content, encoding="utf-8")
            with self.assertRaises(ValueError):
                pilot.check_returns(self.packet, self.paths)


if __name__ == "__main__":
    unittest.main()
