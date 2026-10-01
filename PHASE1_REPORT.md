# Phase 1 report — environment, testbed, smoke test

Date: 2026-09-20. Machine: Windows 11, RTX 4060 Laptop (8 GB), Ollama 0.34.2, Python 3.11.9.

## Acceptance checks (PLAN.md Phase 1)

| check | status |
|---|---|
| Ollama installed and sees the GPU | yes — CUDA0, compute 8.9, 100% GPU offload, iGPU correctly dropped |
| 1.5B pulled, smoke run | yes — 190 generations, 2:45 |
| pilot.py refactored into a package | yes — tasks / verifiers / policies / scoring / run / summarize |
| verifier unit tests pass | yes — 91 tests, 0.12 s |
| smoke summary table printed | yes — below |
| runtime estimate for the 7B grid | yes — measured, below |

## What was built

    interrupt/tasks.py       deterministic task generator (6 domains x 10 topics x 5 combos = 300)
    interrupt/verifiers.py   7 constraint checkers + axis table for independence
    interrupt/scoring.py     pass/inertia/displacement/both labelling
    interrupt/policies.py    the 6 policies + text surgery (cut, rewind, join)
    interrupt/run.py         resumable runner, one flushed JSONL row per generation
    interrupt/summarize.py   6 tables + bootstrap CIs clustered on task
    tests/                   91 unit tests

## Three things measured, not assumed

**Ollama assistant prefill works.** A trailing assistant message genuinely continues
(`"1\n2\n3"` -> `"\n4\n5\n6..."`), so the continue and rewind policies are implementable as
designed. The handoff flagged this as the main technical risk; it is not one.

**Greedy generation is reproducible** at `temperature=0, seed=0` — identical output across
repeated identical calls.

**The pilot's phenomenon reproduces.** After an interruption the model re-emits text it has
already shown, which is the mechanism behind the effective/last-turn gap.

## Two design faults found and fixed before the main runs

**D11 — the rewind policies were ill-defined on prose.** Only 173/300 tasks carried an item
count, so the rest were answered as prose with no line breaks. `rewind-line` kept *nothing*
on 40% of runs (silently becoming an unmerged restart); `rewind-half` left a mid-sentence
fragment on 100%. The tell: `rewind-half` retracted *fewer* words than `rewind-line`
(27.9 vs 36.0) yet scored *worse* (3.3% vs 16.7%) — the ranking was driven by fragment
damage, not rewind depth. Fixed by making list format a property of the testbed: every
prompt asks for a bulleted list, with `item_count` remaining an optional constraint on top.

**D2 — `rewind-half` is now "keep the first floor(n/2) complete items".** The originally
proposed alternative ("rewind to the last list item") was discarded after being shown
identical to `rewind-line` on every input tested — it was not a distinct policy at all.

Verified on a re-run smoke:

| metric | before | after |
|---|---|---|
| rewind-line kept nothing | 12/30 (40%) | 0/30 |
| rewind-half left a fragment | 30/30 (100%) | 0/30 |
| base responses with no list | 5/10 | 0/10 |
| rewind-line mean retracted | 36.0 w | 5.8 w |
| rewind-half mean retracted | 27.9 w | 17.8 w |

The cost axis is now monotonic (5.8 < 17.8 < 31.8 words), which Figure 1's Pareto plot needs.

## Smoke results — qwen2.5:1.5b, 10 tasks, cut 0.5, base-passing tasks only (n=15/cell)

    policy                 effective    last-turn      gap    retracted_w
    continue                   13.3%        46.7%   +33.3            0.0
    continue-instructed        20.0%        33.3%   +13.3            0.0
    rewind-line                26.7%        53.3%   +26.7            5.8
    rewind-half                 6.7%        66.7%   +60.0           17.8
    restart-merged             73.3%        73.3%    +0.0           31.8
    restart-with-trace         60.0%        60.0%    +0.0           31.8

Duplication (all tasks): `continue` produces 2.21 excess items on 73.7% of runs; both
restart policies produce none. That is the mechanism behind the gap.

**Read these with three caveats.** (1) The `+0.0` gap for the restart policies is true *by
construction* — when the partial is discarded the effective response *is* the last turn. It
is a definition, not a finding, and belongs in the paper as such. (2) n=10 tasks, one cut
point, a 1.5B model: pipeline validation, not paper numbers. (3) `continue-instructed` did
not rescue the continue family here (20% vs restart's 73%), so the "one system-prompt line
fixes it" story does not hold at 1.5B. Whether it holds at 7B is an open question.

## Runtime — measured, not extrapolated

`300 tasks x (1 base + 3 types x 3 cuts x 6 policies) = 16,500 generations per model.`

| model | s/generation | full grid |
|---|---|---|
| qwen2.5:7b-instruct-q4_K_M | 1.41 (measured, warm, n=16) | **6 h 29 m** |
| llama3.1:8b-instruct-q4_K_M | ~1.47 (scaled from 7B) | ~6 h 45 m |
| qwen2.5:1.5b-instruct-q4_K_M | 0.87 (measured, n=190) | ~4 h 0 m |

Total for all three: roughly 17 hours. An earlier estimate of 16.3 h for the 7B alone was
an extrapolation from 1.5B throughput by model size; the real figure is ~2.5x better, so no
grid reduction is needed and the full design runs within PLAN.md's budget.

## Decisions taken

D8 keep forbidden-word axis and report bind rate · D10 keep stopword language heuristic,
validate in Phase 4 · D11 list format is testbed · D2 rewind-half = half the complete items
· grid = full, no reduction. D4/D5/D6/D7 resolved by the AI assistant and documented in
DECISIONS.md. D1 (policy vs baseline) and D3 (frontier API) remain open and block nothing.
