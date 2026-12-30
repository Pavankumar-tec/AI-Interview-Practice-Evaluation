# Explain, Defend, Improve — session handoff

Working tree checked 30 December 2026 · `fix/learning-and-study` · base commit `66f7924`

## 1. Goal and acceptance criteria

Rehearse the offline practice flow on mobile and desktop and prepare the approved v1 pilot for independent calibration, with one verified blind packet per grader and read-only checks of the two returned worksheets by sample ID.

## 2. Completed changes

**Pilot v1 is ready for private distribution.** The user confirmed the research question, deadline, written AI-use rules, team roles and two qualified independent graders. The user also confirmed that a qualified reviewer approved the four v1 lessons, 12 questions and scoring criteria as written. The original approval record and identifying details stay private. No delivery, human scores or permission for paid calls were recorded here.

Changes remain local and uncommitted. Git lists this handoff, the new tests, assets and pilot materials as untracked. A fresh checkout of the base commit will lack this work. Resume from this working directory and preserve existing edits.

- `templates/coach.html`, `static/css/coach.css`, `static/js/coach.js`, `static/fonts/` and `static/img/` implement the responsive light/dark interface. `renderCatalog` and `openConcept` respect search, subject and Saved filters. Bookmarks sync between tabs. `renderSessions`, `rememberInBackground` and `route` maintain tab-specific history, resume and review, including navigation while saving. Research shows the planned study and its unmeasured status.
- `app.py` adds `--offline`, `--port` and `/api/practice-mode`. The offline launch uses loopback, a separate SQLite database and no provider configuration. `start` and `advance` validate JSON input and session stage. `services/evaluator.py` loads the live adapter only when called and describes the limits of keyword matching.
- `services/learning.py` (`public_state`) and `static/js/coach.js` (`trailCard`, `render`, `placeTrail`) withhold evaluations and lessons through Defend, including state and export. Learn shows the lesson and labeled offline hints above the form on small screens. The UI omits numeric offline scores. After defense, exported JSON retains evaluator metadata including keyword coverage.
- `tests/test_offline_demo.py` and `tests/browser_offline.py` exercise the real offline routes with a temporary database. `tests/coach.test.js` now tests the current trail renderer, including early evaluation suppression and simulated live feedback. Earlier changes to `tests/test_app.py`, `tests/test_research.py` and `.github/workflows/tests.yml` remain in place.
- `data/concepts.json` contains the four pilot lessons and 36 scoring descriptions for indexes, normalization, queues and testing. `data/pilot.draft.jsonl` has 12 synthetic, ungraded examples. These and both original `results/pilot-review-v1/` folders were left unchanged during this rehearsal.
- `scripts/prepare_pilot.py` now has `check_packets` (`--check`), `package` (`--package`), `read_return` and `check_returns` (`--check-returns`). The two local files `results/pilot-distribution-v1/pilot-v1-reviewer_1.zip` and `results/pilot-distribution-v1/pilot-v1-reviewer_2.zip` are separate, unencrypted copies, each containing just the matching guide and blank worksheet. Both output folders are ignored by Git.
- `tests/test_prepare_pilot.py` covers packet comparison, ZIP isolation, no overwrites, worksheet validation, missing grades and component differences even when totals agree. `docs/PILOT_REVIEW.md` gives coordinator instructions and exit codes. `docs/TASKS.md` records confirmed setup while leaving personal details and team assignments private.
- `services/research_service.py` (`analyze`) preserves half-points for quadratic weighted kappa using 21 levels. `docs/PROJECT_PLAN.md` and `docs/STUDY_PROTOCOL.md` define the comparison. `README.md`, `docs/RUNBOOK.md`, `docs/OFFLINE_PROGRESS.md` and `docs/VERIFICATION.md` document the demo, review steps, checks and limits.

## 3. Verification status

All 52 distinct offline tests passed on 30 December 2026. See `docs/VERIFICATION.md` for scope and results.

- The project virtual environment ran `unittest.defaultTestLoader.discover('tests')` with a temporary database configuration, disabled provider variables and blocked live adapter. All 41 Python tests passed. These include 4 content checks, 15 packet checks and 2 offline demo checks. `python -I -S -B tests/test_prepare_pilot.py -v` also passed standalone.
- `python -I -S -B scripts/prepare_pilot.py --check` matched both v1 packets to a temporary build. `--package` created the separate ZIPs. Both passed CRC, file inventory, byte comparison, source material and blank field checks. Each guide printed as 12 A4 pages in Chromium. On temporary CSV fixtures `--check-returns` exited 1 for blank sheets, 0 for complete sheets and 2 for an inconsistent sum.
- `node --check static/js/coach.js` and `node --check tests/coach.test.js` passed. `node --test --test-reporter=spec tests/coach.test.js` passed 7. The earlier mock DOM failed at startup after the UI changed. The new tests exercise `trailCard` directly.
- `python -B -m unittest discover -s tests -p browser_offline.py -v` passed 4 with Playwright and Chromium. These tests cover saved topics, tab isolation, navigation during submission, keyboard focus, research status, defense reload, downloads, review and repeat practice.
- Earlier local browser runs completed all four pilot topics at 390 × 844 and 1280 × 844 using Flask and temporary SQLite storage. No horizontal overflow or external requests were observed. Responsive trail relocation passed on resize. `git diff --check` passed with line-ending warnings only. All 36 local Markdown links in the README and project documents resolved.
- The browser suite ran with the system Python, Playwright 1.57.0 and Chromium 143. The project virtual environment had Flask but lacked Playwright. See `docs/VERIFICATION.md` for installation instructions. Local screenshots of the catalog, hints and research page are in the ignored `playwright-report/` directory.
- A rehearsal of `python -B app.py --offline` on port 5000 using a temporary copy passed all four browser checks. The server was stopped. This machine was not confirmed as the presentation laptop. Checks excluded real provider configuration, CI, provider integration, authenticated requests, paid calls and human grading. No research outcomes were measured.

## 4. Next actions

1. Check `git status --short --branch` and preserve the working tree. The coordinator should distribute only the matching ZIP to each grader through the approved private process and retain the transfer record. No files have been sent. If the presentation laptop differs from this machine, rehearse `python app.py --offline` there.
2. After both independent returns arrive, archive the originals. Follow `docs/PILOT_REVIEW.md` to run `--check-returns` on working copies only. Review discrepancies privately, preserve both scores, and record decisions before freezing. Preserve v1 and use a new version if materials change.
3. Only after separate authorization and budget approval, validate the provider and all three methods on the pilot. Freeze code, model, prompts and reviewed materials. Use a separate consented test set of roughly 60–100 answers, distribute blind sheets before model scoring and report paired results, uncertainty, failures and exclusions.

## 5. Constraints and findings

- Keep credential files, provider configuration, private datasets and tests that require them outside the offline work. Do not use Pirten in production or grading. No live usage or fees were incurred.
- The local app has no account system. Session links grant access to the record. Keep them and exports private. The last 50 session links stay in the current tab. Submitted answers persist in SQLite, and unsubmitted drafts survive only in-page navigation.
- Never include pilot examples in the final test set or tune rubrics or prompts on test results. Method 1 sees the question and answer. Method 2 adds the rubric. Method 3 and both human graders also receive the reference. Compare Method 3 MAE minus Method 1 MAE against the mean human grade. Shared errors may inflate agreement. Agreement alone cannot establish learning gains.
