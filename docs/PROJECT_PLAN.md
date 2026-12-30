# Revised project plan

## Concept

**Explain, Defend, Improve: AI-Assisted Concept Practice and Evidence-Based Feedback.**

Students may remember a definition without being able to explain its consequences. Our prototype provides a short practice loop: initial explanation, a concept-specific defense question, a brief lesson/activity, and a new application question. It supports preparation; it does not certify employability or detect true understanding with certainty.

The proposed study covers placement-focused CS fundamentals. Subject approval was confirmed for [pilot v1](PILOT_REVIEW.md), covering database indexes, data normalization, stacks and queues, and testing. Two independent graders will calibrate on 12 synthetic answers before the materials are frozen.

## Research questions

1. Does giving an LLM the grading rubric and reference improve its agreement with human graders who use the same materials?
2. Exploratory: How do these methods behave on correct paraphrases, keyword-heavy wrong answers, short correct answers, uncertainty and prompt-injection attempts?
3. Optional later study: Does targeted practice improve performance on unseen related questions compared with generic feedback under equal practice time?

Question 1 is primary. Compare Method 3 with Method 1 on the same answers. Method 3 and the two independent graders share a rubric and reference, so a lower error measures closer agreement under those materials. They could still share a mistaken assumption. Question 2 is exploratory.

Question 3 requires real participants, a comparison condition and an approved design. The current app does not randomize participants or implement a controlled learning-gain study. Do not infer a learning gain from its session scores.

## Deliverables and acceptance

| Deliverable | Acceptance condition |
|---|---|
| Student prototype | Completes four stages, preserves responses, displays honest engine labels, exports a session |
| Concept pack | Each item has prompts, scoring criteria, lesson and references; knowledgeable reviewer signs off before study |
| Frozen dataset | Sources and consent are documented; pilot/test sets separated; no fabricated student labels |
| Experiment | Identical model/settings; distinct information conditions; every call recorded; failures retained |
| Human baseline | Two capable people grade independently before seeing AI scores |
| Analysis | Paired common subset; sample exclusions and uncertainty reported; no predetermined winning method |
| Final presentation | Live learning demonstration, valid method/results explanation, limitations and individual contributions |

## Suggested sequence (adjust to the submission date)

| Stage | Team output | Exit gate |
|---|---|---|
| Week 1: content and setup | Everyone runs the app; select and review concept packs | Faculty approves scope; content reviewer signs off |
| Week 2: pilot | Small pilot dataset, trial human grades, confusing rubrics corrected | Freeze rubrics and prompts before final answers are scored |
| Week 3: final evaluation | Approximately 60–100 separate test answers, independent grading and recorded model calls | All exclusions recorded and no tuning on test results |
| Week 4: analysis and defense | Results, report, demo, individual viva practice | All four members can explain their own work |

The suggested answer count is a feasibility target, not a statistical power calculation. Agree the final design with the supervisor. Start smaller for pipeline testing.

## Scope limits

No voice/video interview analysis, emotion detection, hiring rankings, avatars, streak gamification, or model training is needed for the first study. The contribution is a transparent implementation and careful evaluation in a bounded educational setting. Novelty relative to prior literature still needs a documented literature review; no publication or showcase outcome is guaranteed.
