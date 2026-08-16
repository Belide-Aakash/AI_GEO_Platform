# recipe: reconcile (O3): cross-engine overlap, distinguishability, and a disclosed methodology

Inherits `recipes/_shared.md`. Do not relax anything there.

## 1. Executive summary

Take the per-engine measurements and reconcile them into one comparable view: how much do
the engines' cited-domain sets actually overlap (pairwise Jaccard), what does each engine's
citation ecosystem look like, and where do they diverge, all under one disclosed
normalization with a machine-readable methodology card. This is stage 3 of the attested
spine. Its honesty burden is the hardest: every vendor's "Share of Voice" means something
different, so this stage refuses to blend engines into a single score and instead states,
in the report itself, exactly how each number was produced and what it does not cover.

## 2. Required reads (in order)

1. `recipes/_shared.md`.
2. `pocs/reconcile/reconcile.py` (overlap, per-engine SoV, divergence, methodology card).
3. `pocs/reconcile/recompute_from_cache.py` (offline re-derivation from `data/cache/`).
4. `pocs/insights/insights.py` (evidence-tied findings + hedged recommendations).

## 3. Phase gates

- **Gate A (inputs):** >= 2 engines' runs are present; overlap is undefined for one engine.
- **Gate B (normalization):** the same domain-normalization rule is applied to every engine
  (host, lower-cased, `www.` stripped, subdomain-aware), or the comparison is void.
- **Gate C (disclosure):** the methodology card, including the Gemini-proxy and
  redirect-recovery caveats, is attached to the output. No card, no ship.

## 4. Primary stored tools

- `pocs/reconcile/reconcile.py::reconcile(runs, ...)` -> overlap + ecosystem + divergence +
  `MethodologyCard`.
- `pocs/reconcile/reconcile.py::overlap_report` / `::jaccard`.
- `pocs/reconcile/recompute_from_cache.py`, re-derive overlap offline, $0.
- `pocs/insights/insights.py::generate_findings`, `::generate_recommendations`.
- Wired in `app/pipeline.py::run_pipeline` (step 4) when `len(runs) >= 2`.

## 5. Workflow

```bash
# Re-derive the cross-engine overlap offline from cached responses ($0, no keys):
uv run python pocs/reconcile/recompute_from_cache.py
# -> prints unique domains/engine and mean pairwise Jaccard from data/cache/

# Full stage inside a run (dry or --live) writes the "reconciliation" report block:
uv run python app/geo.py run --brand "Asana" --category "..." --target-domain asana.com \
    --competitor-domains monday.com,trello.com
# Render a saved report + fact store into the dark dashboard (no re-spend):
uv run python app/geo.py report --input data/reports/<file>.json --store data/geo.sqlite

# Prove it:
uv run pytest pocs/reconcile pocs/insights -q
```

## 6. Output contract

A `reconciliation` block with: `overlap` (`mean_pairwise_jaccard`, `pairwise_jaccard`,
`per_engine_unique_domains`), `ecosystem_profile` (fraction of citations per source
bucket, per engine), `divergence`, per-engine `share_of_voice` with CIs, and a
`methodology` card carrying `engines`/models, `domain_normalization`, `metric_definitions`,
`locale`, and a `caveats` list. Plus `insights`: findings and recommendations, each tied to
concrete domains/engines/counts and labeled a directional hypothesis. See
`data/reports/asana_2026-08-14.json` lines 150-245.

## 7. Verification checks

- `uv run pytest pocs/reconcile pocs/insights -q` is green.
- `recompute_from_cache.py` reproduces the overlap from `data/cache/` (offline, $0).
- The methodology `caveats` include the Gemini-proxy and redirect-recovery lines verbatim.
- Every recommendation carries a hedge; none asserts proven causation.
- Domain normalization is identical across engines (spot-check the card).

## 8. Logging rules

Record in `logs/RUN_LOG.md`: `mean_pairwise_jaccard`, the per-engine unique-domain counts,
the source of the run (live report vs cache recompute), and any divergence flagged. Note
that overlap and SoV are `local-evidence` when derived from gitignored `data/`, and name
the recompute script so the number is reproducible.

## 9. Stop conditions

Stop if: fewer than two engines have runs (Gate A); normalization is inconsistent across
engines (Gate B); or the methodology card / caveats are missing (Gate C). Do not emit a
blended single "visibility score" under any circumstances: that is the market failure this
stage exists to refuse.
