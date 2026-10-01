# PLAN.md — phases, each with an acceptance check. Do not skip ahead.

## Phase 1 — Environment + testbed (target: 1 session)
1. Confirm Ollama is installed and sees the GPU (`ollama ps`, nvidia-smi). If not installed,
   tell the user the exact download step; do not install system software silently.
2. Pull qwen2.5:1.5b-instruct-q4_K_M first (smoke), then qwen2.5:7b-instruct-q4_K_M and
   llama3.1:8b-instruct-q4_K_M.
3. Refactor pilot.py into a package:
   - tasks.py: task generator (6 domains x 3 constraints), deterministic from a seed,
     writes tasks.jsonl. Constraints must be independent (no two on the same axis).
   - verifiers.py: one function per constraint type; unit tests in tests/.
   - policies.py: the six policies. "Effective response" is defined per policy and documented.
   - run.py: resumable runner; args --model --policies --cuts --limit; one JSONL row per gen.
   - summarize.py: tables (overall and base-pass-restricted) and the cost/correctness Pareto.
4. Retraction scoring rule: the retracted constraint becomes "don't-care"; all others must hold.
5. Smoke test: 10 tasks x 3 interruption types x 6 policies x 1 cut on the 1.5B model.
Acceptance: all verifier tests pass; smoke summary table printed; runtime estimate for the
full 7B run shown to the user. STOP and wait for confirmation.

## Phase 2 — Main runs (overnight, one model at a time)
- Full grid on 7B: 300 tasks x 3 types x 3 cuts x 6 policies = 16,200 generations.
  If the estimate exceeds ~10 h, propose a reduced grid (e.g. 2 cuts, 200 tasks) — ask first.
- Then llama3.1:8b. Then 1.5B as small baseline.
Acceptance: results/<model>.jsonl complete, summarize.py runs clean, no missing cells.

## Phase 3 — Analysis
- Table 1: pass rate by policy x interruption type (per model), overall and base-pass-restricted.
- Table 2: same, scored on last turn only. The gap between Table 1 and 2 is a headline result.
- Figure 1: Pareto — pass rate vs. mean retracted tokens, one point per policy, per model.
- Figure 2: pass rate vs. cut point per policy (does the best policy depend on how far in?).
- Failure-mode breakdown (inertia / displacement / both) per policy.
- Duplication rate for continue-family policies (items in effective > expected).
- Bootstrap CIs on all pass rates.
Acceptance: a RESULTS.md with every number traceable to a script and results file.

## Phase 4 — Hand verification (user)
- Sample 50 effective responses stratified by policy and label; user labels them blind.
- Report agreement between rule-based labels and human labels. If < 90%, fix verifiers,
  re-run summarize.py (no new generation needed).

## Phase 5 — Paper
- LaTeX, ACL template, 8 pages + appendix. Sections: intro, related work (from PROJECT_RULES.md
  list), testbed, policies, results, analysis, limitations (text-only, 4-bit models, synthetic
  tasks, no voice), conclusion. Release code + tasks.jsonl + results.
- User writes the abstract and limitations first; the AI assistant writes the rest, then reconciles.
- Reviewer-proofing: an "accounting" paragraph explaining why effective-response scoring is
  the right metric for voice and chat-with-visible-partials, and last-turn for editable UIs.

## Open decisions (log answers in DECISIONS.md)
- D1: Is "continue-instructed" a policy or a baseline? (Recommendation: policy; it's what a
  careful product would ship.)
- D2: Rewind-half = half the partial by tokens, or back to the previous list item? (Both are
  defensible; pick one and state it.)
- D3: Include one frontier model via a free-tier API if the user provides a key? (Optional.)

---

# ADDENDUM — 2026-09-20 (reviewer-directed amendments)

The plan above is unchanged. These items were added after Phase 1 and are recorded here so
the plan and the work do not drift apart. Full rationale in DECISIONS.md.

## A1. Generation count is 16,500 per model, not 16,200
Phase 2 counts `300 x 3 x 3 x 6 = 16,200` interrupted generations. The runner additionally
produces one uninterrupted **base** response per task (+300), which PROJECT_RULES.md requires for
base-pass restriction. Both numbers are correct; they count different things. The paper
states 16,500 total, of which 16,200 are interrupted.

## A2. Seventh policy: continue-inline
Added at reviewer request. Raw `/api/generate` with `raw: true`, the assistant turn left
open and the interruption spliced inline, so generation resumes inside the model's own turn
with no turn boundary. The existing `continue` is renamed `continue-turn`; results already
written keep the old label and are normalised on read, since results are append-only.

Run as a separate symmetric pass over the same tasks for each model, **after** both main
runs complete (2,700 generations per model). It is deliberately absent from the default
`POLICIES` list so an in-flight or resumed run cannot change shape.

**Hard gate:** the raw template must be empirically verified before this pass runs — BOS
handling and genuine mid-turn resumption. Templates are logged verbatim in DECISIONS.md.

## A3. The 1.5B baseline gets a full grid
PLAN.md Phase 2 already says "Then 1.5B as small baseline"; the launched job omitted it.
Confirmed: the full 16,500-generation grid runs on qwen2.5:1.5b, queued **after**
continue-inline on both main models. Phases 3 and 4 proceed without waiting for it.

## A4. Prose stratum (D11 follow-up)
Every task prompt asks for a bulleted list, because the rewind policies are undefined
without line boundaries. This is a stated limitation: **all main findings are about
list-structured responses.** A 50-task prose stratum with sentence-level rewind units runs
after the main models and is reported separately; it does not enter the main tables.

## A5. Compute cost accounting
Prompt cost is measured by deterministic tokenisation of the GGUF vocabulary
(`llama_cpp`, `vocab_only`), not Ollama's `prompt_eval_count`, which varies with caching.
Generated tokens continue to come from `eval_count`. Two accountings are reported:
**no-cache** (every prompt token) and **KV-reuse** (only tokens not already cached before
the interruption).

## A6. Phase 2 acceptance is machine-checked
"No missing cells" is enforced by `interrupt/verify_complete.py`, which also asserts that
the maximum prompt length stayed below `num_ctx` and that provenance is single-valued. It
exits non-zero on any failure and gates Phase 3.

## A7. Determinism check
After the qwen run, 20 rows written before the first restart are regenerated and compared
byte-for-byte. The exact-match rate is reported as evidence that stopping and resuming the
run did not affect results.
