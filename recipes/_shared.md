# recipes/_shared.md: the shared contract every AI_GEO recipe inherits

This file is the read-first floor for every recipe in this folder. A recipe may add
rules; it may never relax these.

## Prime Directive

Run the pipeline and read the report before you claim anything. Never invent a rate,
an overlap, a citation count, or a spend figure. The whole thesis of this project
(`RESEARCH.md`, `COMPETITIVE_LANDSCAPE.md`) is that the commercial GEO market ships
single-run "visibility scores" with no confidence, no distinguishability test, and no
causal proof. A number this project prints that did not come from a script over a
record, and is not labeled a judgment, is the exact failure the project exists to name.

## Sources of truth

- **Code + tests:** `pocs/`, `app/`, `server/` (all offline-testable).
- **Records:** the append-only fact store `data/geo.sqlite`, cached raw engine
  responses `data/cache/<engine>/`, the spend ledger `data/cost_ledger.json`, and the
  generated reports `data/reports/*.json`. All of `data/` is gitignored (see
  `DATA_CONTRACT.md`): it is local evidence, reproducible, never committed.
- **Standing analysis:** `docs/OBSERVATIONS_AND_ANALYSIS.md` (the honesty ledger),
  `ANALYSIS_REPORT.md` (dated running log).

## The Verified-Data Rules (eight)

1. **Read before you claim.** Run the relevant stage (or re-derive from cache) and read
   its output. Do not quote a number you did not just produce or trace to a record.
2. **Every rate carries a confidence interval.** Mention, citation, and share-of-voice
   are emitted as an `Estimate(point, lo, hi, n)` (Wilson interval, or cluster bootstrap
   for SoV; `pocs/rigor/rigor.py`). A bare rate without its interval is not shown.
3. **No fabricated distinguishability.** Only claim engine or brand A differs from B when
   `two_proportion_test` returns `distinguishable=True`. If the gap is within noise, say
   "within noise," never "A beats B."
4. **Zero data means maximal uncertainty, not a hopeful number.** Wilson with `n == 0`
   returns `[0, 1]`. SoV computed on `repeats < 5` is flagged degenerate, not reported
   as a rank.
5. **Recommendations are directional hypotheses, not proven levers.** A causal claim
   requires the difference-in-differences before/after design with a holdout control
   (`pocs/causal`); until that is run live, "impact" is labeled a hypothesis.
6. **Synthetic is labeled synthetic.** Dry-run output is deterministic fabrication for
   wiring and demos. It carries the `SYNTHETIC` note and is never presented as a
   measurement of a real brand.
7. **Sentiment is withheld until validated.** Sentiment is reported only after the
   LLM-judge clears Cohen's kappa >= 0.6 against a hand-labeled gold set. No gold set,
   no sentiment number.
8. **Secrets and spend are gated.** No API key, secret, or PII ever enters git
   (`DATA_CONTRACT.md`, `make doctor`). Every live call passes a pre-flight budget guard
   that cannot exceed $2 per provider (`pocs/connectors/budget.py`).

## Provenance labels (use these exact words)

`record` (a row in the fact store / an on-disk artifact) · `script-output` (computed by
a named function, reproducible) · `external-source` (a third party's number, cited) ·
`model-inference` (an engine or LLM-judge produced it) · `local-evidence` (a real run
whose artifact is gitignored, re-derivable) · `judgment` (a human opinion) · `missing`
(not implemented yet).

## The attested spine

Deep attestation covers three stages, not the whole platform:

**prompt-set (R1) -> measure (multi-engine citation with CIs) -> reconcile (O3).**

Each stage has a recipe (`.md`) and a human card (`.card.md`) in this folder.
