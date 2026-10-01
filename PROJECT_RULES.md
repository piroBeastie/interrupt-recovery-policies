# Project rules: recovery policies for mid-generation interruption in LLMs

Research paper (target: arXiv preprint, then an ACL/EMNLP-style workshop).
Working title: "Rewind, Restart, or Continue? Recovery Policies for Mid-Generation
Interruption, Measured with Verifiable Constraints."

## The research question (do not re-derive this; it is settled)
When a user injects new information while an LLM is mid-response, what should happen to
the tokens already generated? Every deployed system chooses silently. Nobody has measured it.
We compare recovery policies on correctness AND on user-visible cost (already-shown text
that gets retracted, tokens regenerated), and we show that the accounting rule (score
everything the user received vs. only the last turn) HIDES a 54-64 point deficit and makes
the naive policy (keep the partial answer, continue in a new turn) look statistically
indistinguishable from the ceiling.

NOTE, 2026-09-27 (edited with the user's authorisation, relayed via the reviewer): this
sentence previously read "changes which policy wins". That is H0 verbatim, and **H0 failed
on all three models** - `continue-turn` never significantly beats restarting under either
rule. The claim above is what the data support, and it is stronger than a rank flip: on
llama3.1:8b the difference under last-turn scoring is +1.2 [-2.3, +4.9], statistically
indistinguishable from zero, while the same comparison on everything the user received is
-63.9 [-67.9, -59.8]. Do not reintroduce the old wording anywhere; `paper/results.tex` is
titled "H0: the ranking does not reverse" for this reason.

NOTE, 2026-10-01: "cheapest policy" above was corrected to "naive policy". An independent
audit found continue-turn called the cheapest policy five times across the paper when Table 4
ranks it third under KV-reuse accounting and fifth under no-cache; continue-inline is the
cheap one. The paper now uses "naive policy", defined in Section 4.

Novelty was verified on 2026-09-20. Nearest prior work — cite these, do not re-search:
- EchoChain (arXiv 2604.16456): 3 failure modes (contextual inertia, interruption amnesia,
  objective displacement); half-duplex control cuts failures 40%; no policy comparison.
- IHBench (arXiv 2606.19595): voice agents fail to continue after backchannels — they restart
  or repeat; no policy comparison.
- InterruptBench (arXiv 2604.00892): addition/revision/retraction taxonomy for web agents.
- "Are Large Reasoning Models Interruptible?" (arXiv 2510.11713): diagnostic only.
- MIT perception-vector paper (arXiv 2606.11386): fixes perceptual onset in full-duplex
  speech models only.
- ChipChat (arXiv 2509.00078): clears unvocalized KV cache on interruption, unevaluated.
- EAGER (arXiv 2604.00491): partial-code repair sometimes beats full-code repair.
- IFEval (arXiv 2311.07911) / IFBench (arXiv 2507.02833): verifiable constraints, single-turn.

## Pilot already done (pilot.py, pilot_results.jsonl, PILOT_NOTES.md)
Qwen2.5-1.5B Q4 on CPU, 6 tasks: continue = 0/12 on effective response but 8/12 on last
turn alone (model re-emits the whole list -> duplicates); restart = 6/12 but retracts ~18
shown words; rewind-one-line = 3/12. Pipeline validated. These are NOT paper numbers.

## Hardware and budget — hard constraints
- Laptop RTX 4060, 8 GB VRAM. Only 4-bit quantized 7-8B models fit. Never load fp16 7B.
- Zero API budget. Local models only unless the user provides a free-tier key.
- Serve models with Ollama (GPU, Windows-native) or llama-cpp-python with CUDA. Prefer Ollama.
- Long runs must be resumable: write one JSONL row per generation, skip rows already done.

## Experimental design (PLAN.md has details; changes require a note in DECISIONS.md)
Models: qwen2.5:7b-instruct-q4_K_M, llama3.1:8b-instruct-q4_K_M, qwen2.5:1.5b (small baseline).
Tasks: ~300 generated prompts, 6 domains, each with 3 verifiable constraints.
Constraint types (all rule-checkable): exact item count, required keyword, forbidden word,
word limit, all-lowercase / title-case, response language, ends-with phrase.
Interruption types: additive (new constraint), revision (change an existing constraint),
retraction (drop a constraint).
Cut points: 25%, 50%, 75% of the uninterrupted response (by tokens).
Policies: continue, continue-instructed ("continue from where you stopped, do not repeat"),
rewind-line, rewind-half, restart-merged, restart-with-trace.
Decoding: greedy, max 300 new tokens, fixed seed where sampling is used.
Metrics per row: effective-response pass, last-turn pass, failure label
(pass / inertia / displacement / both), retracted tokens, regenerated tokens, wall-clock.

## Engineering rules
- Verifiers get unit tests before any model run. A wrong verifier poisons everything.
- Results are append-only. Never edit or delete a results file; write a new one.
- Log model tag, quantization, Ollama version, cut point, policy, seed in every row.
- Score the uninterrupted base response first; report results both overall and restricted
  to tasks whose base passed.
- Before any run longer than 30 minutes, print the estimated runtime and ask the user.
- Do not add models, policies, or constraint types without asking. Scope creep kills this.
- When something is ambiguous, write the two options in DECISIONS.md and ask; don't pick.

## Division of labour
- AI assistant: environment, code, runs, analysis, figures, LaTeX draft.
- User: decisions logged in DECISIONS.md, hand-verification of 50 effective responses,
  the abstract and the limitations section in his own words.
