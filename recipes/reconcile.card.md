# card: reconcile (O3): for the human running it

Companion to `recipes/reconcile.md`. Read this before you trust a cross-engine comparison.

## Purpose

Make four engines comparable without pretending they agree: measure how little their cited
webs overlap, profile each engine's citation ecosystem, and disclose the exact method, so
the comparison is honest instead of a blended number that hides the disagreement.

## What it can verify

- The pairwise and mean cross-engine cited-domain overlap (Jaccard), reproducibly from cache.
- Each engine's citation ecosystem mix (reddit / wikipedia / publishing / other, etc.).
- That a stated finding is tied to real counts and that recommendations are hedged.

## What it cannot verify

- **Causation.** "Do X to get cited more" is a directional hypothesis; proving it needs the
  O2 difference-in-differences before/after run, which is not yet wired live.
- **Whether Gemini's reported domains match the live redirect target.** Gemini is a
  documented proxy for Google AI Overviews; the real domain is recovered from `web.title`,
  not by following the redirect, and that recovery is un-verified against the live target.
- Overlap outside the run's locale (cited sets are locale-sensitive).

## Dependencies

`pocs/reconcile`, `pocs/insights`, `pocs/metrics`, `pocs/rigor`. Pure computation; the
recompute path needs only `data/cache/` on disk. No keys, no network.

## Annotated commands

- `uv run python pocs/reconcile/recompute_from_cache.py`: re-derives overlap offline from
  cached responses; the every-number-traces demonstration ($0).
- `app/geo.py run ...`: produces the full `reconciliation` block including the methodology card.
- `app/geo.py report --input ... --store data/geo.sqlite`: renders the dashboard from saved
  artifacts with zero re-spend.
- `uv run pytest pocs/reconcile pocs/insights -q`: proves overlap math and hedged insights.

## What it produces

The `reconciliation` block (overlap, ecosystem, divergence, SoV, methodology card) and the
`insights` findings/recommendations in the GeoReport, plus the rendered HTML dashboard.

## Failure modes (>= 4, incl. drift and contract-violation)

1. **The blended single score (contract-violation).** Averaging four engines into one
   "visibility score." Forbidden: overlap is ~11-13%, so a blend hides the disagreement it
   should surface. The recipe hard-stops on any attempt to emit one.
2. **The Gemini redirect false-negative.** Naively reading the domain from Gemini's
   grounding URI collapses every citation to `vertexaisearch.cloud.google.com`, so a naive
   tool reports "Gemini cites nothing." Guard: `_gemini_domain` recovers the real host from
   `web.title`; the caveat is disclosed in the methodology card.
3. **Cross-engine drift / stale overlap.** Cited webs churn 40-60% monthly, so an overlap
   number ages; comparing overlaps computed on different dates without noting it misleads.
   Mitigate: stamp date + locale; re-derive from the dated cache.
4. **Inconsistent normalization.** Different domain rules per engine make Jaccard
   meaningless. Guard: one `normalize_domain` for all four, disclosed in the card.
5. **Unhedged recommendation.** Presenting a correlation ("review sites get cited") as a
   proven lever. Guard: `insights` labels every recommendation a directional hypothesis and
   points to O2 for proof.
6. **Degenerate SoV shown as a ranking.** With too few category-surfacing prompts, per-engine
   SoV is degenerate; presenting it as a leaderboard is dishonest. Mitigate: report the
   degeneracy (and the wide CI), do not rank.
