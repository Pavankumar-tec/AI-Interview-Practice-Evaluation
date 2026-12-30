# Verification of this revision

## Current offline checks

On 30 December 2026, 52 distinct tests passed on the working tree based on `66f7924`. The Python discovery run included the 4 content, 15 packet and 2 offline demo tests below. The [offline progress report](OFFLINE_PROGRESS.md) distinguishes these results from earlier isolated checks.

| Command | Result |
|---|---|
| `python -I -S -B tests/test_pilot_content.py -v` | 4 passed |
| `python -I -S -B tests/test_prepare_pilot.py -v` | 15 passed with temporary packets, ZIPs and disposable worksheet fixtures |
| `python -B -m unittest discover -s tests -p test_offline_demo.py -v` | 2 passed with temporary SQLite storage |
| Project virtual environment, isolated `unittest.defaultTestLoader.discover('tests')` | 41 passed in total. A temporary database replaced the local configuration module, provider variables were disabled and the live adapter import was blocked. |
| `node --check static/js/coach.js` and `node --check tests/coach.test.js` | Both passed |
| `node --test --test-reporter=spec tests/coach.test.js` | 7 passed with offline and simulated live feedback |
| `python -B -m unittest discover -s tests -p browser_offline.py -v` | 4 passed in Chromium |

The optional [browser checks](../tests/browser_offline.py) use Playwright for Python and Chromium. Install them in the environment containing Flask with `python -m pip install playwright` and `python -m playwright install chromium`. Installation may require internet access. The checks run locally against Flask on an ephemeral loopback port with a temporary database and blocked provider imports. The desktop and phone runs use synthetic answers. No participant records or paid API calls are needed.

The browser tests cover filtering, saved topics across tabs, tab-specific history, theme persistence, keyboard focus, research status, navigation during a save, drafts, reload, JSON downloads, completion, review and repeat practice. The full four-step runs used 390 × 844 and 1280 × 844 viewports. The catalog and research checks included 320 × 844.

An additional rehearsal launched `python -B app.py --offline` on loopback port 5000 from a temporary copy without provider configuration. All four Chromium checks passed, including the visible offline label, hidden feedback during defense, and complete JSON download. No external requests or HTTP errors occurred. The server and temporary files were removed after the rehearsal.

## Pilot v1 distribution checks

- `python -I -S -B scripts/prepare_pilot.py --check` passed against the existing v1 folders. An independent byte comparison matched all four files to a temporary build. The two orders differed. Each worksheet had all 12 unique IDs, the matching reviewer, blank scoring fields and the expected 4/4/2 criteria.
- `python -I -S -B scripts/prepare_pilot.py --package` created two ZIPs outside the originals. Both passed CRC checks. Each contained only its own guide and worksheet, identical to the verified originals. Questions, answers, references and rubrics matched the v1 source records. Both archives are ignored by Git.
- Offline Chromium printed each guide as 12 A4 pages. All 24 printed items matched the corresponding screen text, IDs, order, page numbers and blank scoring fields. Screen widths of 320, 390, 672, 673 and 1280 pixels showed no horizontal overflow.
- `--check-returns` on disposable copies returned 1 for 24 incomplete rows, 0 for complete matching fixtures and 2 for a wrong sum. The unit tests also cover swapped graders, malformed rows, altered content, reordered rows and differing criteria with equal totals. No private returns were used. See the [coordinator checklist](PILOT_REVIEW.md#check-two-working-copies).

## Earlier verification on the base revision

- `python -m unittest discover -s tests -v`: 16 passing tests.
- Checks cover full API learning loop, session restoration/export, stale stage rejection, empty input, live failure without state advancement, separate prompt conditions, exact quote validation, finite/ranged scores, weighted rubric totals, provider usage metadata, consent declarations, incomplete paired records, constant-score statistics, duplicate records, mixed-engine rejection and offline labelling.
- `node --check static/js/coach.js`: passed.
- Python compilation: passed.
- CLI smoke run: two labelled authored examples generated six offline records; both blind grading sheets exported; analysis of blank grades returned `insufficient_data` without manufactured scores.
- Flask server started successfully with a temporary database.
- `git diff --check`: passed before commit.

## Outstanding validation

- Confirm the rehearsal on the presentation laptop if it differs from this machine. Only headless Chromium was exercised in the current browser tests.
- Unmodified local configuration, CI and provider integration were outside the isolated checks. Live validation requires separate approval and a budget.
- The user confirmed qualified subject approval for v1. The checks did not inspect private approval records. Packet delivery and independent grading are pending.
- No real student recruitment, human grading, learning-gain experiment or research findings were produced.

## Migration note

The previous single-page interview/demo dashboard and generated benchmark pipeline are replaced, not retained as an alternative research interface. Old API routes are retired. The original implementation remains in Git history. Local databases are left intact, ignored by Git, and the new app uses only its own `learning_sessions` table. Any external client using old routes must migrate to the new API or study CLI.
