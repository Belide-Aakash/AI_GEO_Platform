# recipe: measure: multi-engine citation measurement, every rate with a confidence interval

Inherits `recipes/_shared.md`. Do not relax anything there.

## 1. Executive summary

Ask each of the four answer engines (OpenAI, Perplexity, Gemini, Anthropic) every prompt,
several times, then compute how often the brand is *mentioned* and how often the target
domain is *cited*, plus share-of-voice and citation position. This is stage 2 of the
attested spine and the honest core of the whole project: every rate is emitted as an
`Estimate(point, lo, hi, n)` with a Wilson or bootstrap interval, so a single-run number
is never shown naked. Live calls are hard-capped at $2 per provider before the network is
touched. The default is a $0 synthetic dry-run, loudly labeled synthetic.

## 2. Required reads (in order)

1. `recipes/_shared.md`.
2. `pocs/rigor/rigor.py` (Wilson interval, cluster bootstrap, two-proportion test).
3. `pocs/metrics/metrics.py` (mention / citation / SoV / position as Estimates; sentiment).
4. `pocs/connectors/connectors.py` and `pocs/connectors/budget.py` (the 4 adapters + guard).
5. `app/pipeline.py` (how they wire together).

## 3. Phase gates

- **Gate A (instrument):** a prompt set that passed the `prompt-set` recipe exists.
- **Gate B (budget, live only):** `CostLedger.guard` confirms the pre-flight estimate
  will not exceed $2/provider. If it would, the call is refused and never sent.
- **Gate C (keys, live only):** required API keys are present in `.env`; absent -> stay in
  dry-run, do not fabricate a live number.

## 4. Primary stored tools

- `pocs/metrics/metrics.py::compute_brand_metrics(...)` -> `BrandMetrics(mention, citation,
  share_of_voice, position, n_runs)`.
- `pocs/rigor/rigor.py::proportion_estimate`, `::wilson_interval`, `::share_of_voice_ci`,
  `::two_proportion_test`.
- `pocs/connectors/connectors.py::ENGINES` (the 4 adapters) + `budget.py::CostLedger.guard`.
- Wired in `app/pipeline.py::run_pipeline` (steps 2-3); driven by `app/geo.py run`.

## 5. Workflow

```bash
# DRY-RUN (default): deterministic synthetic runs, $0, produces real CIs on fake data.
uv run python app/geo.py run --brand "Asana" --category "project management software" \
    --target-domain asana.com --competitor-domains monday.com,trello.com,clickup.com

# LIVE (real engines, budget-guarded to $2/provider): add --live, requires .env keys.
uv run python app/geo.py run --brand "Asana" --category "..." \
    --target-domain asana.com --competitor-domains monday.com,trello.com --live

# Prove the math and the guard:
uv run pytest pocs/rigor pocs/metrics pocs/connectors -q
```

## 6. Output contract

Per engine, a `per_engine_metrics` block with `mention`, `citation`, and `share_of_voice`
each as `{point, lo, hi, n, confidence}`, plus `position` (`mean_rank`, `mean_first_offset`,
`n_cited`) and `n_runs`. Plus a `spend` block per provider (`spent`, `cap`) and a `mode`
of `live` or synthetic. A dry run additionally carries the `SYNTHETIC` note. Sentiment is
absent unless a gold-set kappa >= 0.6 has licensed it. See
`data/reports/asana_2026-08-14.json` for the exact shape.

## 7. Verification checks

- `uv run pytest pocs/rigor pocs/metrics pocs/connectors -q` is green.
- Every emitted rate has a non-null `lo`, `hi`, `n`; no bare point without an interval.
- With `n == 0` the citation interval is `[0, 1]` (maximal uncertainty), not a low guess.
- Live only: final `spend[provider].spent <= 2.00` for every provider.
- The budget test proves the network is never called once over cap
  (`pocs/connectors/test_connectors.py::test_query_blocked_when_over_budget_never_calls_network`).

## 8. Logging rules

Record in `logs/RUN_LOG.md`: mode (dry/live), models used, prompts x repeats x engines,
the per-engine point rates with CIs, the total spend per provider, and any engine that
returned zero citations (evergreen-prompt effect). Label the LLM half of anything (raw
answers, sentiment) `model-inference`. Never log a real API key.

## 9. Stop conditions

Stop if: no valid prompt set (Gate A); a live call would breach the $2 cap (Gate B, refuse
that call); keys are missing for a requested live run (Gate C, stay dry-run). Stop and flag
rather than report if repeats < 5 (SoV will be degenerate) or if an engine returns zero
citations across the set (report the zero honestly with its wide CI; do not impute).
