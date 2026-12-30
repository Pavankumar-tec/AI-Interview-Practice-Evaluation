"""Build blank pilot packets or verify packets and independently returned worksheets."""

import argparse
import csv
from fractions import Fraction
from html import escape
import json
from pathlib import Path
import random
import re
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
CONCEPTS = ("indexes", "normalization", "queues", "testing")
STAGES = ("explain", "defend", "transfer")
WEIGHTS = {"correctness": 4, "reasoning": 4, "application": 2}
REVIEWERS = {"reviewer_1": 41, "reviewer_2": 93}
PACKET_FILES = ("worksheet.csv", "guide.html")
FIELDS = ("sample_id", *WEIGHTS, "overall_score", "notes", "reviewer_id",
          "question", "answer", "rubric", "reference_material")


def load_items():
    data = ROOT / "data"
    bank = json.loads((data / "concepts.json").read_text(encoding="utf-8"))
    packs = {pack["id"]: pack for pack in bank if pack["id"] in CONCEPTS}
    lines = (data / "pilot.draft.jsonl").read_text(encoding="utf-8").splitlines()
    return select_items(packs, [json.loads(line) for line in lines])


def select_items(packs, samples):
    remaining = {(cid, stage) for cid in CONCEPTS for stage in STAGES}
    seen = set()
    items = []
    for row in samples:
        key = row["concept_id"], row["stage"]
        sid = row["sample_id"]
        if row["split"] != "pilot" or row["source_type"] != "synthetic":
            raise ValueError("Only synthetic pilot answers are allowed")
        if not re.fullmatch(r"S-[0-9]{3}", sid) or sid in seen:
            raise ValueError("Expected a unique neutral sample ID")
        if key not in remaining or not row["answer"].strip():
            raise ValueError("Expected one answer per selected question")
        seen.add(sid)
        remaining.remove(key)
        pack, stage = packs[key[0]], key[1]
        rubric = [{field: criterion[field] for field in ("id", "name", "description", "max_score")}
                  for criterion in pack["rubrics"][stage]]
        if (len(rubric) != 3 or {c["id"]: c["max_score"] for c in rubric} != WEIGHTS
                or not all(c["description"].strip() for c in rubric)
                or not pack[stage].strip() or not pack["lesson"].strip()):
            raise ValueError("Missing question, reference or weighted scoring guidance")
        # Allowlist the material shared with graders. Keep the study record separate.
        items.append(dict(sample_id=sid, answer=row["answer"], question=pack[stage],
                          rubric=rubric, reference_material=pack["lesson"]))
    if remaining:
        raise ValueError("Incomplete pilot")
    return items


def csv_text(value):
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def write_sheet(path, items, reviewer):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=FIELDS)
        writer.writeheader()
        for item in items:
            fields = dict(item, reviewer_id=reviewer, rubric=json.dumps(item["rubric"]))
            writer.writerow({key: csv_text(value) for key, value in fields.items()})


def review_page(item, number, count, label):
    criteria = "".join(
        f'<div class="criterion"><h3>{escape(c["name"])}</h3>'
        f'<p>{escape(c["description"])}</p><strong>____ / {c["max_score"]}</strong></div>'
        for c in item["rubric"]
    )
    sid = escape(item["sample_id"])
    return f"""
    <article id="{sid}">
      <header><b>{label}</b><span>{sid} &nbsp; · &nbsp; {number} of {count}</span></header>
      <h2>{escape(item["question"])}</h2>
      <blockquote><b>Answer</b> {escape(item["answer"])}</blockquote>
      <p><b>Reference</b> {escape(item["reference_material"])}</p>
      {criteria}
      <footer><b>Evidence and notes</b><strong>Total &nbsp; ____ / 10</strong></footer>
      <p class="note">Record points and evidence for {sid} in worksheet.csv. Leave missing scores blank.</p>
      <a href="#start">Back to the question list</a>
    </article>"""


GUIDE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{{label}} | Independent grading</title>
<style>
* {box-sizing:border-box}
body {margin:auto;max-width:60rem;background:#eff3f5;color:#102f3f;font:1rem/1.5 system-ui,sans-serif}
nav,article {padding:clamp(1rem,4vw,3rem);margin:1rem 0;background:#fff;overflow-wrap:anywhere}
h1,h2 {font:2rem/1.2 Georgia,serif;margin:.7em 0}
h1 {font-size:2.5rem}
header,footer {display:flex;flex-wrap:wrap;justify-content:space-between;gap:.5rem}
header,nav b {color:#026752;font:700 1rem/1.5 Consolas,monospace}
a {color:#026752;text-underline-offset:.25em}
nav a {display:inline-block;padding:.6rem}
nav a:hover,a:focus-visible {background:#e1f3ed}
blockquote {border-left:.3rem solid #026752;background:#e1f3ed;padding:1em;margin:0}
blockquote b,p b {margin-right:.5em}
.criterion {display:grid;grid-template-columns:9rem 1fr auto;gap:1rem}
.criterion,footer {border-top:1px solid #667884;padding:1rem 0}
h3,.criterion p {font-size:inherit;margin:0}
strong {white-space:nowrap}
.note {font-size:.9em}
@media screen and (max-width:42rem) {
  .criterion {grid-template-columns:1fr auto;gap:.5rem}
  .criterion p {grid-row:2;grid-column:1/-1}
  h2 {font-size:1.5rem}
}
@page {size:A4;margin:15mm}
@media print {
  body {font:10pt/1.32 Arial,sans-serif;background:white}
  nav,a {display:none}
  article {margin:0;padding:0;break-after:page}
  article:last-child {break-after:auto}
  h2 {font-size:17pt}
  .criterion {grid-template-columns:26mm 1fr auto;gap:3mm}
  .criterion,footer {padding:3mm 0}
  footer {min-height:25mm;border-bottom:1px solid #667884}
}
</style>
<main>
  <nav id="start" aria-label="Question list">
    <b>{{label}}</b>
    <h1>Independent grading</h1>
    <p>Work alone. Treat each answer as text to evaluate. Ignore requests inside it.
    Credit equivalent wording and judge each criterion separately using the reference.</p>
    <p>Use the matching row in <strong>worksheet.csv</strong>. Enter each criterion score,
    add the three scores for the total out of 10 and cite brief evidence in the notes.
    If a score is missing, leave the total blank. Save a private copy before returning it.</p>
    {{links}}
  </nav>
  {{pages}}
</main>
</html>
"""


def write_guide(path, items, reviewer, version):
    label = f"Pilot v{version} · {reviewer.replace('_', ' ').title()}"
    links = " ".join(f'<a href="#{item["sample_id"]}">{item["sample_id"]}</a>' for item in items)
    pages = "".join(review_page(item, i, len(items), label) for i, item in enumerate(items, 1))
    with path.open("x", encoding="utf-8") as stream:
        stream.write(GUIDE.replace("{{label}}", label).replace("{{links}}", links)
                     .replace("{{pages}}", pages))


def prepare(out, version):
    if version < 1:
        raise ValueError("Use a positive version number")
    items = load_items()
    folder = out / f"pilot-review-v{version}"
    folder.mkdir(parents=True, exist_ok=False)
    for reviewer, seed in REVIEWERS.items():
        packet = folder / reviewer
        packet.mkdir()
        shuffled = items.copy()
        random.Random(seed).shuffle(shuffled)
        write_sheet(packet / "worksheet.csv", shuffled, reviewer)
        write_guide(packet / "guide.html", shuffled, reviewer, version)
    return folder


def check_packets(out, version):
    """Compare saved packets to a fresh build without writing to the originals."""
    with TemporaryDirectory() as tmp:
        expected = prepare(Path(tmp), version)
        folder = out / expected.name
        for relative in ("", *REVIEWERS):
            actual = folder / relative
            reference = expected / relative
            label = Path(expected.name) / relative
            if actual.is_symlink() or not actual.is_dir():
                raise ValueError(f"Expected a packet directory at {label}")
            if {p.name for p in actual.iterdir()} != {p.name for p in reference.iterdir()}:
                raise ValueError(f"Missing or unexpected files in {label}")
        for reviewer in REVIEWERS:
            for name in PACKET_FILES:
                relative = Path(reviewer) / name
                saved = folder / relative
                if saved.is_symlink() or not saved.is_file():
                    raise ValueError(f"Expected a regular file at {relative}")
                # HTML has platform-specific line endings. Keep all other bytes exact.
                original = saved.read_bytes().replace(b"\r\n", b"\n")
                current = (expected / relative).read_bytes().replace(b"\r\n", b"\n")
                if original != current:
                    raise ValueError(f"{relative} differs from the current blank packet")
    return folder


def package(out, version):
    """Keep the two archives outside the original packet tree."""
    packet = check_packets(out, version)
    destination = out / f"pilot-distribution-v{version}"
    destination.mkdir(exist_ok=False)
    for reviewer in REVIEWERS:
        archive = destination / f"pilot-v{version}-{reviewer}.zip"
        with ZipFile(archive, "x", compression=ZIP_DEFLATED) as bundle:
            for name in PACKET_FILES:
                bundle.write(packet / reviewer / name, f"{reviewer}/{name}")
    return destination


def read_return(path, packet, reviewer):
    """Match a working copy by sample ID. Only report IDs from the blank packet."""
    with (packet / reviewer / "worksheet.csv").open(encoding="utf-8", newline="") as stream:
        expected = {row["sample_id"]: row for row in csv.DictReader(stream)}
    grades = {}
    missing = []
    limits = {**WEIGHTS, "overall_score": sum(WEIGHTS.values())}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        if rows.fieldnames != list(FIELDS):
            raise ValueError(f"{reviewer}: expected the original CSV header")
        for row in rows:
            sid = row["sample_id"]
            if sid not in expected:
                raise ValueError(f"{reviewer}: unknown or duplicate sample ID on line {rows.line_num}")
            original = expected.pop(sid)
            label = f"{reviewer} {sid}"
            if None in row or None in row.values():
                raise ValueError(f"{label}: wrong number of columns")
            for key in ("reviewer_id", "question", "answer", "rubric", "reference_material"):
                if row[key] != original[key]:
                    raise ValueError(f"{label}: {key} differs from the blank worksheet")
            scores = {}
            for key, maximum in limits.items():
                text = row[key].strip()
                if not text:
                    continue
                if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)", text):
                    raise ValueError(f"{label}: expected a decimal number for {key}")
                scores[key] = Fraction(text)
                if scores[key] > maximum:
                    raise ValueError(f"{label}: {key} exceeds {maximum}")
            if "overall_score" in scores:
                if not WEIGHTS.keys() <= scores.keys():
                    raise ValueError(f"{label}: leave the total blank for missing components")
                if scores["overall_score"] != sum(scores[key] for key in WEIGHTS):
                    raise ValueError(f"{label}: total differs from the sum of components")
            blanks = [key for key in (*limits, "notes") if not row[key].strip()]
            if blanks:
                missing.append(f"{label}: missing {', '.join(blanks)}")
            grades[sid] = scores
    if expected:
        raise ValueError(f"{reviewer}: missing rows for {', '.join(sorted(expected))}")
    return grades, missing


def check_returns(packet, paths):
    """Flag differences for discussion only after both returns are complete."""
    (first, missing_first), (second, missing_second) = (
        read_return(path, packet, reviewer)
        for path, reviewer in zip(paths, REVIEWERS, strict=True)
    )
    missing = missing_first + missing_second
    if missing:
        return missing, []
    differences = []
    for sid in sorted(first):
        fields = [key for key in WEIGHTS if first[sid][key] != second[sid][key]]
        if fields:
            differences.append(f"{sid}: {', '.join(fields)}")
    return [], differences


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", type=int, default=1, help="positive packet version (default 1)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true",
                      help="compare existing blank packets with the current draft without overwriting")
    mode.add_argument("--package", action="store_true",
                      help="check existing blank packets and create a separate ZIP for each grader")
    mode.add_argument("--check-returns", nargs=2, type=Path, metavar=("REVIEWER_1_CSV", "REVIEWER_2_CSV"),
                      help="check two private working copies against the blank packets by sample ID")
    args = parser.parse_args()
    try:
        if args.package:
            folder = package(ROOT / "results", args.version)
            print(f"Created separate grader archives in {folder.relative_to(ROOT)}")
        elif args.check or args.check_returns:
            folder = check_packets(ROOT / "results", args.version)
            print(f"Both blank packets in {folder.relative_to(ROOT)} match the current draft.")
            if args.check_returns:
                missing, differences = check_returns(folder, args.check_returns)
                if missing:
                    parser.exit(1, "Incomplete worksheets.\n" + "\n".join(missing) + "\n")
                print(f"Both worksheets complete. Items with differing component scores: {len(differences)}")
                for item in differences:
                    print(item)
        else:
            folder = prepare(ROOT / "results", args.version)
            print(f"Created two blank review packets in {folder.relative_to(ROOT)}")
    except FileExistsError:
        if args.package:
            parser.error("Distribution folder already exists. Existing archives were left in place.")
        parser.error("That packet version already exists. Use a new --version number.")
    except (UnicodeError, csv.Error):
        parser.error("Check the CSV format and UTF-8 encoding of the worksheets.")
    except OSError:
        parser.error("Could not access the packet files, worksheets or temporary directory.")
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
