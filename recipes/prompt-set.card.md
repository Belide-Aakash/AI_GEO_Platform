# card: prompt-set (R1): for the human running it

Companion to `recipes/prompt-set.md`. Read this before you trust the prompt set.

## Purpose

Build the measurement instrument: the set of prompts real buyers would ask, labeled by
intent and guarded against branded skew, so downstream visibility rates measure the
category and not a stacked deck.

## What it can verify

- That the shipped set stays under the 30% branded-question ceiling (`skew_check`).
- That the intent mix matches the configured 80/10/10 target deterministically.
- That the same brand profile yields the same prompts (reproducible instrument).

## What it cannot verify

- **Whether the prompts reflect real search intent.** Templates are heuristic, not fit to
  real query-log data. Treat the output as a curatable draft (a `judgment`), not ground truth.
- Whether a prompt will actually trigger web search in a given engine (trivial/evergreen
  prompts often return zero citations; that is measured later, in `measure`).

## Dependencies

`pocs/onboarding`; optionally `pocs/keyword_to_prompt` (R3) to seed from an SEO keyword
list. Pure Python, offline, no keys.

## Annotated commands

- `uv run python app/geo.py run --brand ... --category ... --target-domain ... --competitor-domains ...`
  runs a $0 dry-run and prints the `prompt_set` block (text, intents, skew). Use this to
  eyeball the instrument before any live spend.
- `uv run pytest pocs/onboarding -q` proves the skew and intent-mix guards.

## What it produces

The `prompt_set` field of the GeoReport: the prompts, their intent labels, the skew
summary, and the intent breakdown.

## Failure modes (>= 4, incl. drift and contract-violation)

1. **Branded skew (the inflation trap).** Too many "Is Asana good?" prompts make every
   engine mention the brand and the visibility rate looks great for a rigged reason.
   Guard: `skew_check` rejects a set over the 30% ceiling. If you bypass it, you have
   fabricated the result.
2. **Contract-violation: shipping a skewed or wrong-mix set anyway.** If `skew.ok` is
   false or the intent mix is off and you proceed to `measure`, every downstream number
   is void. Hard stop per the recipe.
3. **Intent drift.** Editing templates over time silently shifts the informational/
   commercial balance, so this month's rates are not comparable to last month's. Mitigate:
   pin the mix, log it every run, and diff it across runs.
4. **Heuristic prompts mistaken for validated ones.** Presenting template output as if it
   were fit to real query data. Mitigate: it is labeled a `judgment`; keep that label.
5. **Non-determinism.** A stray unseeded random call would make the instrument
   irreproducible. Guard: deterministic largest-remainder split; the tests assert
   same-input-same-output.
