# Pilot: recovery policies for mid-generation interruption (Sep 20 2026)

Model: Qwen2.5-1.5B-Instruct, Q4_K_M, CPU, greedy. 6 list tasks x 3 verifiable constraints
(exact item count, required keyword, word limit). Interruption at 40% of the base response.
Two interruption types: revision (change item count) and additive (add a required keyword).
Three policies: continue (keep partial as assistant turn, add user turn), rewind (drop trailing
incomplete line, then continue), restart (discard partial, re-ask with merged request).

## Results (n=6 per cell; 4/6 base responses passed uninterrupted)
kind      policy    pass  inertia  displ  both | last-turn-only pass | retracted words | regen tokens
revision  continue     0        5      0     1 |                   4 |             0.0 |        64.5
revision  rewind       2        3      0     1 |                   4 |             6.0 |        62.8
revision  restart      2        2      1     1 |                   2 |            18.0 |        75.2
additive  continue     0        4      0     2 |                   4 |             0.0 |        36.5
additive  rewind       1        3      1     1 |                   4 |             6.0 |        32.8
additive  restart      4        0      0     2 |                   4 |            18.0 |        62.2

## Headline
- "continue" scores 0/12 on the effective response (everything the user received) but 8/12 on the
  new turn alone: the model re-emits a full corrected list instead of continuing, so the user ends
  up with duplicated items. The accounting choice (effective vs last-turn) flips the verdict.
- "restart" wins on correctness (6/12 overall, 5/8 on base-passing tasks) at the cost of retracting
  ~18 already-shown words per case (3x rewind's cost).
- "rewind" (one line) is in between: 3/12.

## Caveats
1.5B model, n=6, one cut point, one rewind depth, no "continue-with-instruction" policy yet,
no restart-with-trace. These are pipeline-validation numbers, not paper numbers.
