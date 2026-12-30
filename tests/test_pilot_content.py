"""Check the draft pilot directly from disk, without importing the application."""

import json
import unittest
from pathlib import Path
from urllib.parse import urlsplit


DATA = Path(__file__).resolve().parents[1] / "data"
PILOT_CONCEPTS = ("indexes", "normalization", "queues", "testing")
STAGES = ("explain", "defend", "transfer")
WEIGHTS = {"correctness": 4, "reasoning": 4, "application": 2}


class PilotContentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bank = json.loads((DATA / "concepts.json").read_text(encoding="utf-8"))
        cls.packs = [pack for pack in bank if pack["id"] in PILOT_CONCEPTS]
        lines = (DATA / "pilot.draft.jsonl").read_text(encoding="utf-8").splitlines()
        cls.samples = [json.loads(line) for line in lines]

    def test_one_answer_per_pilot_question(self):
        self.assertCountEqual([pack["id"] for pack in self.packs], PILOT_CONCEPTS)
        expected = [(cid, stage) for cid in PILOT_CONCEPTS for stage in STAGES]
        actual = [(s["concept_id"], s["stage"]) for s in self.samples]
        self.assertCountEqual(actual, expected)

    def test_ungraded_synthetic_samples(self):
        ids = [sample["sample_id"].strip() for sample in self.samples]
        self.assertNotIn("", ids)
        self.assertEqual(len(ids), len(set(ids)))
        fields = {"sample_id", "concept_id", "stage", "answer", "source_type",
                  "provenance", "split"}
        for sample in self.samples:
            with self.subTest(sample=sample["sample_id"]):
                self.assertEqual(set(sample), fields)
                self.assertEqual(sample["source_type"], "synthetic")
                self.assertEqual(sample["split"], "pilot")
                self.assertTrue(sample["provenance"].strip())
                self.assertTrue(sample["answer"].strip())

    def test_lessons_and_public_source_format(self):
        for pack in self.packs:
            with self.subTest(concept=pack["id"]):
                self.assertTrue(pack["lesson"].strip())
                self.assertTrue(pack["sources"])
                for source in pack["sources"]:
                    url = urlsplit(source)
                    self.assertEqual(url.scheme, "https")
                    self.assertTrue(url.hostname)
                    self.assertIsNone(url.username)
                    self.assertIsNone(url.password)

    def test_question_specific_scoring_guidance(self):
        seen = set()
        for pack in self.packs:
            for stage in STAGES:
                with self.subTest(concept=pack["id"], stage=stage):
                    self.assertTrue(pack[stage].strip())
                    criteria = pack["rubrics"][stage]
                    self.assertCountEqual([c["id"] for c in criteria], list(WEIGHTS))
                    for criterion in criteria:
                        maximum = WEIGHTS[criterion["id"]]
                        self.assertEqual(criterion["max_score"], maximum)
                        text = criterion["description"].strip()
                        self.assertNotIn(text, seen, "Repeated grading guidance")
                        seen.add(text)
                        for points in (maximum, maximum // 2, 0):
                            self.assertRegex(text, rf"\b{points}\s+for\s+\S")


if __name__ == "__main__":
    unittest.main()
