# recipe: prompt-set (R1): turn a brand into an honest, intent-labeled prompt set

Inherits `recipes/_shared.md`. Do not relax anything there.

## 1. Executive summary

Given a brand, category, and competitors, produce the set of natural-language prompts a
real buyer would type into an AI answer engine, labeled by intent (informational /
commercial / navigational) and checked so the set is not secretly stacked with branded
questions that would inflate every downstream metric. This is stage 1 of the attested
spine. The output is the measurement instrument: if the prompts are skewed, every rate
that follows is skewed, so the honesty guard lives here, before a single engine is
called.

## 2. Required reads (in order)

1. `recipes/_shared.md` (the Verified-Data Rules).
2. `pocs/onboarding/onboarding.py` (the generator + the two guards).
3. `pocs/onboarding/README.md` and `pocs/onboarding/test_onboarding.py`.
4. `pocs/keyword_to_prompt/keyword_to_prompt.py` (R3, optional: seed from an SEO keyword list).

## 3. Phase gates

- **Gate A (inputs):** brand, category, and >= 1 competitor are present. Stop if not.
- **Gate B (skew):** the generated set passes `skew_check` (branded ratio <= 0.30).
  If it fails, the set is rejected, not shipped.
- **Gate C (intent mix):** the set matches the 80/10/10 informational/commercial/
  navigational target (largest-remainder rounding) within tolerance.

## 4. Primary stored tools

- `pocs/onboarding/onboarding.py::build_prompt_set(profile, n_total=...)`, the entry point.
- `pocs/onboarding/onboarding.py::skew_check(...)`, the branded-ratio ceiling guard.
- `pocs/onboarding/onboarding.py::_largest_remainder(...)`, the deterministic intent split.
- Invoked end-to-end inside `app/pipeline.py::run_pipeline` (step 1) and surfaced in the
  report's `prompt_set` block. There is no standalone `geo` subcommand for R1 alone; run
  it via a dry-run (below) or the unit tests.

## 5. Workflow

```bash
# See the prompt set + skew + intent mix without spending anything ($0, synthetic):
uv run python app/geo.py run --brand "Asana" --category "project management software" \
    --target-domain asana.com --competitor-domains monday.com,trello.com,clickup.com
# -> read the "prompt_set" block in the printed report / data/reports/<slug>_<date>.json

# Prove the guards hold:
uv run pytest pocs/onboarding -q
```

The LLM-drafting refinement step is injectable and is never called by the tests or by a
dry run; the deterministic template path is what ships and what is attested.

## 6. Output contract

A prompt set object with, per prompt: the text, an `intent` label, and a `branded` flag;
plus a `skew` summary (`branded`, `total`, `branded_ratio`, `max_branded_ratio`, `ok`,
`message`) and an `intents` breakdown with counts and fractions. This is the exact shape
that lands in the report's `prompt_set` field (see `data/reports/asana_2026-08-14.json`
lines 125-149: 10 prompts, 80/10/10, branded_ratio 0.10, ok=true).

## 7. Verification checks

- `uv run pytest pocs/onboarding -q` is green.
- The emitted `skew.ok` is `true` and `branded_ratio <= max_branded_ratio`.
- Intent fractions match the configured mix within largest-remainder tolerance.
- The set is deterministic for a fixed seed/profile (same input -> same prompts).

## 8. Logging rules

Record in `logs/RUN_LOG.md`: the brand/category, `n_total`, the resulting
`branded_ratio`, the intent split, and whether skew passed. If the set was regenerated
because skew failed, log both attempts. Label the prompt templates a `judgment`: they are
heuristic and not yet validated against real search-intent data (see
`docs/OBSERVATIONS_AND_ANALYSIS.md`), so downstream output is a curatable draft.

## 9. Stop conditions

Stop and do not proceed to `measure` if: an input is missing (Gate A), skew cannot pass
(Gate B), or the intent mix is off (Gate C). A skewed instrument invalidates every
downstream rate, so a failed prompt set is a hard stop, not a warning.
