# Explain, Defend, Improve

An AI-assisted learning coach for placement-focused CS fundamentals. MCA final-year research prototype, 2026–2027.

**Purpose:** help students explain a concept, defend their reasoning, study one missing idea, and apply it to a different scenario. Research investigates feedback reliability; improved learning remains a hypothesis to test.

## Try it

```bash
python -m venv .venv
# Linux / macOS:
source .venv/bin/activate
# Windows PowerShell instead:
# .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py --offline
```

Open http://127.0.0.1:5000. The offline demonstration uses local keyword checks and a separate SQLite database. It needs no API key, database seeding or model fees. See the [runbook](docs/RUNBOOK.md) for optional live practice.

Search the 12 topics or bookmark a concept to find it under **Saved**. **Start practice** and **Resume practice** follow the active filters. **My sessions** lists up to 50 recent sessions in this tab. Saved topics and the theme persist across tabs in the same browser profile. Export a session before closing the tab if you need a copy of your work.

Submit your defense to unlock the lesson and feedback. **Offline keyword hints** can miss paraphrases and cannot verify your reasoning. **Research** describes the planned comparison. Practice answers stay separate from the study.

## What is implemented

- Responsive light/dark interface and 12 draft CS concept packs.
- Explain → Defend → Learn → Transfer flow, with a persisted learning trail and session export.
- Concept-specific, authored defense questions. These are deliberately fixed, not claimed to be dynamically adaptive.
- Live provider adapters; exact-substring quote validation; explicit model failures.
- Three genuinely separate research prompt conditions, using the same model/settings.
- Dataset validation, shuffled blind grading sheets, recorded experiment runs and paired analysis.
- MAE, RMSE, correlation, quadratic weighted kappa, question-cluster bootstrap intervals and explicit exclusions.
- Four-person ownership plan, review gates, task checklist and demo instructions.

## Research status: not measured

**Study question.** Does giving an LLM the grading rubric and reference improve its agreement with human graders who use the same materials?

Method 1 receives the question and answer. Method 2 also receives the rubric. Method 3 and both graders use the rubric and reference. Higher agreement would show how closely the model follows this grading standard. It would leave factual accuracy outside that standard and student learning untested.

The previous version contained generated reviewer scores and benchmark outcomes. Those are not experimental evidence. The generated-results dashboard, seed generator, tracked database and Python bytecode have been retired from the current source tree. Existing local database files are preserved, but their old tables are not used by the new application. Historical commits still contain the original demo assets.

The offline evaluator measures keyword coverage only. It cannot validate factual correctness, identify understanding reliably, or establish a winning LLM method. Offline experiment outputs are labelled `demo_only`. Live costs and unsupported-feedback rates remain null until separately measured.

Subject approval was confirmed for the four v1 pilot topics. The [pilot checklist](docs/PILOT_REVIEW.md) covers the two separate grader packets, private distribution and checking returned worksheets. Independent grades are pending. The other eight topics remain drafts.

## Project guide

| Document | Purpose |
|---|---|
| [Revised concept and scope](docs/PROJECT_PLAN.md) | Research questions, deliverables, limits and milestones |
| [Four-person work distribution](docs/TEAM_PLAN.md) | Owners, beginner-friendly tasks, handoffs and chain of command |
| [Command runbook](docs/RUNBOOK.md) | Setup, practice, grading sheets, benchmark, analysis and Git workflow |
| [Study protocol](docs/STUDY_PROTOCOL.md) | Fair comparison, independent grading and honest interpretation |
| [Pilot review](docs/PILOT_REVIEW.md) | Verify the two blind packets and check returned worksheets by sample ID |
| [Task board](docs/TASKS.md) | Implemented work and remaining human tasks |
| [Presentation guide](docs/DEMO.md) | Junior-friendly demonstration and professor-facing explanation |
| [Verification](docs/VERIFICATION.md) | Tests performed and remaining validation |
| [Offline progress report](docs/OFFLINE_PROGRESS.md) | Checks on the learning flow, four draft rubrics and the synthetic pilot |

## Tests

For local checks with Flask and Node.js installed, run

```bash
python -I -S -B tests/test_pilot_content.py -v
python -I -S -B tests/test_prepare_pilot.py -v
python -B -m unittest discover -s tests -p test_offline_demo.py -v
node --test tests/coach.test.js
```

See [verification](docs/VERIFICATION.md) for the optional Chromium tests. For the full Python suite with dependencies installed, run

```bash
python -m unittest discover -s tests -v
```

This is a local prototype, not an authenticated multi-user service. Keep participant datasets, grading sheets and API credentials out of Git. The command-line study workflow writes private outputs into ignored directories. See the runbook before running a formal study.
