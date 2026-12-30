# Study protocol — draft for supervisor review

## Primary experiment

**Does giving an LLM the grading rubric and reference improve its agreement with human graders who use the same materials?**

| Condition | Materials available for grading |
|---|---|
| Method 1 | Question and answer |
| Method 2 | Question, answer and weighted rubric |
| Method 3 | Question, answer, weighted rubric and reference |
| Each human grader | The same materials as Method 3, with no model output or other grader's score |

Use the same frozen model, output instructions, temperature and dataset across the three methods. Method 3 and the human graders could agree even when their shared reference is incomplete. Interpret differences as agreement under this grading standard. Factual accuracy beyond the rubric and learning gains require separate evidence.

## Pilot and review

The [v1 pilot](../data/pilot.draft.jsonl) contains 12 synthetic answers, one for each stage scored in indexes, normalization, queues and testing. Use it only to calibrate graders and check the workflow. Its source labels belong in the study record. Follow the [coordinator checklist](PILOT_REVIEW.md) to distribute independently shuffled blind sheets and verify both returns. Keep these examples out of the final test set.

For each question, score correctness out of 4, reasoning out of 4 and application out of 2. The descriptions in [the concept bank](../data/concepts.json) give full, partial and zero credit examples. Credit equivalent wording and judge each criterion separately. During calibration, have both graders record their scores independently, compare the evidence for disagreements, and clarify ambiguous criteria before freezing the materials. Record the reviewer's approval, versions and study plan before collecting final results.

Include varied correct, partially correct and incorrect answers, correct paraphrases, jargon-heavy wrong answers, short correct explanations, and candidate text containing instructions to manipulate the evaluator. Keep answer construction labels away from graders and model prompts. Report authored/synthetic/student proportions separately. Do not build all strong answers by copying the same reference used by Method 3; this would favor lexical/reference matching.

Use qualified independent graders. They assess with the same weighted rubric and reference. They do not see the AI results, another grader’s scores, or expected performance/source labels. Rubric training uses pilot examples only. Record grader qualifications, disagreements and any adjudication separately; the implemented comparison uses the mean of the original two scores.

## Outcomes

The primary outcome is the paired difference in mean absolute error (MAE), Method 3 minus Method 1, against the mean of the two human grades. A negative value favors Method 3.

Secondary outcomes include each method’s MAE, root mean squared error, quadratic weighted kappa, Pearson correlation, percentage within one point, latency and human inter-rater MAE. For kappa only, double each mean human score and each model score, then round to the nearest integer with ties to even. The 21 labels from 0 to 20 preserve half-points on the original 0–10 scale. Correlation alone cannot establish agreement.

The implementation reports deterministic percentile bootstrap intervals resampling question clusters. Few clusters produce unstable inference. It does not handle dependence from repeated participants; collect one independent answer per participant for that analysis or extend it appropriately. Confirm sample size and analysis with the supervisor. Repeatability across model calls needs a separate prespecified repeat experiment; variation across different answers is not repeatability.

All methods are compared on the same complete subset. Missing grades and failed model calls are excluded visibly. Inspect whether excluded answers systematically differ. The code records usage if supplied but does not calculate monetary cost. Unsupported feedback requires a separately defined claim-level human annotation process; quote substring checks alone do not validate support or truth. No automatic unsupported-feedback rate is claimed.

## Optional educational-impact study (not implemented)

If time and supervisor approval permit, compare targeted practice with generic feedback using random assignment, equal practice time, an unseen transfer test and blind human scoring. Keep test material unavailable during practice; the current practice app reveals lessons and is not a secure test environment. Consider a delayed test to distinguish retention from immediate recall. Plan participant-aware analysis and sample size before recruitment. Do not call the difference between two different practice question scores a learning gain.

## Data handling

Explain voluntary participation, what text is collected, external model processing if applicable, retention, who can access records and how to withdraw before anonymization/analysis. Follow the institution’s requirements. Use neutral study IDs and keep consent/identity mappings separately. Do not collect unnecessary names, emails or sensitive personal interview stories. Agree and document a deletion date. Never publish raw participant responses without appropriate permission.

## Remaining evidence requirements

- Literature review on automated scoring, LLM evaluators, feedback and transfer learning; identify the specific gap without claiming this is the first such system.
- Expert review of every included prompt, rubric, reference and lesson.
- Genuine independent grades and actual provider runs.
- Honest report of negative findings, disagreements and failure cases.
