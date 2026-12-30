# Learning coach progress report

30 December 2026 · `fix/learning-and-study` · Base commit `66f7924`

**The four v1 concepts have reported subject approval.** The two verified packets are ready for private distribution. No model or human grades were collected, so there is no evidence yet that one grading method performs better.

## Current offline demo

Launch with `python app.py --offline`. The catalog supports search, category filters and saved topics. The main button resumes a matching unfinished session or starts a matching topic. Bookmarks persist in the browser, and session links stay in the current tab. The research page describes a planned study and reports no findings.

Explain and Defend withhold evaluations from the UI, state and export. At Learn, students get a lesson and **Offline keyword hints**. On narrow screens the learning trail opens above the reflection field. Offline scores stay out of the interface. The separate practice database and local assets let this flow run without loading the live provider.

All 52 tests in [verification](VERIFICATION.md) passed, including the real Flask-to-Chromium flow with temporary storage. The [packet tool](../scripts/prepare_pilot.py) verified the existing version 1 packets against the current material and produced one ZIP per grader. The [pilot checklist](PILOT_REVIEW.md) covers private distribution and checking the returned worksheets.

## Earlier isolated checks

The original handoff described a clean branch and four pending fixes. The working tree already contained changes for all four when this review began. Those edits remain uncommitted. The checks below cover their observable behavior in isolation.

| Existing change | Result |
|---|---|
| JSON input handling in `app.py` | Both POST routes returned JSON with HTTP 400 for 11 invalid requests each. Start rejected eight additional missing, unknown or invalid concept IDs. All 30 rejections left the original session unchanged. |
| Feedback visibility in `services/learning.py` | State and export hid evaluations from every history entry during defense, kept the answers visible and returned the stored evaluations at Learn. The temporary database retained the originals. |
| Offline presentation in `static/js/coach.js` | Syntax and three Node tests passed. Offline feedback showed missing concepts without a score. A fabricated scored response displayed 7.5/10 and evidence. |
| Half-point kappa in `services/research_service.py` | Nine synthetic numerical comparisons matched independent calculations within 1e-12 across the 21 half-point levels. This checks the calculation only. |

## New work

- Expanded four lessons and replaced 36 generic descriptions in [the concept bank](../data/concepts.json). Each of 12 questions now has full, partial and zero credit guidance for correctness, reasoning and application. The original questions, criterion IDs and 4/4/2 weights are unchanged. The other eight concepts are unchanged.
- Added [12 synthetic pilot answers](../data/pilot.draft.jsonl), one per selected question. The examples include correct paraphrases, uncertainty, partial answers, misconceptions, keyword stuffing and an attempt to influence the grade. They contain no student submissions or scores. Keep these examples out of the final test set.
- Aligned the [overview](../README.md), [project plan](PROJECT_PLAN.md) and [study protocol](STUDY_PROTOCOL.md). Method 3 and the graders share the same rubric and reference. Better agreement could reflect shared assumptions, including errors in the materials. The study cannot establish learning gains from that comparison.
- Added [four standalone content checks](../tests/test_pilot_content.py). All passed. A separate comparison with the base commit confirmed that only four lessons, 36 scoring descriptions and one source URL changed in the concept bank.

## Reference review

The following sections were checked on 30 December 2026. The last column lists applications of the concepts to discuss during calibration. The sources explain the underlying ideas. The receipt, workload, worker and price examples are project scenarios.

| Pilot concept | Source and relevant material | Calibration question |
|---|---|---|
| Database indexes | [PostgreSQL, Indexes 11.1, Introduction](https://www.postgresql.org/docs/current/indexes-intro.html) covers scans, row lookup and index maintenance. | Does the rubric credit a justified decision either way for the log workload? |
| Data normalization | [Microsoft Learn, Description of the database normalization basics](https://learn.microsoft.com/en-us/previous-versions/troubleshoot/microsoft-365/microsoft-365-apps/access/database-normalization-description), “Description of normalization” and “Second normal form”, discuss redundant copies and address updates. | Does the receipt question give equal credit for an immutable snapshot and a preserved address version? |
| Stacks and queues | [Python tutorial, Data Structures](https://docs.python.org/3/tutorial/datastructures.html), sections 5.1.1 and 5.1.2, explain stack and queue removal order. | Can a grader distinguish removal order from worker completion order? |
| Testing | [Python, unittest](https://docs.python.org/3/library/unittest.html), “test case” and “Basic example”, explain expected values and exceptions. | Can a student justify different rules for zero prices and still earn full credit? |

## How the earlier checks ran

These repeatable checks run locally from the project root.

```text
python -I -S -B tests/test_pilot_content.py -v
node --check static/js/coach.js
node --test --test-reporter=spec tests/coach.test.js
```

Additional one-time checks used isolated Python functions, Flask's test client, a temporary SQLite database and synthetic numeric inputs. They skipped application startup and provider configuration.

The browser check used the actual template, CSS and coach JavaScript in a headless browser. It intercepted requests locally and supplied synthetic stage transitions. All eight runs passed, covering four concepts at 1280 × 860 and 390 × 844. Each run checked the four stages, reload during defense, the revised lesson and link, feedback visibility, export contents and completion. No horizontal overflow appeared at those widths.

**Limits of those earlier checks.** They excluded full Python discovery, authenticated requests, provider tests, live grading and end-to-end provider integration. The later isolated discovery run is documented above. Credential files were left untouched. No model fees were incurred.

## Before the study

1. Give each confirmed grader only their own v1 ZIP through the approved private process. Preserve both original returns and the private approval record.
2. Check working copies by sample ID, compare the evidence behind disagreements and resolve ambiguous criteria before freezing. Use a new version for any revised material.
3. Reserve provider validation for a separately authorized session. After the pilot, freeze the approved materials and collect a separate test set with the required consent. Report exclusions and disagreements alongside results.
