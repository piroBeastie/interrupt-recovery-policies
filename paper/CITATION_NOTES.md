# Citation notes

**These are internal provenance records, not part of the paper.** They lived in the `note`
field of `references.bib` until 2026-09-28, where BibTeX was typesetting them into the
bibliography of the compiled PDF -- verification dates, reviewer confirmations and a
correction notice were all printing for a reader. Two had also been garbled by an unescaped
`%`, which comments out the rest of the line in `.bib` exactly as it does in `.tex`.

Keep recording provenance here. Do not put it back in the `.bib`.

## `echochain`

Verified 2026-09-24. Three failure modes; half-duplex control cuts total failures by 40.2% relative to interrupted runs; no system exceeds a 50% pass rate. Author list confirmed from the PDF header by the reviewer, 2026-09-25 (Labelbox).

## `ihbench`

Verified 2026-09-24. Dual-axis evaluation: task fulfillment and recovery quality. Recovery explicitly asks "Does it avoid re-delivering content the user already heard?" -- the voice-domain analogue of our duplication metric. Six interruption types across ten enterprise domains.

## `lrm_interruptible`

Verified 2026-09-24. arXiv:2510.11713, Oct 2025; ICML 2026. Performance drops by up to 60% when updates are introduced late in reasoning -- the precedent for our cut-point effect.

## `interruptbench`

Verified 2026-09-24. Introduces the InterruptBench benchmark (derived from WebArena-Lite) and the addition/revision/retraction taxonomy we adopt. Six LLM backbones, single- and multi-turn.

## `continue_adapt_yield`

Verified 2026-09-24. Human-corpus taxonomy of interrupted-speaker behaviour: continue unchanged / adapt within the turn / yield. 300 human-confirmed cues from unscripted English conversation, 208 validated speaker-listener pairs. Humans adapted in 68.2% of collaborative exchanges vs 34.8% for PersonaPlex. Author list confirmed from the PDF by the reviewer, 2026-09-25 (Besimple AI). The 68.2%/34.8% figures are measured on 66 collaborative pairs; quote that sample wherever they appear.

## `chipchat`

Verified 2026-09-24 (v1 Aug 2025, v2 Jul 2026). Evaluation is LATENCY (sub-second on a Mac Studio without dedicated GPUs). Selective clearing of the KV cache for generated-but-unvocalized content CONFIRMED in the paper body by the reviewer, 2026-09-25 -- it is not in the abstract.

## `activation_steering`

Verified 2026-09-24. Zero-Buffer Benchmark (ZBB); PersonaPlex correctness 28% -> 45% and initial-word occurrence 40% -> 72%, training-free. "Perception vector" is the paper's OWN term, confirmed by the reviewer 2026-09-25: their section 5 is titled "Activation Steering with Perception Vector". Either name is citable.

## `voicechat_tts`

Verified 2026-09-24. Supports mid-utterance interruptions without resetting the KV cache. The abstract states the capability but not a measurement of recovery quality -- cite for the capability only.

## `patients_cut_in`

Verified 2026-09-24. Text-tractable interruption-recovery evaluation for clinical voice agents. Three operational interruption types (recognitional, competitive, transitional sub-unit), four LLM configurations. A brief "sorry to interrupt" marker moves recovery inconsistently across models. Nearest precedent for our splice-format sensitivity. BODY CHECKED by the reviewer 2026-09-25: the marker-ablation section reports the target-question interrupt-fail rate swinging by up to 67 percentage points for the same intervention, and in OPPOSITE directions across models -- Gemini 2.5 Flash 66.7% -> 0%, GPT-5.4 mini 60.0% -> 76.7%. Cite as "moves recovery by up to 67 points, in opposite directions for different models".

## `eager`

Verified 2026-09-24; title taken from the arXiv abstract page and corrected 2026-09-25 ("Code Generation", not "Code Interpreters"). Cite the arXiv version explicitly. Primary contribution is hiding execution latency. The partial-vs-full repair result and the anchoring hypothesis are a SECONDARY finding outside the abstract, CONFIRMED by the reviewer from Table III: the effect ranges from +44.3 (GPT-4o-mini, DSBench) to -15.0 (GPT-5.1-Codex, GitChameleon) -- strongly model- and benchmark-dependent. CORRECTION: an earlier note here gave the range as "+2.1% to +32.3%". That came from a web-search summary, not the paper, and was WRONG. Figures in this file must come from the paper or the abstract page, never from a tool summary.

## `ifeval`

Verified 2026-09-24.

## `ifbench`

Verified 2026-09-24. arXiv:2507.02833. Introduces IFBench.
