# Hip-Flip Cost: where the body faces vs where it moves (DRAFT — ≤2,000 words at filing)
Track: Open. Status: scaffold; [REAL RESULT] placeholders only — no synthetic numbers in final.
## Question
Stopwatch drill times compress a cut into one number. 10 Hz tracking lets us ask a sharper question: after a prospect changes direction, how long do his hips keep pointing the old way, and does that lag predict regular-season performance once position and draft slot are accounted for?
## Method
Per Combine drill attempt we compute misalignment integral (deg·s between orientation and movement direction in the cut window), hip-flip latency (time from misalignment >15° back to ≤15°), speed retention, exit burst and curvature. Features must pass a reliability gate (ICC/split-half across repeated attempts ≥ [THRESHOLD]) before outcome modelling. Game outcome [DEFINE: separation/YAC proxy from game tracking] is position-normalised and residualised on draft slot; grouped CV by player, bootstrap CIs, FDR across candidates, temporal holdout by class year.
## Results
[REAL RESULT: n prospects/attempts, reliability table] [REAL RESULT: residual effect + 95% CI] [REAL RESULT: position split] [REAL RESULT: stopwatch-only baseline vs +hip-flip comparison]
## Football implication
[REAL RESULT: one scout-usable flag + its false-positive cost] If the effect does not survive adjustment, this section reports the null and the entry is not filed as a positive claim.
## Limitations
[REAL RESULT: sample sizes, drill coverage, outcome proxy validity, angle-convention checks]
Figures (≤9): 1 trace+alignment · 2 reliability · 3 residual effect w/ CI · 4 position split.
