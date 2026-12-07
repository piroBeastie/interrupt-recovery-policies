# Rewind, Restart, or Continue?

**Recovery policies for mid-generation interruption, measured with verifiable constraints.**

When a user adds a requirement while a model is still streaming its answer, the text already
on their screen is now partly wrong. Every deployed streaming system decides what to do with
it — continue, rewind, or restart — and the decision is usually made in the UI layer and never
stated. This repository measures seven such policies on 64,900 generations across three
open-weight models, scored with rule-checkable constraints.

The headline is about measurement rather than ranking: **scoring the model's newest turn
instead of the text the user actually received hides a 54 to 65 point deficit**, and on
llama3.1:8b it makes the naive policy, which keeps the partial answer and continues in a
new turn, statistically indistinguishable from the best one.

Paper: `paper/main.pdf` (built from `paper/main.tex`).

**The arXiv preprint corresponds to tag `v1.2`** (paper text v3.2: a prose revision of the
October text with two references added; no number, table, figure or claim changed, and
`check_paper_numbers` passes on it). `v1.1` is the October text with the audited appendix;
`v1.0` is the first public release. The raw generations are attached to the `v1.0` release
and are unchanged by every later tag. `dist/arxiv/` is byte-identical to the source bundle
submitted to arXiv.

---

## Reproduce every number in the paper

Every quantitative figure in the paper is emitted by one script over one declared population.
A checker verifies each number in the body against that script's output, with a documented
list of exceptions for numbers quoted from cited work and for the description of the
apparatus; the appendix is generated from the same script and from the task definitions.

```bash
python -m interrupt.canonical                 > results/canonical_3models.txt
python -m interrupt.canonical --stratum prose > results/canonical_prose.txt
python -m interrupt.check_paper_numbers       # must print PASS
```

`check_paper_numbers` fails if any figure in `paper/*.tex` does not appear in one of those two
outputs, and additionally flags two LaTeX defects that a numeric check cannot see: an
unescaped `%` (which comments out the rest of a line and silently deletes a table column) and a
table row terminated by a single backslash.

**Ollama must be running** for the cost tables: `interrupt/tokens.py` queries it for each
model's own system prompt, which is needed to reconstruct prompts exactly. Without it the cost
section is skipped and says so loudly.

```bash
pytest          # 176 tests
```

## Re-run the experiments

```bash
python -m interrupt.tasks --out tasks.jsonl
python -m interrupt.prose --out prose_tasks.jsonl

# main grid, per model
python -m interrupt.run --model qwen2.5:7b-instruct-q4_K_M
python -m interrupt.run --model qwen2.5:7b-instruct-q4_K_M --policies continue-inline \
    --out results/qwen2.5_7b-instruct-q4_K_M_inline.jsonl

# prose stratum, all seven policies in one pass
python -m interrupt.run --stratum prose --model qwen2.5:7b-instruct-q4_K_M \
    --policies continue,continue-inline,continue-instructed,rewind-line,rewind-half,restart-merged,restart-with-trace \
    --out results/prose_qwen2.5_7b-instruct-q4_K_M.jsonl

python -m interrupt.verify_complete results/<file>.jsonl    # completeness gate
```

Runs are resumable: one flushed JSONL row per generation, and re-running skips rows already
present. Full grid is roughly 21 hours of GPU time across the three models on an RTX 4060.

---

## What is where

| path | |
|---|---|
| `interrupt/canonical.py` | **the only permitted source of paper numbers.** One population, contiguous bands, asserted identities |
| `interrupt/check_paper_numbers.py` | enforces that rule against `paper/*.tex` |
| `interrupt/run.py` | resumable runner |
| `interrupt/policies.py` | the seven policies and the text surgery |
| `interrupt/verifiers.py` | seven rule-based constraint checkers |
| `interrupt/prose.py` | the prose stratum: clause splitting, clause-unit rewinds |
| `interrupt/echo.py` | prefix-echo measures (does the model re-emit what the user already saw?) |
| `interrupt/appendix.py` | generates `paper/appendix.tex` from the task definitions |
| `DECISIONS.md` | **the audit trail.** Every decision, pre-registration, correction and disclosure, dated |
| `results/canonical_*.txt` | the saved analysis output every document quotes |

## Data

The raw generations are **358 MB across 34 JSONL files** and are distributed as a
**release asset**, not in the git tree. Each row carries the model tag, quantization, Ollama
version, seed, `num_predict`, `num_ctx`, GPU/CPU placement, cut point, policy, interruption
type, the partial response, the continuation, the effective response, per-constraint results,
token counts and wall time.

Most of those files are deliberately **not** the reported population. Reading a number out of
the wrong one will disagree with the paper, so the breakdown is exact:

| | files | size | what it is |
|---|---|---|---|
| `*_rescored.jsonl` | 6 | 138 MB | **the reported runs.** Verdicts recomputed after a verifier fix, on identical stored text. These are the files to use. |
| originals, no suffix | 10 | 172 MB | the same generations before that rescoring. Kept under the append-only rule. |
| `*_NOSYS`, `*_NOBOS` | 6 | 38 MB | two confounded raw-prompt passes, a missing system block and a missing BOS token. Reported as ablations in Appendix A.12 and never loaded. |
| `*_ABANDONED*` | 4 | 8 MB | runs stopped for a stated reason: a CPU run, an Ollama version change, a prose pass whose prompts used a word the format forbids. |
| `smoke_*`, `preflight_*` | 8 | 2 MB | pipeline and task-design checks, six to a few hundred rows. Never paper numbers. |

The authoritative list is `MODELS` and `PROSE_MODELS` at the top of `interrupt/canonical.py`:
those are the only files the analysis opens. If a figure you compute disagrees with the paper,
check that list first.

## Citation

```bibtex
@article{chahal2026rewind,
  title   = {Rewind, Restart, or Continue? Recovery Policies for Mid-Generation
             Interruption, Measured with Verifiable Constraints},
  author  = {Chahal, Nanakjot Singh},
  year    = {2026},
  journal = {arXiv preprint arXiv:XXXX.XXXXX}
}
```
Replace `XXXX.XXXXX` with the identifier once the listing is announced.

## Licence

- **Code** (`interrupt/`, `tests/`, `*.cmd`): MIT. See `LICENSE`.
- **Data and paper** (`results/`, `tasks.jsonl`, `prose_tasks.jsonl`, `paper/`):
  CC BY 4.0. See `LICENSE-DATA`.

## Honest notes

Three of six pre-registered hypotheses failed and are reported as failures. Generation is not
bit-reproducible across sessions — 13/20 exact text match, though 20/20 identical outcome
labels — so re-running will reproduce the conclusions and not the token strings. The
verification history, including several claims of ours that were falsified and withdrawn, is
in `DECISIONS.md`; it is long on purpose.
