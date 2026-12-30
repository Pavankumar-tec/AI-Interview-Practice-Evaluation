# Pilot review checklist

**Coordinator copy. Keep this page, the [source records](../data/pilot.draft.jsonl) and the [study protocol](STUDY_PROTOCOL.md) out of the grader packets.** These 12 synthetic examples are for calibration only.

**Version 1 is ready for private distribution.** The setup items below and qualified subject approval of the four v1 lessons, 12 questions and scoring criteria as written were confirmed in the 30 December 2026 project conversation. Both local ZIPs match the approved draft. Distribution and independent returns are pending. Keep the original sign-off, its actual date, identities, qualifications and any decisions in the approved private record.

## 1. Review the teaching material

- [x] Confirm the research question, deadline, written AI-use rules, team roles and two qualified independent graders.
- [x] Obtain subject approval for the v1 [material](../data/concepts.json) before distribution.

The [source notes](OFFLINE_PROGRESS.md#reference-review) separate published explanations from the applied examples. Keep any clarifications about alternate wording, partial credit and points between the listed examples in the private review log. For a revision, record the item, issue, proposed wording, decision, reviewer, date and version. Recheck the lesson, activity, questions and criteria before distributing changed material.

| Topic | Question for the subject reviewer |
|---|---|
| [Database indexes](https://www.postgresql.org/docs/current/indexes-intro.html) | Can a justified decision for or against indexing receive full credit when read savings and write costs are both considered? |
| [Normalization](https://learn.microsoft.com/en-us/previous-versions/troubleshoot/microsoft-365/microsoft-365-apps/access/database-normalization-description) | Does the receipt rubric accept both historical snapshots and links to preserved address versions? |
| [Stacks and queues](https://docs.python.org/3/tutorial/datastructures.html) | Is removal order clearly distinguished from the order in which workers finish? |
| [Testing](https://docs.python.org/3/library/unittest.html) | Can different policies on free items earn credit if the expected result follows the stated policy? |

## 2. Prepare and assign separate packets

The existing files are local and ignored by Git. Use the approved private transfer method. Send each grader **only their matching ZIP** and ask them to extract it before opening `guide.html`. Never send either parent directory. The ZIPs are ordinary unencrypted archives.

| Grader | File under `results/pilot-distribution-v1/` |
|---|---|
| `reviewer_1` | `pilot-v1-reviewer_1.zip` |
| `reviewer_2` | `pilot-v1-reviewer_2.zip` |

Run these checks from the project root with Python 3.10 or newer. They need only the standard library, the pilot and concept bank. The last command compares both saved folders with temporary copies, including the files present, the guide, shuffled order, blank fields and scoring material. It leaves the originals untouched.

```text
python -I -S -B tests/test_pilot_content.py -v
python -I -S -B tests/test_prepare_pilot.py -v
python -I -S -B scripts/prepare_pilot.py --check
```

On a fresh checkout, create the missing folders with `python -I -S -B scripts/prepare_pilot.py` first. Use `python -I -S -B scripts/prepare_pilot.py --package` to check both folders and create the ZIPs. Neither command overwrites an existing destination. If approved materials change, add `--version 2` to each command for the next version. Preserve v1 and the corresponding source files. If a check fails, resolve the mismatch before distribution.

- [x] Verify 12 IDs per grader, all three weighted criteria, blank score fields and separate orders. Check the two ZIPs and [printed pages](VERIFICATION.md).
- [ ] Record each private transfer and version. Keep source labels, model responses and other scores out of both packets.
- [ ] Ask each grader to open `guide.html` locally or print it on A4. Each page contains one question, answer, reference and rubric. Enter scores in a copy of `worksheet.csv` or return the original marked pages for checked transcription. The HTML guide does not save entries.

## 3. Preserve independent grades

- [ ] Both graders work independently. Match each response by `sample_id`. Record correctness (0–4), reasoning (0–4), application (0–2), their sum in `overall_score` (0–10) and brief evidence in `notes`. Keep all other columns intact. Leave the total blank when any component is missing. Zero is an explicit grade.
- [ ] Collect both copies privately before discussion. Archive the untouched returns. Check working copies with the command below and resolve transcription issues with the original grader.
- [ ] Compare by sample ID, never row position. Record conflicting evidence and ambiguous wording separately. Retain both original scores even if reviewers later reach consensus. Revise unclear criteria and repeat calibration if needed.
- [ ] Record any further decisions, dates and material versions before freezing. Exclude every pilot answer from the independent test set. Live provider work requires separate authorization and a budget. Calibration cannot establish model agreement or learning gains.

### Check two working copies

Use the matching version of the source materials and blank packets. Save UTF-8 CSV copies in ignored private storage. Supply the files in reviewer order, even if the rows have been sorted differently.

```text
python -I -S -B scripts/prepare_pilot.py --check-returns data/private/pilot-v1/reviewer_1.csv data/private/pilot-v1/reviewer_2.csv
```

| Exit | Meaning and next step |
|---|---|
| 0 | Both sheets are complete. Review any listed IDs and differing criteria, even when the totals agree. Read the evidence privately. |
| 1 | Scores or notes are missing. The checker lists the missing fields and defers comparison. |
| 2 | Check the packet version, files, IDs, unchanged cells, numeric bounds or sums. Correct transcription errors with the grader on a working copy. |

Use plain numbers with a decimal point for fractional scores and enter totals as values. The checker matches by `sample_id`, never prints scores or notes, and writes no grades. It cannot verify grader independence or judge the quality of the evidence.
