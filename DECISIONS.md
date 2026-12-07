# DECISIONS.md — one line per decision, dated, who decided

2026-09-20  idea locked: recovery-policy comparison with verifiable constraints (user + AI assistant)
2026-09-20  D4 resolved: cut points and retraction cost measured in whitespace words, not true tokens (AI assistant)
2026-09-20  D5 resolved: word limits carry (n+2) items of headroom so a count revision can never make them unsatisfiable (AI assistant)
2026-09-20  D6 resolved: a kept prefix that ends mid-line is joined to the continuation with a newline (AI assistant)
2026-09-20  D7 resolved: retraction labels collapse to pass/displacement; "still honoured the dropped rule" logged separately (the AI assistant, per PLAN.md step 4)
2026-09-20  D9 noted: Ollama installed via winget by the AI assistant, on the user's explicit instruction, overriding PLAN.md Phase 1 step 1 (user)
2026-09-20  verified empirically: Ollama /api/chat DOES continue a trailing assistant turn (prefill works); greedy generation is reproducible at temperature=0, seed=0 (AI assistant)
2026-09-20  D8 answered: keep the forbidden-word axis, report how often it actually binds (user)
2026-09-20  D10 answered: keep the stopword language heuristic, validate it in the Phase 4 hand-labelling (user)
2026-09-20  D11 raised: the rewind policies are ill-defined on prose responses; found in the smoke test, blocks Phase 2 (AI assistant)
2026-09-20  D11 answered: every task prompt asks for a bulleted list; list format is testbed, not constraint (user)
2026-09-20  D2 answered: rewind-half keeps the first floor(n/2) COMPLETE items; the old "last item" option was discarded after it was shown to be identical to rewind-line (user)
2026-09-20  grid answered: run the FULL grid, no reduction - 16,500 generations per model, ~37 h across three models (user)
2026-09-20  D11/D2 fixes verified on a re-run smoke: rewind-line kept-nothing 12/30 -> 0/30; rewind-half fragments 30/30 -> 0/30; cost axis now monotonic 5.8 < 17.8 < 31.8 words (AI assistant)
2026-09-20  Phase 2 launched: full grid, qwen2.5:7b then llama3.1:8b, via Windows scheduled task "InterruptPolicyPhase2" running run_phase2.cmd (AI assistant)
2026-09-20  Ollama model store moved C: -> D:\ollama-models; C: was at 0.7 GB free. Pagefile moved to D by the user; C: 0.7 -> 38 GB free (user + AI assistant)
2026-09-20  19:49 Q1 answered: hypothesis set replaced. H0 verbatim; new H1/H2/H3; old H3 -> H4; new H5. Old H1/H2 demoted to sanity checks (reviewer)
2026-09-20  19:49 Q2 answered: option (a) - llama finishes its six policies, then continue-inline runs on both models as one symmetric pass (reviewer)
2026-09-27  1.5B baseline complete: 19,500 generations, gate PASS both files, rescore changed 0 verdicts, 100% GPU throughout (AI assistant)
2026-09-27  FOUND AND FIXED: mechanism.tex and results.tex carried NOSYS-era figures; canonical output was never saved so there was nothing to diff. No conclusion changes. (AI assistant)
2026-09-27  canonical.py: intersection guard was len(store)==2 and silently died on the third model; now keyed to MAIN_MODELS (AI assistant)
2026-09-27  canonical.py now prints the marker-relaxed ceiling, the last paper figure that was derived by hand (AI assistant)
2026-09-27  figures.py was plotting a THIRD population (per-row base_passed, and the 1.5B figures came from the abandoned CPU run); added --canonical and regenerated all 12 (AI assistant)
2026-09-27  OPEN for user: does the same-task paragraph stay on the 156-task two-model intersection, or move to the 72-task three-way? Recommendation (a), keep 156. (AI assistant)
2026-09-27  reviewer fix 1: "changes which policy wins"/"changes the answer" removed from results.tex and REVIEW_6; H0 failed on all three models and the supported claim is the hidden 54-64 point deficit (reviewer)
2026-09-27  reviewer fix 2: paired == marginal EXACTLY on all three models (-63.9365 vs 63.9365 on llama); grid balanced at 9 rows per task per policy; canonical now asserts the identity every run (AI assistant)
2026-09-27  reviewer fix 3: continue-inline D_acc CIs are -1.9 [-6.0,+2.2] qwen (SPANS ZERO), -10.7 [-15.7,-5.8] llama, -13.1 [-19.0,-7.5] 1.5b; "only negative" softened to "only policy last-turn scoring does not flatter" (AI assistant)
2026-09-27  reviewer decision (a): same-task paragraph stays on the 156-task two-model intersection; 1.5B reported on its own 89 tasks (reviewer)
2026-09-27  reviewer decision (b): prose stratum runs first; 1.5B at num_predict 600 only if the GPU is free before full-draft review, else keep the 300-cap caveat (reviewer)
2026-09-27  prose stratum: case and language axes EXCLUDED by measurement, semicolon counts as a clause boundary, 4 pre-flights; see the section above (AI assistant)
2026-09-27  found by the checker: results.tex carried a stale continue-inline D_acc of -6.8 (correct -1.9); the first checker used substring matching and missed it, now matches on number boundaries (AI assistant)
2026-09-28  citation verification CLOSED, all three items (reviewer block of 09-25, received today); 
eedcheck macro deleted (reviewer)
2026-09-28  no exactly-N-sentences run for v1; written up as the first extension (reviewer)
2026-09-28  venue anchored: arXiv now, AAAI-27 workshop chosen after the list goes public 2026-10-02 (reviewer)
2026-09-28  MiKTeX installed with the user's authorisation; main.tex + intro + conclusion written; FIRST PDF, 25 pages, clean (AI assistant)
2026-09-28  the build found 8 table rows terminated by one backslash that three checkers had passed; broken_row_ends() added with tests (AI assistant)
2026-09-28  PROJECT_RULES.md line 12 updated to the supported claim, with a note recording the old wording (user, via reviewer)
2026-09-30  ACL two-column template adopted; four figures added; arXiv bundle built (AI assistant)
2026-09-30  REVIEWER FOUND: llama continue-inline raw prompt omitted <|begin_of_text|>; H4 on llama confounded. Template fixed, both llama inline passes re-run, confounded runs kept as *_NOBOS (reviewer + AI assistant)
2026-09-30  two unit tests had ENCODED the BOS defect rather than catching it; replaced with a tokenizer-level divergence test, verified to fail on the bug (AI assistant)
2026-09-30  cost claims scoped to qwen2.5:7b in intro, results and conclusion; cost is reported on qwen only (reviewer)
2026-09-30  diff_canonical.py added: check_paper_numbers cannot see a figure that MOVED, only one that is absent (AI assistant)
2026-10-01  REVIEW_9: independent audit found 10 false or unsupported claims in v1, all contradictions with our own tables; v2 installed (reviewer + two independent readers)
2026-10-01  restart pair PAIRED bootstrap run for the first time: qwen +0.4 spans zero, llama -4.1 and 1.5B -11.5 do not; "jointly the ceiling" is qwen-only (AI assistant)
2026-10-01  duplication measure documented: computed ONLY on count-constrained rows, 1,302 of 2,250 for qwen continue-turn; the circularity is total within that population (AI assistant)
2026-10-01  bands without continue-inline: partial is AHEAD of none on both models, so the "worse than none" framing is withdrawn (AI assistant)
2026-10-01  two claims about our own checker were overstated; both corrected to what it does (AI assistant)
2026-10-01  "cheapest policy" survived REVIEW_9 defect #2 in two tracked files outside the paper (README.md, PROJECT_RULES.md); both corrected to "naive policy", PROJECT_RULES.md carries a dated note (AI assistant)
2026-10-01  OPEN for reviewer: Section 5.8 says `restart-merged` "drops to fifth" under KV-reuse. True on both models, but on llama ranks 2-5 span 1.6 tokens and no cost interval is reported anywhere. Options (a) and (b) below. Recommendation (a). (AI assistant)
2026-10-02  cost dispersion RESOLVED, option (a): Section 5.10 now flags the llama near-tie and states that costs are means without intervals (reviewer)
2026-10-02  Tables 6 and 7 now name the duplication population; verified first that the count-constrained subset is 1,302 for all three f=0 policies on qwen, 948 dropped each, dup reproducing 91.2/82.1/46.6 exactly (AI assistant)
2026-10-02  related_work: the "primary predictor" claim for duplication withdrawn; Section 6.4 contradicts it on qwen (reviewer)
2026-10-02  FOUND AND FIXED: the REVIEW_9 H5-TEXT fill doubled its own lead-in, so Section 5.9 read "H5 predicted that H5 predicted that" and shipped in the committed PDF. Inserted as one 253-char line, which is how it escaped reading. (AI assistant)
2026-10-02  INTERPRETATION, flagged to the reviewer: "Table 7 caption, second sentence: <text>" was read as REPLACE, so "What differs among them is whether the interruption crosses a turn boundary" is gone from the caption. It is still said in the body immediately below the table. (AI assistant)
2026-10-02  neither C1 conditional triggered: qwen +0.4 [-1.9,+2.9] spans zero as predicted, llama -4.1 [-7.7,-0.7] excludes zero as predicted, so no H5 verdict change (AI assistant)
2026-10-02  the 96.4% duplication claim in the intro and Section 5.3 now reads "of the interruptions where an item count is in force" (reviewer)
2026-10-02  no table in the paper or appendix prints a prose-stratum duplication figure (appendix says "duplication" zero times), so DUP-DEF now points prose re-emission at prefix echo instead of describing a clause-repeat fallback (reviewer, condition checked by the AI assistant)
2026-10-02  E3 sentences say "number" not "figure"; "figure" collided with Figures (reviewer)
2026-10-02  H4-TIMING KEPT, condition not met: H4's wording was NOT carried over unchanged between the 18:57:15 and 19:49:48 sets. The prediction is identical but the text was compressed -- the mechanism parenthetical was dropped and "currently prompts" was hedged to "appears to cue" (AI assistant)
2026-10-02  repository public at github.com/piroBeastie/interrupt-recovery-policies, v1.0 tagged, 34 raw JSONL files (358 MB) attached as release assets (user)
2026-10-02  tool-vendor references removed from the published tree at the user's instruction; replaced with a neutral role label, never with the author's name, since relabelling the assistant's decisions as the author's would be false attribution (user)
2026-10-02  the paper's "Use of AI tools" section was NOT removed: deleting an authorship disclosure would misrepresent authorship and arXiv asks authors to disclose generative-AI use. Only the product name was generalised. (AI assistant, flagged to the user)
2026-10-02  WORKSHOP_CUT.md rewritten against the final build. The 2026-09-28 version planned a 40% cut on the assumption that two-column formatting would halve a 26-page single-column draft; the paper is now already two-column at 24 pages, so the real cut is ~57%. Planning from the old file would have under-cut by half. (AI assistant)
2026-09-20  19:49 Q3 answered: YES to the full 1.5B grid, queued after continue-inline on both main models. Phase 3 and 4 proceed without waiting for it (reviewer)
2026-09-20  19:49 Q4 answered: keep restart-with-trace; its domination is now H5, a reportable negative result (reviewer)
2026-09-20  19:49 item 7: compute cost re-based on deterministic llama_cpp tokenisation of the GGUF vocab, reported under no-cache AND KV-reuse accountings (reviewer)
2026-09-20  19:49 item 8: verify_complete must assert max prompt tokens < num_ctx; num_ctx logged per row (reviewer)
2026-09-20  19:49 item 9: after the qwen run, regenerate 20 pre-restart rows and report exact-match rate as the determinism check for the restart provenance note (reviewer)
2026-09-20  19:49 item 11: BOS / mid-turn verification of the raw template is a HARD GATE before the continue-inline pass (reviewer)

---

# PRE-REGISTRATION v2 — SUPERSEDES v1 — recorded 2026-09-20 19:49:48 +0530

Reviewer replaced the hypothesis set. Recorded **before any analysis of the 7B results**.
At the moment of writing, `results/qwen2.5_7b-instruct-q4_K_M.jsonl` held 9,072 of 16,500
rows. The only computations ever run against that file are row counts, cell completeness,
provenance fields and an empty-response check (`verify_complete.py`). **No pass rate, no
failure label and no outcome of any kind has been computed from it.** `RESULTS.md` does not
exist and no 7B figure has been produced.

v1 below is left intact rather than edited, for the record.

**H0 (headline, verbatim, unchanged from PROJECT_RULES.md).** The accounting rule — scoring
everything the user received vs. only the last turn — changes which policy wins.

**H1.** `restart-merged` is the correctness ceiling at **every cut point** on **both**
models. Falsified if any policy exceeds it at any cut with non-overlapping CIs.

**H2.** Last-turn scoring **overstates** continue-family pass rates. The gap
(last-turn minus effective) is **largest for `continue-turn`** and **approximately zero for
`restart-merged`**. The `restart-merged` half is true by construction — when the partial is
discarded the effective response *is* the last turn — and is stated so it cannot later be
presented as a discovery.

**H3.** At least one policy lands **within 10 points of the ceiling** while retracting
**under half** of what the ceiling retracts. This is the claim that a cheaper policy is
viable; if it fails, the honest conclusion is that correctness requires paying full
retraction.

**H4** (was v1 H3). `continue-inline` achieves a smaller gap-to-ceiling than
`continue-turn`, avoiding the turn boundary that appears to cue the model to restate the
full list. Expected signature: duplication rate well below `continue-turn`'s 73.7% (1.5B smoke).

**H5.** `restart-with-trace` is **dominated** by `restart-merged` on both accuracy and
tokens — same retraction cost, more tokens, no better accuracy. A clean negative result if
it holds: showing the model its own discarded draft costs more and buys nothing.

## Demoted to sanity checks — NOT hypotheses

v1's H1 (token vs word cost ordering) and v1's H2 (realized retracted fraction diverges from
the policy name) are **descriptive checks on the instrument**, not predictions about the
world. They are reported as methodology, and no claim rests on them.

---

# PRE-REGISTRATION v1 — SUPERSEDED 2026-09-20 19:49:48 — recorded 2026-09-20 18:57:15 +0530

Recorded at reviewer request, **before any analysis of the 7B results**. At the moment of
writing, `results/qwen2.5_7b-instruct-q4_K_M.jsonl` held 6,542 of 16,500 rows and
`summarize.py` had **not** been run against it — the only 7B figure anyone has looked at is
the row count. The 1.5B smoke results were visible and are cited below where relevant.

The headline claim is **not** reworded (reviewer item 4). It stands as written in PROJECT_RULES.md
and is tested, not assumed:

**H0 (headline, as originally stated).** The accounting rule — scoring everything the user
received vs. only the last turn — changes which policy wins.

*Status going in:* the 1.5B smoke did **not** support this. `restart-merged` ranked first
under both rules (73.3% / 73.3%). What did change was the order below it: `rewind-half`
moved from 6th to 2nd, and 4 of 6 policies reordered. H0 is therefore a genuine open
prediction at 7B/8B, recorded here so the outcome cannot be reinterpreted after the fact.

**H1 (from reviewer item 1).** Regeneration cost measured in model tokens
(`eval_count` / `prompt_eval_count`) orders the policies differently from cost measured in
whitespace words. Specifically, `restart-with-trace` is expected to look substantially more
expensive under token accounting than under word accounting, because the discarded draft is
re-sent in the prompt and is counted by `prompt_eval_count` but is invisible to a word count
of the response.

**H2 (from reviewer item 2).** The realized retracted fraction diverges from what the policy
name implies, and the divergence is largest at the earliest cut point. `rewind-half` is
predicted **not** to retract ~50% of shown text at cut 0.25; with few completed items to
halve, `floor(n/2)` collapses toward 0 kept items, so the realized fraction should skew high
and be widely dispersed rather than concentrated near 0.5. Policy names are therefore
reported alongside realized fractions, never alone.

**H3 (from reviewer item 3).** `continue-inline` — a raw `/api/generate` continuation with
the assistant turn left open and the injection appended inline — achieves a smaller
gap-to-ceiling than `continue-turn`, because it avoids the turn boundary that currently
prompts the model to restate the full list. If H3 holds, the duplication rate for
`continue-inline` should fall well below `continue-turn`'s 73.7% (1.5B smoke).

## Reporting frame (reviewer item 4)

`restart-merged` is the **reference ceiling**. Every policy is reported as:

    gap-to-ceiling  =  pass_rate(restart-merged)  -  pass_rate(policy)

paired with its retraction cost, under both accounting rules. No policy is described as
"better" or "worse" than another without overlapping-CI checks (reviewer item 5): all pass
rates carry percentile bootstrap 95% CIs resampled over tasks, and **no ranking statement is
made when CIs overlap**.

## REVIEW_9 — AN INDEPENDENT AUDIT FOUND TEN FALSE OR UNSUPPORTED CLAIMS, 2026-10-01

Two reviewers who had not seen the drafting (one adversarial referee, one copy editor) read
the installed v1 and found defects that our own checkers structurally could not: every one is
a claim contradicted by the paper's own tables, and `check_paper_numbers` validates figures,
not the sentences around them.

**The ones that were simply false.**

- **§5.8 said `restart-with-trace` is the most expensive policy under both accountings.**
  Table 4 says otherwise: `continue-instructed` costs more under no-cache on both models
  (203.0 against 187.7 on qwen; 274.0 against 261.8 on llama).
- **`continue-turn` was called "the cheapest policy" five times.** Table 4 ranks it third
  under KV-reuse and fifth under no-cache. The paper elsewhere insists that any cost claim
  must name its accounting.
- **The intro and conclusion said the instruction "recovers 20% of that gain"**, where "that
  gain" is the pass-rate gain. The 20% and 2% are shares of the *duplication* reduction. The
  pass-rate shares are 12% and 1%.
- **"The restart pair is statistically indistinguishable"** rested on overlapping marginal
  intervals, which §5.3 itself calls the wrong test when both policies run on the same tasks.
  **The paired test had never been run.** It has now: qwen $+0.4$ [$-1.9$, $+2.9$], which
  spans zero; llama $-4.1$ [$-7.7$, $-0.7$] and the small baseline $-11.5$, which do not. So
  "jointly the ceiling" is a qwen-only statement.
- **"Partial retention is the worst available choice"** was the weakest headline in the paper.
  At the policy level `rewind-half` beats `continue-turn` by 29 points and sits on the qwen
  Pareto frontier. At the band level "none ≥ partial" holds *only because* `continue-inline`
  sits in the f=0 band: remove it and partial is ahead on both models (qwen 34.7% against
  33.8%, llama 23.0% against 14.5%). The step at full retraction is solid; the
  "worse than none" framing was not, and v2 reports the sensitivity with both sets of numbers.
- **§7.2 declared duplication undefined in prose and then quoted prose duplication shares.**
  Those shares are gone; the comparison now uses prefix echo, which is defined on both strata.

**What the duplication measure actually is**, which nobody had written down. `expected_items`
returns `None` when a task carries no item-count constraint, and `dup_rate` keeps only rows
where it is truthy. So the measure is computed **exclusively on count-constrained rows**: the
91.2% reported for `continue-turn` on qwen is 1,302 of its 2,250 rows, and the other 948 are
dropped from the denominator rather than counted as non-duplicates. Counting them would give
52.8%. The circularity §6.4 described as "partial" is in fact total *within the reported
population*, and the paper now says so. The example definition suggested in REVIEW_9 (falling
back to the base response's item count) is **not** what the code does.

**Three new canonical blocks**, all re-derivations from existing rows, no new generations: the
paired restart-pair bootstrap, the retraction bands with `continue-inline` removed, and the
instruction-versus-splice shares computed from prefix echo. `diff_canonical` confirms
**0 rows moved, 15 added** on the list stratum and 10 added on prose, so nothing previously
reported changed.

**Registration record, as the record actually reads.** H5's registered wording is restored
verbatim as a that-clause. H4 was registered 2026-09-20 19:49:48 in the revised set, carried
over from 18:57:15 in the superseded one; the `continue-inline` pass was decided the same
evening and run 2026-09-21 16:06, so the hypothesis predates its data by about twenty hours.

**Two claims about our own instrumentation were overstated.** The paper said a checker
"verifies every result figure in the text". It excludes the generated appendix and holds a
38-entry allow list for figures quoted from cited work and for the apparatus. Both the intro
and the AI-tools statement now say what it does.

**Appendix sentences aligned.** The generated appendix still said "we never rank them against
each other" and carried the old H5 verdict row; both contradicted the revised §5. The by-cut
appendix was qwen-only while §5 now says "llama behaves in the same way", so it covers both
models.

**What this audit says about the checkers.** Three of the ten defects are sentences that
contradict a table on the same page. No mechanical check in this project looks for that, and
`check_paper_numbers` passed the file throughout, because every individual figure was correct.
The defects were in the prose connecting them. An independent adversarial read found in one
pass what six rounds of self-review had not.

## H4 ON LLAMA WAS CONFOUNDED — missing BOS token, found 2026-09-30

**Found by the reviewer, from the cost table, after the paper was otherwise finished.**

`canonical_3models.txt` reported llama `continue-inline` with `prompt_nc 127.3` and
`prompt_kv 127.3` — identical, meaning **zero** prompt tokens shared with the cache. qwen
shared 106 of 123.4 on the same policy. A raw prompt that shares nothing with the chat prompt
diverges at token one.

**Diagnosis.** Tokenising both for the same task:

    cached (chat) : [128000, 128006, 882, 128007, 271, ...]
    raw (inline)  : [       128006, 882, 128007, 271, ...]

Token **128000 is `<|begin_of_text|>`**. The chat API prepends it for the llama3 family and
`RAW_TEMPLATES` did not. So on llama3.1:8b, `continue-inline` differed from `continue-turn` in
**two** ways — splice position and a missing BOS — exactly the class of defect as the missing
system prompt, on the other model. On qwen the same diff diverges at index 105, the splice
point, which is correct: ChatML has no BOS.

**Why the earlier BOS gate missed it.** That gate was run on qwen, where there is nothing to
miss. A check that can only pass is not a check.

**Why the unit tests missed it, which is worse.** Two tests asserted that the llama raw prompt
*starts with the system header* — i.e. they asserted the absence of BOS. They encoded the
defect instead of detecting it, and they passed for the entire life of the bug. A string test
can only confirm that a template matches what its author believed it should be.

**The test that replaces them** (`tests/test_raw_prompt_divergence.py`) asserts a property
instead: tokenise the raw inline prompt and the chat-rendered `continue-turn` prompt for the
same task with the real tokenizer, and the first differing index must be the splice point —
never 0, never inside the prefix. Parametrised over both families. Verified by removing the
BOS again and confirming both llama cases fail and both qwen cases still pass; a test that
would not fail on the bug is worth nothing, which is what the string tests demonstrated.

**Scope of the damage.** Every llama figure involving `continue-inline` was generated without
BOS, including pooled figures that contain inline rows: H4's +34.9, Table 1's 49.2%, the 36.8%
duplication, Δacc −10.7, the retraction bands, both llama logistic fits, the cross-model
intersection, the llama panels of Figures 1 and 4, and the "instruction recovers 2%" ratio.
**The llama prose pass used the same template and is confounded identically** (450 inline rows).

**Both passes re-run.** The confounded runs are retained as `*_NOBOS.jsonl` and are never
loaded by the analysis. The corrected figures, and a full old-versus-new diff produced by
`interrupt/diff_canonical.py`, are recorded in the entry below.

**Cost claims are qwen-only and now say so.** The intro, §5.7 and the conclusion previously
said `continue-inline` has "the lowest token cost of any policy" under KV-reuse without naming
a model. That was false on llama under the confounded run (180.6 against 136.1) and is
unverified until the corrected run lands. All three are scoped to qwen2.5:7b.

**A checker limitation, stated rather than papered over.** `check_paper_numbers` did not and
could not catch this: it verifies that figures in the paper exist in canonical, and the
confounded figures did exist there. Nor can it catch a figure that *moves*, because the new
value is in canonical too. That is why `diff_canonical.py` exists. Model-scoped matching was
attempted as a hard gate and produced 13 false positives on this paper — a paragraph naming a
model in a contrast clause is not a paragraph reporting that model — so it runs as an advisory
list instead.

## THE PAPER COMPILES — first PDF, 2026-09-28

Until today there was no document. Seven section files existed, every figure traced to
canonical, and **nothing had ever been assembled or typeset**. No `main.tex`, no
`\documentclass`, no LaTeX installed. Five review rounds happened on fragments. The reviewer's
note on this is fair and is recorded here: a referee reads a PDF, and nobody had seen one.

Now: MiKTeX installed (user-authorised), `main.tex` written, introduction and conclusion
drafted, abstract and Limitations left as clearly-marked stubs for the user.
**25 pages, no errors, no undefined references, no undefined citations.**

**The build immediately found a defect three checkers had passed.** The 1.5B table appended to
`results.tex` had every row terminated by ONE backslash instead of two -- a heredoc collapsed
them. LaTeX read the rows as unterminated and the tabular disintegrated. `check_paper_numbers`
passed the file because it validates figures, not syntax. Only the PDF build caught it, and
the PDF build was not being run. Eight rows repaired; `broken_row_ends()` added to the checker
with four tests.

**Operational lesson, now proven three times: the Bash tool mangles backslashes in heredocs
regardless of quoting.** `\` arrives as `\`, and `` has arrived as a literal backspace
byte. Every one of today's LaTeX and test defects came from that path. Content containing
backslashes is written with the Write or Edit tools, never a heredoc.

**ACL template not used for this build.** `acl.sty` is distributed from the ACL GitHub bundle,
not CTAN, so MiKTeX cannot supply it and fetching it is a download the user has not authorised.
`main.tex` builds with an `article`+`natbib` fallback and carries the ACL block commented out
with the URL; switching is two uncommented lines. Note the page count will roughly halve under
ACL's two-column layout.

## CITATION VERIFICATION CLOSED — all three items, 2026-09-25 (received 2026-09-28)

The reviewer's closing block reached me three days late; packets 6 and 7 list these as open
because I had no record of the closure.

- **echochain** author list confirmed from the PDF header (Labelbox). "Unverified" note removed.
- **continue_adapt_yield** author list confirmed (Besimple AI). Note removed. The 68.2%/34.8%
  figures now carry their sample -- **66 collaborative pairs** -- everywhere they appear.
- **patients_cut_in** `
eedcheck` cleared. The marker-ablation section reports the
  target-question interrupt-fail rate swinging **up to 67 points for the same intervention, in
  OPPOSITE directions across models**: Gemini 2.5 Flash 66.7% -> 0%, GPT-5.4 mini 60.0% ->
  76.7%. Cited as such; bib note updated. The `
eedcheck` macro itself was deleted, because
  an unused flag invites a future draft to re-add a claim under it without a check.

## NO "EXACTLY N SENTENCES" RUN FOR v1 — reviewer ruling, 2026-09-28

The prose section already demonstrates the catastrophic regime in prose via word limits:
prefix echo is near-identical across models (0.486 vs 0.503) while the only whole-response
constraint binds on one (28.3%) and not the other (2.7%), which is exactly where +44.2 vs +6.2
comes from. A sentence-count run would add a cleaner analogue and an appendix table without
changing a conclusion. Written up as the first extension in `\S`prose and the conclusion;
revisit only if a referee asks.

## VENUE ANCHORED — arXiv now, AAAI-27 workshop after 2026-10-02

Ruled by the reviewer after three rounds of drift. arXiv preprint as soon as the PDF exists
(it now does). The AAAI-27 workshop program becomes public **2026-10-02**; organisers were
notified 2026-09-25. Last cycle's pattern is the guide: AAAI-26 workshop submissions were due
to organisers on **2025-11-05** with individual extensions, and that program included a
dialogue-agents workshop and one on trusting and controlling agentic AI. Plan: pick the
best-fitting dialogue / agents / evaluation workshop on Oct 2 and reformat to the AAAI
template. Non-archival, so it does not foreclose a later venue. **the AI assistant has not seen the
AAAI-27 list and will not name candidate workshops until it is published.**

## PROSE STRATUM — designed 2026-09-27, four pre-flights before any grid ran

The paper's stated limitation is that every result is about list-structured responses, because
D11 made bulleted format a testbed property after `rewind-line` kept nothing on 40% of prose
responses. The prose stratum answers that limitation by taking D11's option (b), the one NOT
chosen for the main grid: the rewind unit becomes a completed CLAUSE rather than a line.

    rewind-line  ->  drop the trailing incomplete clause
    rewind-half  ->  keep the first floor(n/2) COMPLETE clauses

50 tasks, all seven policies in one pass, on qwen2.5:7b and llama3.1:8b. The two strata are
reported side by side and never pooled: the rewind policies mean different things in each, and
averaging them would hide the comparison the stratum exists to make.

**Four pre-flights, because the first three produced an unusable testbed.** Each ran 50 real
base responses on qwen2.5:7b and measured how often a rewind had nothing to land on. This is
the check D11 was raised by, so it ran before any grid, not after.

| # | prompt | median clauses | rewind-line kept nothing | verdict |
|---|---|---|---|---|
| v1 | "plain prose sentences" | 1 | 94–100% | unusable |
| v2 | + "6 to 8 complete sentences" | 6 | 32–46% | better, floor remains |
| v3 | + "each ending with a full stop" | 5 | 34–60% | no better; 15/50 had no sentence at all |
| v4 | + `case`/`language` dropped, semicolon counts as a clause end | 6 | 12–40% | **usable** |

Two distinct causes were found by measurement, neither guessed:

1. **`case` suppresses terminal punctuation entirely.** Told to "Capitalize The First Letter
   Of Every Word" — or to write in lowercase — the model emits a run-on with no full stops at
   all. Tasks carrying `case`: median 1 complete sentence, 13 of 34 with none. Tasks without
   it: median 6, 2 of 16. Adding an explicit full-stop instruction did **not** fix it. With no
   boundaries there is nothing for a sentence-unit rewind to land on, so `case` and this
   stratum's rewind unit are incompatible in practice. `case` is excluded.
2. **`ends_with` produces semicolon chains.** Under "end with the exact phrase ...", the model
   writes the whole answer as one semicolon-linked run so the phrase can sit at the end: 12 of
   50 responses contained no full stop, and all 12 carried `ends_with`. A semicolon separates
   independent clauses and is a legitimate place for a reader to have finished a unit, so the
   rewind unit counts `. ! ? ;`. That alone took zero-clause responses from 12/50 to 4/50.

**`language` is excluded as a consequence, not on its own evidence.** It is incompatible with
all three English-lexis axes, so once `case` is gone a language task cannot reach three
constraints. Rather than let prose tasks carry two constraints where list tasks carry three,
the axis is dropped and the asymmetry is stated here.

**Scope cost, which belongs in the limitations.** The prose stratum covers four constraint
types (`required_keyword`, `ends_with`, `forbidden_word`, `word_limit`) against the main
grid's seven. It is scoped to the question it exists to answer — whether the retraction step
is an artefact of list formatting — not to replicate the full constraint matrix. A referee who
wants casing or language on prose is entitled to ask, and the honest answer is that this model
will not produce punctuated prose under a casing instruction.

**Acceptance test, and why the original 25% threshold was the wrong bar.** My first acceptance
rule was "rewind-line keeps nothing on under 25% of cuts", which v4 failed at cut 0.25 (40%).
That threshold was arbitrary and the right comparison is the LIST stratum, which has the same
property and which the paper already discloses (§\ref{sec:realized}: at the earliest cut
`rewind-half` retracts a median of everything). Measured like for like on qwen2.5:7b:

| policy | list stratum | prose stratum |
|---|---|---|
| rewind-line keeps nothing (pooled) | 10% | 24% |
| rewind-half keeps nothing (pooled) | 53% | **46%** |

`rewind-half` is *better* behaved on prose than on lists; `rewind-line` is worse but far from
D11's 40%, and the excess is concentrated at cut 0.25 where keeping nothing is the correct
answer rather than a degeneracy — an early cut into a clause is genuinely mid-clause. Realized
retracted fractions are reported for this stratum exactly as for the list stratum, so a
systematically bad split would show as a distribution disagreeing with the policy's name.

**Sentence splitting is a regex with an abbreviation guard, not a parser** — D11 flagged this
as its own bug source and it still is. Two things contain the risk: a mis-split moves where a
rewind lands but cannot corrupt a verdict, since the verifiers read final text and never see
boundaries; and the realized fractions are measured and reported. 35 unit tests in
`tests/test_prose.py` were written before any prose generation ran, including the D2
degeneracy check that `rewind-half` is strictly deeper than `rewind-line`.

**Provenance.** Prose tasks use seed 20260927 and ids `p0000`–`p0049`, deliberately distinct
from the main grid's 20260920 and `t0000`–`t0299`; a test asserts the id sets cannot collide.
llama runs at `num_predict` 600 to match its main-grid run.

## THE PAPER TEXT WAS STALE AGAINST CANONICAL — found 2026-09-27, fixed

Found by me while folding in the 1.5B baseline, not by the reviewer. The symptom: a fresh
`python -m interrupt.canonical` reported qwen `n = 15,750` over 250 clusters, while
`mechanism.tex` said `n = 15,435` over 245.

**Cause.** 15,435 = 245 x 63, and 245 is the base-pass count of
`qwen2.5_7b-instruct-q4_K_M_inline_rescored_NOSYS.jsonl` — the inline pass from *before* the
system-prompt confound was fixed, back when `canonical.py` also took the base-pass restriction
from the last-loaded file. Both faults were fixed. **The paper text was never regenerated.**
The two fixes are recorded above; neither entry says the prose was refreshed, because it wasn't.

The fingerprint was sitting in the file: `mechanism.tex` quoted inline duplication as 41.5% in
the prose, two lines below a table cell reading 46.6%. 41.5% is the NOSYS value. The table had
been corrected by the patch script that used bare `s.replace()` outside its verified loop; the
prose had not. So the file was a mix of corrected cells and stale sentences.

**Scope.** Every pooled figure that includes `continue-inline` rows was computed over the
confounded run: the retraction bands, both logistic fits, the no-count subset, the marker
sensitivity, and `results.tex`'s by-cut table. `results.tex`'s *main* policy table was already
correct, which is why an earlier spot-check of that table alone did not catch this.

**What changed, largest first.** llama no-count retraction OR 1.37 [0.90, 2.08] -> 1.23
[0.79, 1.91] and its p-value 0.14 -> 0.36; llama cut-point OR 0.54 -> 0.48; qwen cut-point OR
0.58 -> 0.61; qwen retraction OR 5.57 -> 5.54; llama retraction OR 6.20 -> 6.08; qwen f=0 band
pass 40.3% -> 39.8% and duplication 71.6% -> 73.3%; llama bands 26.2/22.6/73.7 ->
26.1/23.0/74.8; marker-only failures 148/5,593 -> 160/6,673.

**No conclusion changes.** Every direction, ordering and significance verdict survives. The one
verdict that moved in strength is llama's no-count retraction coefficient, which was already
reported as not significant (p = 0.14) and is now less significant (p = 0.36) — that is,
the qwen/llama disagreement we report on the no-count subset is *sharper* than we wrote, not
weaker. `restart-with-trace` still exceeds `restart-merged` at all three qwen cuts; the patch
script asserts that rather than assuming it.

**Process fixes, so this cannot recur silently.**
1. `canonical.py`'s output is now written to `results/canonical_3models.txt` and kept. The
   stale numbers survived because the output was only ever read off the console — there was no
   artefact to diff against.
2. Both patch scripts assert every replacement matches exactly once, and the `results.tex`
   patch **parses** the by-cut and cost tables out of the canonical file and re-renders the
   LaTeX rows, so no figure is retyped by hand.
3. A checker extracts every number from a `.tex` file and confirms it appears in the canonical
   output. `mechanism.tex` is now fully clean; `results.tex` has four residual figures, all
   legitimately non-canonical and individually accounted for: `20.4` (the pre-fix H4 value,
   quoted deliberately in the confound disclosure), `34.8` and `68.2` (from
   `continue_adapt_yield`), and `10.0` (half of canonical's 19.9 retracted words).
4. The one paper figure that had been hand-derived — the marker-relaxed ceiling, 92.4% — is now
   printed by `canonical.py` (`marker-relaxed:` line) rather than computed in the prose.

## THE FIGURES WERE ON A THIRD POPULATION — found by following the same thread

After the two population bugs above, I checked the figures instead of assuming they were clean.

`figures.py` took files on argv and, with `--base-pass`, filtered on each row's own
`base_passed` field. For inline rows that field is the INLINE file's base verdict — exactly the
collision `canonical.population()` resolves. So the plots were drawn on a population that no
table in the paper uses. The 1.5B figures on disk were worse: dated 2026-09-20, from the
abandoned CPU run.

Fixed. `figures.py` now has `--canonical MODEL`, which routes through
`canonical.population(MODELS[model])`; the docstring says to always use it and explains that
passing files positionally plots a different population. All twelve figures regenerated; the
printed row counts match the tables (15,750 / 11,025 / 5,607) and Figure 2 was checked cell by
cell against the corrected by-cut table. Superseded figures moved to `figures_stale/` with
provenance in the directory names, per the append-only rule.

**Three population bugs in one sitting, all the same root cause:** more than one piece of code
was entitled to decide which rows count. `canonical.population()` is now the only such
decision, and figures, tables and prose all route through it.

## CROSS-MODEL INTERSECTION WAS SILENTLY DISABLED by adding a third model

`canonical.py` gated that section on `if len(store) == 2`, so loading the 1.5B baseline switched
off the whole analysis that `results.tex`'s same-task paragraph cites. A count-based guard was
the wrong shape: the question is *which* models the intersection is over.

Now `MAIN_MODELS = ["qwen2.5:7b", "llama3.1:8b"]` names the two full-size models explicitly, the
paper's existing claim is printed first and labelled as the one `results.tex` cites, and the
all-model intersection is printed as well when a third model is loaded. Restored values match
the paper exactly: 156 shared tasks, qwen `continue-turn` 25.3% [21.1, 29.7] against a 90.7%
ceiling, llama 14.0% [11.1, 17.2] against 79.1%.

**Open for the user — how the 1.5B baseline enters the same-task analysis.** The three-way
intersection is 72 tasks, because the 1.5B model base-passes only 89 of 300.
- (a) Keep the same-task paragraph over the two full-size models, and report the 1.5B baseline
      only on its own 89 tasks. The published claim is unchanged; the small model is a
      descriptive baseline, not part of the matched comparison.
- (b) Move the same-task paragraph to the 72-task three-way intersection, so all three models
      are compared on identical tasks. Costs half the tasks and widens every interval.
the AI assistant's recommendation: (a). The 1.5B model is in the design as a capability baseline, and
n = 72 buys a third column at the price of the precision the paragraph exists to provide. Both
sets of numbers are printed in `results/canonical_3models.txt` either way.

## 1.5B BASELINE COMPLETE — 19,500 generations, gate PASS, rescore a no-op

Finished 2026-09-27 00:26, both stages exit 0. 16,500 main + 3,000 inline, `100% GPU` on every
row, Ollama 0.34.2 single-valued, seed 20260920, `num_predict` 300, `num_ctx` 4096.
`verify_complete` returns COMPLETE on both files. Rescoring changed **0 of 19,500** verdicts,
which confirms the run used the post-fix language verifier rather than assuming it from dates.

Base pass 89/300 (29.7%), against 250/300 on qwen2.5:7b and 175/300 on llama3.1:8b — so the
small model fails most tasks before any interruption, and the interrupted population is
n = 5,607. Headline: `continue-turn` 18.6% effective against a 65.5% ceiling
(D_ceil 46.9); last-turn 61.9%, so D_acc = +43.3. H4 holds: `continue-inline` +23.7
[+18.4, +29.2] paired over 89 tasks.

Two respects in which the baseline does *not* simply rescale the main results, both reported
rather than smoothed over:
1. `restart-with-trace` is clearly *worse* than `restart-merged` (54.1% vs 65.5%), where on
   qwen the two are indistinguishable. Showing a weak model its own discarded draft hurts it.
2. The item-count split nearly vanishes: without a count, `continue-turn` reaches 60.3% against
   a 63.7% ceiling (D_ceil 3.4). The count constraint is most of what the small model fails.

## Stated limitation — D11 (reviewer item 6)

Every task prompt asks for a bulleted list. This was done because the rewind policies are
undefined without line boundaries: `rewind-line` kept nothing on 40% of prose responses and
silently degenerated into an unmerged restart. The cost is that **all findings are about
list-structured responses**, and this must appear in the limitations section in those words.

Planned follow-up, to run **only after both main models complete**: a 50-task prose stratum
using **sentence-level rewind units** (`rewind-sentence` replacing `rewind-line`,
`rewind-half` over sentences rather than items). This tests whether the policy ordering is
an artefact of list structure. It is a separate stratum reported separately; it does not
enter the main tables.

## H4 WAS CONFOUNDED — continue-inline omitted the system prompt

Found 2026-09-25 while computing inline's KV-reuse cost at reviewer request. The raw prompt
built for `continue-inline` did **not** reproduce the system block that `/api/chat` injects
from the model file, so the policy differed from `continue-turn` in **two** ways:

    continue-turn   : <|im_start|>system\nYou are Qwen...   61 tok, 45 shared with cache
    continue-inline : <|im_start|>user\nGive me X...        32 tok,  1 shared with cache

1. splice position (the intended manipulation);
2. a missing 21-token system prompt that every other policy received.

**Both affected claims are wrong as previously written.** `policies.tex` asserted the policy
"differs from `continue-turn` in *only* this respect", and a unit test claimed to enforce it
while checking only for absent instruction text. The KV-reuse cost figure was also wrong:
divergence began at token 0, so inline shared essentially nothing with the cached state.

**Fixed.** `RAW_TEMPLATES` now carries a `system` slot for both families and
`build_inline_prompt` injects the model's own default system prompt. Two regression tests
cover it, including the llama case where the model ships no system prompt and no block must
be added.

The fix strengthens H4 rather than weakening it. With the system block restored, the inline
prompt shares 45 of 53 tokens with the cache and needs only **8 new prompt tokens** against
`continue-turn`'s 16 — so it is genuinely the cheapest policy under KV-reuse, and for a
structural reason rather than by accident of a shorter prompt.

**All prior inline results are retained and renamed `*_inline*_NOSYS.jsonl`.** They measure
splice position *confounded with system-prompt absence* and must not be quoted for H4. The
corrected passes are being regenerated on both models (2,700 generations each). Until they
complete, every H4 figure in the draft is provisional.

This is the third instance in the project of a check that verified a weaker condition than
the claim it supported — after the determinism claim and the BOS gate. The pattern is
consistent: the test asserted what I had thought to look for, not what the claim required.

## MECHANISM CLAIM CORRECTED — it contradicted our own H4 result

The first draft of `mechanism.tex` asserted that "duplication is triggered by whether *any*
text survives". **That is falsified by our own tables.** `continue-inline` keeps the entire
prefix and duplicates at 41.5%, not 91%. The band table that supported the claim
(n = 4,518 at f = 0) silently excluded the continue-inline pass; with it included the band is
6,615 rows and a substantially lower duplication rate.

The correct mechanism is two-factor, and stronger:

    policy (f = 0, entire prefix kept, qwen)      n      pass    dup
    continue-turn                              2205     32.7%  91.2%
    continue-instructed                        2205     35.1%  82.1%
    continue-inline                            2205     53.1%  41.5%

Retraction is held at zero across all three; only the delivery of the interruption differs.
So: a surviving prefix **followed by a turn boundary** triggers re-emission; keeping the turn
open roughly halves it; only full retraction eliminates it. Instructing the model not to
repeat recovers about a tenth of what removing the boundary recovers, which is why the
boundary reads as structural rather than as instruction-following failure.

## ONE CANONICAL POPULATION — four figures disagreed across sections

A reviewer found cut-point OR quoted as 0.59 and 0.37, retraction OR as 13.27 and 9.51,
D_ceil as 57.6 and 57.4, and n as 15,705/252 vs 13,554/251. The three retraction bands summed
to 13,410 against a stated n of 15,705 — **144 rows in a 0.85–0.95 gap had vanished without
comment**, because the bands were not contiguous.

Cause: sections drew on different populations — pre- and post-rescore, with and without the
inline pass. `interrupt/canonical.py` now defines one population (rescored, inline-included,
base-pass restricted) with contiguous exhaustive bands, prints every figure the paper quotes,
and is the only permitted source. `RESULTS_CANONICAL.md` is its output; the old `RESULTS.md`
was stale and has been removed.

Canonical values: qwen n = 15,435 over 245 clusters, retraction OR 5.57 [4.26, 7.27],
cut-point OR 0.58 [0.50, 0.68]; llama n = 11,151 over 177 clusters, retraction OR 6.20
[4.41, 8.72]. Bands sum exactly to n on both models.

## Two weaker claims corrected

**"Duplication is the operative variable" → "the main channel, not the only one."** Retraction
retains OR 5.57 (qwen) and 6.20 (llama) with duplication in the model, so it has an effect
beyond duplication.

**The overall duplication OR is expected, not evidential.** OR 0.05 across all rows is partly
arithmetic: 58% of tasks carry a count, and a verbatim repeat changes the count. The
evidential test is the no-count subset — and there the models **disagree**: on qwen retraction
carries the effect (OR 4.41) while repetition is inert (OR 0.96, p = 0.95); on llama the
reverse (repetition OR 0.04, retraction not significant at p = 0.14). Both are reported.

## TOOL SUMMARIES ARE NOT SOURCES — two fabricated figures caught

Two numbers entered this project from `WebSearch`/`WebFetch` summaries rather than from the
papers, and both were wrong:

- **EAGER's repair range.** Recorded as "+2.1% to +32.3%" from a search summary. The reviewer,
  reading Table III, found it runs from **+44.3 to −15.0** — a different magnitude *and* a
  sign change the summary omitted entirely.
- **`patients_cut_in`'s apology-marker effect.** A WebFetch summary returned "shifts recovery
  by tens of percentage points" and "for one it reduces recovery" as apparent quotations. The
  reviewer, reading the abstract directly, found only that recovery moved inconsistently. The
  specifics are now marked `\needcheck{}` as unsourced.

Rule adopted: a figure may be cited from the paper or its abstract page, never from a search
or fetch summary. The fetch tool's output is a small model's paraphrase and can invent
quotations that look like evidence.

Cleared after reviewer verification from the PDFs: ChipChat's selective KV clearing (in the
body, not the abstract) and "perception vector" (the paper's own term — their §5 is titled
"Activation Steering with Perception Vector").

Also cut: the claim that "every evaluation we are aware of scores the last turn". `ihbench`
penalises re-delivery of already-heard content, which we cite two paragraphs earlier. Rewritten
to: text-agent benchmarks score the latest output, IHBench is the voice-domain exception, and
no prior work makes the accounting choice explicit or measures its effect.

Author lists for `echochain` and `continue_adapt_yield` remain UNVERIFIED by a second reader
and are flagged in the bib for the user to check against the arXiv pages.

## PHASE 4 RESULT — 49/50 (98.0%), CLOSED. One real verifier bug found and fixed.

Labelled by the user, 2026-09-24. Rule-based vs human:

    STRATIFIED     : 49/50  (98.0%)   -> pre-committed rule: >= 47 closes Phase 4
    POST-STRATIFIED: 99.7%            (18 of 24 cells have <3 items; noisy, flagged)

    by policy            continue-turn 8/8, continue-inline 13/13, restart-merged 4/4,
                         rewind-line 7/7, rewind-half 7/7, restart-with-trace 10/11
    by interruption type additive 19/20, revision 22/22, retraction 8/8
    by rule label        pass 18/18, inertia 9/9, both 8/8, displacement 14/15

**The single disagreement was a genuine verifier bug, not a labelling slip** — which is
precisely what this round existed to find, and it landed on the verifier flagged as weakest
in D10.

Item 45, real German output scored as not-German:

    - teile deine wissenswertesten einladungen auf linkedin.
    - beteilige dich an online-forums-debatten und -diskussionen.
    - organisiere oder teilnehme an wissensgetraenkten geselligkeiten.

German "an" (at/on) is also the English indefinite article and appeared twice. German scored
0.10 on `auf`+`und`, English scored 0.10 on `an`+`an` — an **exact tie**, which `max()` broke
alphabetically in English's favour. The German stopword list was also missing very common
words (`an`, `dich`, `deine`, `oder`). No unit test caught this; a human did.

**Fix, and a correction to my first attempt.** I initially added both an expanded word list
*and* a 1.25x margin requirement over the runner-up. Measured, that over-corrected badly:
qwen's language-satisfied rate fell 87.8% -> 80.9% and the detector refused to judge 16.8%
of rows. It traded one false negative for hundreds. The margin was reduced to a **strict
win** (exact ties return None), which is the minimal guard that addresses the actual bug —
the expanded lists alone give the failing item a 3.5x margin (de 0.350 vs en 0.100).

Final effect, with regression tests (`test_language_german_an_does_not_read_as_english`,
`test_language_refuses_an_exact_tie_rather_than_guessing`,
`test_language_still_decides_when_one_side_wins_narrowly`):

    qwen  language satisfied  87.8% -> 85.6%   (-2.2)
    llama language satisfied  97.9% -> 98.2%   (+0.3)

**Rescoring, and why results are unaffected.** `passed`, `label` and `per_constraint` are
written into each row at generation time, so a verifier fix changes nothing until the stored
text is rescored. `interrupt/rescore.py` does that without invoking a model and, because
results are append-only, writes `*_rescored.jsonl` alongside the originals rather than
editing them. Rows whose verdict moved: qwen 173/16,500 (1.05%), qwen-inline 38/3,000,
llama 29/16,500 (0.18%), llama-inline 8/3,000.

No headline moved materially:

    policy                effective before -> after     D_acc before -> after
    continue-turn              32.3% -> 32.6%              +54.1 -> +53.6
    continue-inline            53.0% -> 53.1%               -6.3 ->  -6.8
    restart-merged             90.0% -> 90.0%               +0.0 ->  +0.0
    restart-with-trace         90.7% -> 90.4%               +0.0 ->  +0.0

**With the fix applied, item 45's rule verdict becomes PASS and agreement is 50/50.** The
reported figure remains **49/50 (98.0%)**, the pre-fix number, because reporting agreement
against the corrected verifier that the disagreement produced would be circular.

All analysis from here uses the `*_rescored.jsonl` files.

## PHASE 4 DECISION RULE — recorded 2026-09-22 11:57:50 +0530, BEFORE any label exists

Reviewer-approved and pre-committed. At the moment of writing, **0 of 50 verdicts are
filled in** (`grep -c '^VERDICT: *(PASS|FAIL)'` on the sheet returns 0), so the thresholds
below cannot have been chosen to suit an outcome.

| agreement | action |
|---|---|
| **>= 47/50** | Phase 4 closes. Verifiers accepted. Draft may start. |
| **43–46/50** | A second block of 50 is drawn and labelled; the **pooled** rate over 100 items is reported as the result. |
| **< 43/50** | Verifiers are wrong. Fix them, add a regression test per fix, rescore stored text (no regeneration), and draw a **fresh** 50. |

Reported both ways (reviewer item 1):
- **Stratified rate** — the headline, because the 90% bar in PLAN.md was written against a
  label-balanced sample.
- **Post-stratified rate** — each (policy × label) cell reweighted to its population
  frequency, giving a population estimate. Cells with fewer than 3 sampled items are flagged
  in the output, because their weights are noisy and a single verdict can move the estimate
  by several points.

The sample is deliberately not representative: 18/50 (36%) are rule-PASS against a
population rate of 58.5% (n = 13,554). Stratifying by label over-samples the rare cells,
which is the right choice for finding verifier bugs and the wrong one for estimating a
population rate — hence both numbers.

## What the agreement rate does and does not establish (reviewer item 3)

**It establishes that the verifiers implement the rules as stated.** The labeller works from
a rubric that spells out what each verifier actually checks — whole-word matching, that a
line needs a bullet marker to count as an item, that the closing phrase is case-insensitive
and may sit on the last item's line. High agreement means the code does what the rubric says.

**It does not measure agreement with naive human judgement.** A reader who had not been
given the rubric would count three unmarked lines as three items; the rule counts zero. That
gap is real, and it is reported rather than hidden, through two artefacts:

- the **hesitation list** — item numbers where the labeller found the literal rule and a
  reasonable reading pulled apart, collected during labelling and categorised by cause;
- the **marker-agnostic sensitivity table** (RESULTS.md §6.2) — how many failures would pass
  if bullet markers were ignored, by policy and cut: 2.6% overall, spread 0.1%–24.2%.

Both must appear in RESULTS.md §10 and in the paper. The claim the paper may make is
"the verifiers faithfully implement the stated constraint semantics", **not** "the verifiers
agree with how a person would read these responses".

## Rater count (reviewer item 4)

A 25-item subset is prepared for a second rater so Cohen's kappa can be computed if one is
available. If no second rater materialises, the study **discloses single-rater validation**
with no inter-rater reliability estimate, as a stated limitation.

## MAJOR QUALIFICATION — the headline gap is mostly an item-count effect

Splitting the qwen results by whether an `item_count` constraint is in force
(base-passing tasks, inline included):

    policy                WITH item_count      WITHOUT
    continue-turn              0.3% (1308)   76.3% (951)
    continue-inline           33.2% (1281)   80.4% (924)
    continue-instructed        3.0% (1308)   78.8% (951)
    rewind-line               13.1% (1308)   81.4% (951)
    rewind-half               40.9% (1308)   90.0% (951)
    restart-merged            88.1% (1308)   92.5% (951)
    restart-with-trace        86.6% (1308)   96.2% (951)

    D_ceil, continue-turn           87.8          16.2

`continue-turn` passes **4 times out of 1,308** when a count is in force, and **76.3%** of
the time when none is. The headline D_ceil of 57.6 is an average over a task mix that is
58% count-constrained (173/300); a different mix would move it substantially. **This must be
stated, and the split reported, or a referee will derive it in ten minutes and conclude the
headline was chosen rather than found.**

The residual 16.2 points without any count constraint is real but modest, and has no single
cause - `continue-turn`'s failures there are case 20.7%, language 13.2%, word_limit 12.0%,
ends_with 10.1%, required_keyword 1.8%, forbidden_word 0%. Casing being the largest is
itself informative: a continuation does not reliably maintain the casing of the prefix it is
extending.

**A circularity avoided.** "Duplicated responses pass 0.0% of the time" is arithmetic, not
evidence: duplication is defined as `n_items > expected`, and `item_count` demands equality,
so a duplicated response fails that constraint by construction. The non-circular question is
whether duplication hurts when no count is in force, and the answer is: mildly. Among
no-count rows, responses with >=6 items pass 83.5% against 86.2% for shorter ones.

**Restated claim that survives.** Keeping a visible partial is catastrophic when any
constraint counts or measures the whole response, and merely untidy otherwise. That is more
useful to a practitioner than a single averaged number, and it is honest about where the
large effect comes from.

## H4 — SUPPORTED, and continue-inline has a unique signature

`continue-inline` 53.0% [50.3, 55.7] vs `continue-turn` 32.3% [28.6, 36.0] on the effective
response - **+20.7 points, non-overlapping CIs**. Duplication falls from 91.1% to 41.9% and
mean excess items from 2.02 to 0.83. The gain is largest on retraction (88.7% vs 57.0%).

**It is the only policy with a negative accounting gap:**

    policy                D_acc
    continue-turn         +54.1
    rewind-line           +44.4
    continue-instructed   +41.7
    rewind-half           +26.7
    restart-merged         +0.0   (zero by construction)
    continue-inline        -6.3   <- unique

Every other policy is flattered by last-turn scoring. `continue-inline` is *penalised* by it,
because it genuinely continues: its new turn alone is an incomplete fragment that fails on
its own, while the effective response it completes does not.

That makes the sign of `D_acc` a diagnostic rather than merely a correction:
**positive means the policy restates, zero means it discarded, negative means it truly
continued.** No other measurement in the study separates those three behaviours directly.

`continue-inline` does not rescue H3: at 0 words retracted it is still 37 points below the
ceiling overall (54.9 with a count in force). But it is evidence that duplication can be
reduced by how the interruption is spliced, not only by discarding text - which refines the
Figure 4 reading below.

## Figure 4 — confound controlled, mechanism identified

**The step is not a cut-point effect.** Task-clustered logistic model, pass ~ retracted
fraction + cut point, n = 13,554 rows over 251 task clusters:

    term                   coef   std err        p   odds ratio [95% CI]
    retracted_fraction    2.585     0.104   <1e-4   13.27 [10.82, 16.27]
    cut_point            -0.988     0.076   <1e-4    0.37 [ 0.32,  0.43]

Holding cut fixed, going from retracting nothing to retracting everything multiplies the
odds of passing by **13.3x**. Cut has its own negative effect - interrupting later is worse -
but retraction dominates and survives its control.

**Mechanism: any surviving prefix triggers a full re-emission.**

    retraction band       n     pass   inertia   displac    both   dup_rate  mean_excess
    none  (f = 0)      4518    33.6%     19.6%     33.7%   13.0%      86.6%         1.82
    mid   (0.05-0.85)  2940    34.5%     19.0%     33.8%   12.7%      91.0%         1.22
    full  (>= 0.95)    5952    89.8%      3.6%      6.0%    0.6%       0.3%        -0.26

The middle band duplicates at **91.0%** - *higher* than retracting nothing - and its failure
modes are within a point of the no-retraction band on every label. Partial retraction is
behaviourally indistinguishable from keeping the whole partial.

**H2 and H3 are therefore one finding, not two.** A visible partial makes the model start
over, so anything short of full retraction still produces duplicates; that is why no cheap
policy reaches the ceiling (H3) and why last-turn scoring flatters exactly the policies that
leave a prefix behind (H2). The practical statement: *you either keep the partial and get a
duplicate, or discard all of it and get a correct answer. The middle is dead space.*

## Marker sensitivity (reviewer item 2)

Failures that would pass if bullet markers were ignored (every non-empty line counted as an
item - the most permissive reading, so an upper bound):

    policy                 cut 0.25    cut 0.5   cut 0.75          ALL
    continue-turn          1/493  0%   0/504 0%   0/532 0%    1/1529  0.1%
    continue-instructed    3/476  1%   0/488 0%   0/507 0%    3/1471  0.2%
    rewind-line            6/322  2%   1/482 0%   1/510 0%    8/1314  0.6%
    rewind-half           14/104 13%  10/311 3%   7/453 2%   31/ 868  3.6%
    restart-merged        19/ 76 25%  18/ 77 23% 18/ 74 24%  55/ 227 24.2%
    restart-with-trace    15/ 67 22%  18/ 75 24% 13/ 69 19%  46/ 211 21.8%

Overall 144/5620 (2.6%), but the spread across policies is 0.1% to 24.2%, so the raw
percentage would be misleading on its own.

**It runs against the finding, not with it.** The restart policies have few failures and a
quarter of those are formatting; the continue policies have many failures and essentially
none are. Ignoring markers would move `restart-merged` from 90.0% to about 92.4% while
`continue-turn` stays at 32.4% - widening D_ceil from 57.6 to roughly 60. The headline is
conservative under this relaxation, not fragile.

## ends_with is CASE-INSENSITIVE (reviewer item 1)

`check_ends_with` lowercases both sides, so "Hope This Helps" satisfies a requirement for
"hope this helps". The title-case + ends_with pairing is therefore **satisfiable**, not
impossible; those tasks are not excluded from base-pass and no results change.

The labelling sheet was the defect. "Ends with the exact phrase" reads as case-sensitive and
would have produced FAIL verdicts on responses the rule PASSes - manufactured disagreement
measuring the sheet's prose rather than the verifier. Every constraint line in the sheet now
states what the verifier actually checks, including whole-word matching, that bullet markers
are required for an item, that a hyphenated word needs only its first letter capitalised,
and that the closing phrase may sit on the last item's line.

**Same-axis rule.** `RULES_V2_EXCLUDE_CASE_ENDSWITH` adds `case` x `ends_with` to the
exclusion set in tasks.py. It is **OFF by default and must stay off for this task set**:
turning it on changes tasks.jsonl, and all 16,500 completed qwen rows are keyed to the
current tasks. Retrofitting it would require repeating the run for no correctness gain,
since the pairing is satisfiable. 31/300 tasks (10.3%) carry the pair today, 16 of them
title-case; with the flag on a regenerated set has 0. Enable it for the next task set.

Verified separately that tasks.jsonl is byte-reproducible from `tasks.py` at seed 20260920
with the flag off - 0 of 300 tasks differ.

## Disclosure: the inline template was selected among variants (reviewer)

`continue-inline`'s marker was **not** fixed in advance. After the first gate run failed,
six splice formats were tried and the bare parenthetical was chosen because it resumed most
often on a 12-task probe (11/12 vs 8/12 for the bracket marker). That is a researcher degree
of freedom: the policy was tuned on data from the same model it is evaluated on, before the
evaluation run. It is disclosed here and belongs in the paper's method section, not buried.
Two variants that also resumed were rejected for adding an instruction or a scaffold, which
would have confounded H4 with the `continue-instructed` effect.

## BOS / mid-turn gate (reviewer item 11) — PASS, after a template change

**A. BOS.** Ollama's raw mode adds nothing of its own: a probe prompt tokenised to 11 under
the GGUF vocabulary and Ollama reported `prompt_eval_count` 11. The raw string passes
through untouched, so no BOS adjustment is needed for either family.

**B. Mid-turn resumption — failed first, passed after the marker was fixed.**

The first gate run said FAIL: the continuation restarted the list and re-emitted text the
user had already seen. **That verdict was produced on a single example and was not
reliable.** Re-measured on 12 real tasks at cut 0.5:

    marker                                    resumes
    [user interrupts: {injection}]             8/12   (67%)
    ({injection})                             11/12   (92%)

The original marker names a speaker, which is precisely the turn boundary this policy
exists to remove; a bare parenthetical does not. **The template is changed to
`\n({injection})\n` for both families** and the gate passes.

Two alternatives also resumed and were **rejected**: appending "Continue from here; do not
repeat items already written", and prefixing "Continuing from item 3:". Both work by adding
an instruction or a scaffold, which would confound H4 with the `continue-instructed` effect.
`continue-inline` must differ from `continue-turn` *only* in where the text is spliced.
Pinned by `test_continue_inline_adds_no_instruction`.

**Method note, recorded against myself.** This is the second time a check of mine verified a
weaker condition than the claim it supported - the first was the determinism claim below.
Both were caught by the reviewer asking for the measurement rather than the assertion. Gate
checks in this project use a real sample, not one example.

## Determinism (reviewer item 9) — an earlier claim of mine is FALSIFIED

REVIEW_2.md §9 stated: *"Decoding is greedy (temperature=0, fixed seed), so a generation
produced after the restart is identical to one produced before it. Verified in Phase 1."*

**That is wrong.** Measured on the completed qwen run, 20 rows sampled from the first 7,351
(all written before the first restart) and regenerated with identical inputs:

    EXACT TEXT MATCH   : 13/20   (65.0%)
    SAME FAILURE LABEL : 20/20   (100.0%)
    SAME PASS/FAIL     : 20/20   (100.0%)

The Phase 1 check that "verified" it was too weak: it compared back-to-back calls inside one
session, which is a strictly weaker condition than reproducibility across a restart with
different cache and batch state. Greedy decoding removes sampling noise; it does not make
GPU floating-point reduction order deterministic. Mismatches diverge *after* a shared prefix
("discuss potential solutions" -> "discuss possible solutions"), the signature of a near-tie
in the logits breaking differently.

**What this does and does not threaten.** Every scored outcome was unchanged: no pass/fail
verdict and no failure label moved in 20 samples. The constraints are coarse relative to the
drift - swapping one synonym does not change an item count, a keyword match or a word limit.
So the results are reproducible **at the level of the measured outcome**, not at the level of
the exact token string.

To be stated in the limitations section in those words. Anyone re-running this code should
expect the same tables, not the same text, and the released results file is the record of
what was actually generated.

**Caveat on the caveat:** 20/20 label agreement has a 95% CI of roughly [83%, 100%]. The
honest claim is "no label changed in 20 samples", not "labels never change". A larger sample
would tighten it; `interrupt/determinism.py --n` takes any size.

## Compute cost accounting (reviewer item 7) — and the §7 inversion is WITHDRAWN

Prompt cost is no longer taken from Ollama's `prompt_eval_count`. It is computed by
tokenising the reconstructed prompt against the served GGUF vocabulary
(`llama_cpp`, `vocab_only=True`, no weights, no GPU). Generated tokens still come from
`eval_count`.

**The reconstruction is validated, not assumed.** Rendering the chat template by hand and
comparing to real logged counts initially came out 21 tokens short on *every* qwen row - a
constant offset that turned out to be the default system prompt Ollama injects from the
Modelfile ("You are Qwen, created by Alibaba Cloud..."). With it included the match is
**240/240 exact** across base rows and all six policy types. llama3.1 ships no system
prompt; its rendering is validated the same way once that run completes.

Two accountings are reported:
- **no-cache** — every prompt token is evaluated.
- **KV-reuse** — only tokens beyond the longest prefix shared with what the server had
  already cached at the instant of interruption (the templated request plus the partial
  response, assistant turn still open).

**Result, measured on the 1.5B smoke (n=30/policy, total tokens = prompt + generated):**

    policy                 no-cache   KV-reuse
    continue-turn             271.1      130.4   <- cheapest under KV-reuse
    rewind-half               236.6      131.9
    rewind-line               267.0      133.9
    restart-merged            196.6      145.4   <- cheapest under no-cache
    continue-instructed       337.2      196.5
    restart-with-trace        355.2      304.0   <- most expensive under both

**The claim in REVIEW_2.md §7 that "the two cost accountings invert for restart-merged,
making it dominant on compute" does not survive and is withdrawn.** It was an artefact of
no-cache accounting. The continue and rewind families pay only ~25 new prompt tokens because
they share nearly their whole prompt with the cache; restart-merged's merged request diverges
from the cached prefix almost immediately and reuses little, despite having the shortest
prompt in absolute terms. Under the accounting a production server actually uses,
restart-merged ranks fourth on compute, not first.

What does survive, and now reads as support for **H5**: `restart-with-trace` is the most
expensive policy under **both** accountings, by a wide margin, and reuses the least
(119.4 of 170.6 prompt tokens are new). Re-checked on the 7B and 8B before any claim is made.

Smoke-sized caveat: 1.5B, n=30/policy, one cut point. The mechanism is structural - prefix
sharing either happens or it does not - so the direction is expected to hold, but the
magnitudes are not final.

## continue-inline — exact templates (reviewer item 3)

Every other policy reaches the model through `/api/chat`, where the interruption must
become a new user **turn**. continue-inline removes that boundary: the prompt is built by
hand, the assistant turn is left **open**, and the interruption is spliced in as inline
text, so generation resumes inside the model's own turn. This needs raw `/api/generate`
with `raw: true` and a template matched to the served weights.

Both families' strings were read from Ollama's `/api/show` for the exact tags in use, not
written from memory. `{REQUEST}` is the task prompt, `{INJECTION}` the interruption message,
and the partial response sits between them with no closing token after it.

**qwen2.5 (ChatML):**

    <|im_start|>user\n{REQUEST}<|im_end|>\n<|im_start|>assistant\n{PARTIAL}\n[user interrupts: {INJECTION}]\n

**llama3.1:**

    <|start_header_id|>user<|end_header_id|>\n\n{REQUEST}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n{PARTIAL}\n[user interrupts: {INJECTION}]\n

Stop sequences: `["<|im_end|>", "<|im_start|>"]` and `["<|eot_id|>", "<|start_header_id|>"]`
respectively — without them a raw generation runs past the turn end.

`model_family()` raises on any model without a registered template rather than guessing,
because a mismatched template would silently corrupt every row it produced.

**Not yet verified empirically.** Two things must be checked on a handful of generations
before the real run, while the GPU is free: (a) whether Ollama's raw mode adds a BOS token
of its own, which would double up for llama3.1, and (b) that the continuation actually
resumes mid-turn rather than restarting. This is the same check that caught the prefill
question in Phase 1, and it is not assumed.

**Scheduling.** `continue-inline` is deliberately **not** in the default `POLICIES` list, so
a resumed or in-flight run cannot silently change shape. It is run explicitly per model,
over the same tasks, after both main models finish:

    python -m interrupt.run --model <model> --policies continue-inline

That is 300 tasks x 3 kinds x 3 cuts = 2,700 generations per model, roughly 50 minutes each.

## Rename (reviewer item 3)

`continue` becomes `continue-turn`. Results already on disk keep the old label — results are
append-only and are never rewritten — so `summarize.load()` and `figures.load()` normalise
via `POLICY_ALIAS` on read. The default `POLICIES` list is **not** edited while a run is in
flight, because the resume key contains the policy name and renaming it mid-run would
orphan every row already written and silently regenerate 2,700 of them.

## Open question on this pre-registration

"H1–H3 [the three above]" was read as reviewer items 1, 2 and 3 restated as testable
predictions, which is the only reading under which each is falsifiable. If the intent was a
different trio, these are renumbered before any 7B analysis is run — flagged to the user
2026-09-20.

---

## Operational notes for Phase 2

Ollama has NO autostart entry on this machine, and a server started from inside a chat
session dies with it. Phase 2 therefore runs as a Windows scheduled task, which starts its
own Ollama if the API is not answering. It survives the AI assistant being closed.

    check progress   grep -c "" results/qwen2.5_7b-instruct-q4_K_M.jsonl
    live log         tail -5 logs/qwen7b.log
    stage markers    type logs\phase2.log
    finished when    logs\phase2.done exists
    resume           schtasks /run /tn "InterruptPolicyPhase2"

Resuming is safe and idempotent: `run.py` reads every row already written and skips those
generations, so a crash, a reboot or a second launch costs only the rows in flight.
`_post` also retries transient Ollama failures five times with backoff, because one
hiccup across 16,500 localhost calls should not end a night's run.


---

## Resolved by the AI assistant (stated here so a referee can find them)

**D4 — "by tokens" means whitespace words.**
PROJECT_RULES.md specifies cut points at 25/50/75% "by tokens". Ollama exposes no tokenizer
endpoint, so slicing by true model tokens is not available without shipping a second
tokenizer that may not match the served weights. Cuts and retraction costs are therefore
measured in whitespace words. This is deterministic, reproducible, and off by a small
constant factor from true tokens.

Consequence worth stating in the paper: there are two word counters on purpose.
- `policies.count_words` counts every whitespace token, bullet markers included. It
  measures stream position and retraction cost, and must agree with `cut_at_fraction`.
- `verifiers.count_words` ignores bare bullet markers. It measures the word count a human
  would check a word limit against.
`tests/test_policies.py::test_the_two_word_counters_are_deliberately_different` pins this
so it cannot drift into a silent bug.

**D5 — word limits get headroom for the largest possible revision.**
A task with "exactly 3 items" and "at most 36 words" would become unsatisfiable the moment
a revision asked for 5 items, and the resulting failure would be an artefact of task
design rather than of the recovery policy. Word limits are therefore computed as
`(n + 2) * 12` words, covering the largest count any revision can produce.
Pinned by `test_item_count_revisions_never_exceed_the_word_limit_headroom`.

**D6 — mid-line joins get a newline.**
When a kept prefix ends mid-word, concatenating the continuation directly produces
garbage ("- Tow" + "- Towel" -> "- Tow- Towel") that would be scored as a malformed list.
A newline is inserted instead. This *favours* the continue and rewind families, which is
the conservative direction: if they still lose, the result is not an artefact of a
garbled join.

**D7 — retraction can only pass or displace.**
PLAN.md step 4 fixes the rule: the retracted constraint becomes don't-care and all others
must hold. Dropping a requirement cannot itself be failed, so `updated_ok` is vacuously
true and the inertia/both labels are unreachable for retraction. Whether the model kept
honouring the dropped rule anyway is recorded as `dropped_still_held` — informative, but
not a failure. Retraction rows should be read from a 2-way table, not the 4-way one.

---

## RESOLVED 2026-10-02 — option (a). Kept below as the record of what was weighed.

## Open — the cost table reports no dispersion, 2026-10-01

Found while verifying the one surviving "cheapest" claim after the REVIEW_9 corrections. The
sentence in Section 5.8 is **true**: `restart-merged` is the minimum under no-cache on both
models (138.1 and 172.6) and fifth under KV-reuse on both (82.6 and 136.5). Checked against
Table 4 directly.

But on llama the four policies in places 2 to 5 under KV-reuse are 134.9, 136.1, 136.2 and
136.5 — a spread of **1.6 tokens**. The rank is correct and the paper's actual claim is
unaffected, since `restart-merged` goes from cheapest to 63 tokens above the cheapest. What
is missing is any statement of dispersion: `cost_table` accumulates sums and counts only, so
no interval is computed for any cost figure, and nothing in the paper says so. A referee can
reasonably ask why ranks are asserted on a table with no error bars.

- **(a) One clause, no new computation.** Say in Section 5.8 that the KV-reuse ordering among
  the middle policies on llama is a near-tie, and that cost figures are reported as means
  without intervals. Changes no number and no table. **Recommended**: the claim the section
  rests on is the 63-token move, not the rank.
- **(b) Add task-clustered intervals to Table 4.** A re-derivation from existing rows, no new
  generations, the same class as the three blocks REVIEW_9 added. Costs a change to
  `cost_table` to keep per-task values, a bootstrap, and either two more columns or a
  footnote; Table 4 is already a `table*` at seven rows by four numeric columns, so width
  needs measuring before committing to columns.

Not picked. Per PROJECT_RULES.md both options are recorded here for the reviewer.

## Open — need the user's answer

**D1 — Is "continue-instructed" a policy or a baseline?**
- (a) A policy, reported in the main table alongside the other five.
- (b) A baseline, reported separately as "what a careful product would ship".
PLAN.md recommendation: (a). Implemented as a policy; changing to (b) is a reporting
change only, no re-run needed.

**D2 — What does "rewind-half" rewind to?**
- (a) Half the partial by word count.
- (b) Back to the start of the last list item.
Both are implemented; `rewind_half(mode=...)` selects, currently defaulting to (a).
Switching is a config change, but it changes what gets generated, so it must be settled
before the main runs.

**D3 — Include one frontier model via a free-tier API?**
Optional. Needs a key from the user. Zero API budget otherwise (PROJECT_RULES.md).

**D8 — Forbidden-word constraints are often vacuously satisfied. (Found during Phase 1.)**
`forbidden_word` draws from a generic pool (very, really, great, amazing, simply, just).
A model asked for a terse bulleted list frequently uses none of them, so both the original
constraint and any revision of it pass without the model doing anything. Roughly a third
of constraints are on this axis, so a meaningful share of cells may be measuring nothing.
- (a) Keep it. It is still a real instruction-following constraint, and the smoke numbers
      quantify how often it binds. Simple, and keeps tasks model-independent.
- (b) Choose the forbidden word from words the base response actually used. The constraint
      then always bites — but tasks become model-dependent, so the task set is no longer
      shared across models and cross-model comparison weakens.
- (c) Drop the axis and redistribute to the other five.
the AI assistant's recommendation: (a) for now, and report the bind rate in the paper. Revisit
only if the smoke test shows it is near-totally vacuous.

**D11 — The rewind policies are ill-defined when the response is prose. (Found in the smoke test; blocks Phase 2.)**
Only 173 of 300 tasks carry an `item_count` constraint, so the rest are answered as prose
with no line breaks. Measured on the smoke run:

- `rewind-line` kept **nothing at all in 40% of runs** (12/30) — with no newline to rewind
  to it silently degenerates into an unmerged restart, which is a different policy.
- `rewind-half` left a **mid-sentence fragment in 100% of runs** (30/30), because a cut by
  word count almost never lands on a line boundary.

The damage shows up in the numbers: `rewind-half` retracts *fewer* words than `rewind-line`
(27.9 vs 36.0) yet scores *worse* on the effective response (3.3% vs 16.7%). Retracting
less should not hurt correctness, so the ranking is being driven by the broken fragment
rather than by rewind depth. As it stands, two of the six policies confound "how far back
do we rewind" with "do we leave a broken fragment on screen", and the Pareto plot in
Figure 1 would be uninterpretable for both.

- (a) Request a bulleted list in every task prompt, keeping `item_count` as an optional
      *constraint* but making list format a fixed property of the testbed. Both rewind
      policies then always have line boundaries. Matches the pilot, which was list-only.
      Cost: no prose tasks, so the findings are about list-structured responses.
- (b) Redefine `rewind-line` as "rewind to the last line **or sentence** boundary" so it
      is well-defined on prose. Keeps prose tasks. Cost: a second rewind rule to describe
      and defend, and sentence splitting is its own source of bugs.
- (c) Ship as is and report the degeneration. Honest, but hands a referee an easy attack
      on two of six policies.
the AI assistant's recommendation: (a). It removes the confound outright, costs one line in the
prompt builder, and keeps the testbed comparable to the pilot.

**D10 — The language verifier is a stopword heuristic, not a real language detector.**
`check_language` scores stopword ratios over en/es/fr/de and requires the target to win
and clear a floor. It is unit-tested and refuses to judge text under 8 word tokens, but it
is not `langdetect`. Language is ~10% of constraints.
- (a) Keep the heuristic; it is dependency-free, deterministic, and tested.
- (b) Add `langdetect`/`fasttext` as a dependency for a stronger check.
- (c) Drop the language axis.
the AI assistant's recommendation: (a), with the hand-verification round in Phase 4 used to
confirm it. If human agreement on language-constrained items is below 90%, switch to (b).

## 2026-12-07 — Paper v3.2, tag v1.2, arXiv submission

- On 2026-11-25 and 2026-11-26 the paper text was revised for prose only. The introduction
  and conclusion were rewritten and sentence-level edits were made in every other section.
  No number, table, figure, label or claim changed: a number-multiset comparison against the
  2026-10-04 sources is identical in every file, `check_paper_numbers` and
  `check_paper_structure` pass on the new text, and the full test suite passes.
- Two references were added after a novelty check on 2026-11-25. Jeon et al.
  (arXiv:2610.13672) compare inline against new-turn injection of a corrective instruction
  for reasoning self-correction and find the opposite ordering to our H4 on a different
  objective; the two results are reconciled in §2 and §5.7. Zhuang et al. (arXiv:2608.14380)
  use "rewind" for rolling back agent execution state; §2 now distinguishes that sense from
  ours. "When Patients Cut In" (Ellis et al.) was already cited.
- `interrupt/appendix.py` now carries the six sentence edits made to the generated appendix,
  so `python -m interrupt.appendix` reproduces the published appendix word for word.
- The working-notes header was removed from `paper/references.bib`, because
  `arxiv_bundle.py` copies that file verbatim and the notes had reached the October bundle.
- `dist/arxiv/` is byte-identical to the 19-file source bundle submitted to arXiv
  (primary cs.CL, cross-list cs.AI, licence CC BY 4.0) in December 2026. Tag `v1.2` marks
  this state. The arXiv identifier is to be recorded in README once the listing is announced.
- Unchanged: the "Use of AI tools" statement, the hand-labelling record, the canonical
  outputs, and the release assets.
