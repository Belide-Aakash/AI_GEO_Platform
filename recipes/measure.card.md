# card: measure: for the human running it

Companion to `recipes/measure.md`. Read this before you trust a rate.

## Purpose

Measure how a brand shows up across four AI answer engines, and attach a confidence
interval to every rate so a noisy single-run "visibility score" can never masquerade as a
fact.

## What it can verify

- The observed mention / citation / share-of-voice rate **and its uncertainty** (Wilson
  interval, cluster bootstrap for SoV).
- Whether two engines (or the brand vs a competitor) are statistically distinguishable or
  within noise (`two_proportion_test`).
- That live spend stayed under $2 per provider (the ledger is the record).

## What it cannot verify

- **Why** an engine cites what it cites (that is stage 3 reconcile + a hypothesis, not proof).
- Sentiment, unless a hand-labeled gold set has cleared kappa >= 0.6 (not yet collected;
  sentiment is therefore withheld).
- That a dry-run number means anything about a real brand (synthetic is labeled synthetic).
- Anything about locales other than the one run (cited sets are locale-sensitive).

## Dependencies

`pocs/rigor` (numpy, scipy), `pocs/metrics`, `pocs/connectors` (httpx, google-genai,
openai, anthropic for live only), `pocs/factstore`. Live runs need `.env` keys.

## Annotated commands

- `app/geo.py run ...` (no `--live`): $0 synthetic, real CIs on fake data, safe to demo.
- `app/geo.py run ... --live`: real engines, budget-guarded; writes rows to
  `data/geo.sqlite`, raw responses to `data/cache/`, spend to `data/cost_ledger.json`.
- `uv run pytest pocs/rigor pocs/metrics pocs/connectors -q`: proves the math and the guard.

## What it produces

The `per_engine_metrics` and `spend` blocks of the GeoReport, and the fact-store rows that
back them.

## Failure modes (>= 4, incl. drift and contract-violation)

1. **The naked score (contract-violation).** Printing a rate without its interval, exactly
   what the market does. Guard: metrics only ever return an `Estimate` with `lo/hi/n`; a
   report that drops the interval violates the output contract.
2. **Fabricated distinguishability.** Claiming "OpenAI beats Perplexity" on an 82% vs 74%
   gap that a two-proportion test calls within noise. Guard: use `two_proportion_test`;
   `distinguishable=False` means say so.
3. **Zero-citation imputation.** An engine cites the brand 0/50; a dishonest tool would
   round up or hide it. Guard: `[0, 1]`-style wide Wilson CI, reported as the real zero.
4. **Month-to-month citation drift.** The cited web churns 40-60% monthly, so a single
   snapshot ages fast; comparing across months without noting drift misleads. Mitigate:
   `citation_drift` quantifies churn; stamp every report with its date and locale.
5. **Budget blowout.** A retry loop or a mispriced model quietly overspends. Guard:
   `CostLedger.guard` refuses any call whose pre-flight estimate would cross $2/provider,
   before the network call; the test asserts no call is made once over cap.
6. **SoV degeneracy read as a ranking.** With few prompts, SoV collapses to 0 or 1 and
   looks like a verdict. Guard: the pipeline flags `repeats < 5`; SoV degeneracy is
   reported, not ranked.
