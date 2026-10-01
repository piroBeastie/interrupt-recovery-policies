# Phase 4 — hand-validation design, for reviewer sign-off

**Purpose.** Every number in RESULTS.md comes from rule-based verifiers written alongside
the experiment. Nothing so far establishes that those rules agree with a human reading. If
they don't, the pass rates measure the verifiers rather than the policies. PLAN.md sets the
bar at **90% agreement**; below that, verifiers get fixed and results are rescored — no
regeneration, because scoring runs on stored text.

## What has been built

| | |
|---|---|
| sample | 50 effective responses, stratified by (policy × rule label) |
| coverage | all 24 non-empty cells across 6 policies × 4 labels |
| source | qwen2.5:7b, base-pass-restricted (251 tasks), all 3 cut points |
| sheet | `qwen2.5_7b-instruct-q4_K_M_sheet.md` — blind |
| key | `..._key.json` — written separately, not opened until labelling is done |
| scorer | `interrupt/score_labelling.py` — agreement overall and by policy / kind / label |
| categoriser | buckets each disagreement by cause: marker-only, closing-phrase casing, hyphenation under title case, language detection, word-boundary matching, other |
| guide | `HOW_TO_LABEL.md` — worked examples, **all invented**, none from the sheet |

## What is hidden, and why

Shown: the original request, what the user said mid-stream, the constraints now in force,
and the full effective response.

Hidden: **the rule-based verdict, the failure label, and which policy produced it.**

Policy is hidden even though it isn't needed to judge the constraints, because knowing a
response came from `continue-turn` would prime the labeller toward the duplication the study
is about. Item order is randomised after stratification so the strata aren't inferable from
position.

## Who labels, and who must not

The labeller is the **user**. Not the AI assistant: it wrote the verifiers, so its agreement with
them would be circular — "the scorer agrees with the scorer". Not the reviewer either, for
the same independence reason applied one step out.

## Rubric wording — already corrected once

The first draft of the sheet said "ends with the exact phrase", which reads as
case-sensitive. `check_ends_with` lowercases both sides, so a labeller following that wording
would have failed responses the rule passes, and the agreement number would have measured
the sheet's prose rather than the verifier. Every constraint line now states what the
verifier literally checks — whole-word matching, that a line needs a marker to count as an
item, that a hyphenated word needs only its first letter capitalised, that the closing
phrase may sit on the last item's line.

The labeller is instructed to apply each rule **literally**, including where it feels wrong,
and to note item numbers where they hesitated. Hesitations are the signal for where a
literal rule and a reasonable reading diverge.

## Two weaknesses — both need a ruling

**1. Stratification makes the raw agreement rate non-representative.**

Stratifying by label over-samples the rare cells. Measured:

    sample     : 18/50 rule-PASS  (36%)
    population : 58.5% rule-PASS  (n = 13,554)

So failures are over-represented by roughly 22 points. If the verifiers err differently on
passes than on failures — plausible, since a failure can be produced by any one of several
constraints — the raw agreement percentage will not equal the population agreement rate.

Options:
- (a) Report the raw stratified rate, and state plainly that it is a rate over a
      deliberately balanced sample, not a population estimate.
- (b) Also report a **post-stratified** estimate, reweighting each cell by its population
      frequency. Cheap to compute, gives a defensible population figure, but some cells have
      1–2 items so the weights are noisy.
- (c) Both: stratified rate as the headline (it is what the 90% bar was written against),
      post-stratified as a robustness line.
Recommendation: **(c)**.

**2. n = 50, single labeller, not naive.**

At 50 items, 45/50 = 90% carries a 95% CI of roughly [78%, 97%] — so a result at the
threshold cannot distinguish "comfortably above" from "below". And a single labeller gives
no inter-rater reliability; the labeller also knows the study's hypotheses, so blinding the
policy reduces but does not eliminate expectancy effects.

PLAN.md specifies 50. Worth knowing the threshold is not a sharp instrument at that size. If
agreement lands between 85% and 93%, a second block of 50 would be the cheap way to resolve
it — no generation required, only labelling time.

## After labelling

    python -m interrupt.score_labelling labelling/qwen2.5_7b-instruct-q4_K_M_sheet.md

Reports agreement overall and split by policy, interruption type and rule label, then lists
every disagreement with its cause. A cause that is not "other" points at the verifier; a
cause of "other" usually points at a labelling slip. Verifier fixes get a regression test and
a rescore.

Until this round closes, RESULTS.md §10 carries "the verifiers are not yet human-validated"
as a live threat to validity, and the paper draft does not start.
