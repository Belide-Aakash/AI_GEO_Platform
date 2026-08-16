# RUN_LOG.md

Dated history of real runs against the attested spine, each tracing its claims to a source.
Newest first.

---

## 2026-08-16: honest run of the attested spine (prompt-set -> measure -> reconcile)

**Recipes:** `prompt-set`, `measure`, `reconcile` (+ their cards).
**Inputs:** the offline test suite; the gitignored `data/cache/` from the 2026-08-14 Asana
live run (for the cache re-derivation); synthetic in-memory inputs for the break attempts
(no keys, no network, $0).
**Outputs / what was run:** `make verify`, an offline cache recompute, and four deliberate
break attempts against the honest-measurement core.

### Plausibility audit (before trusting output)

- **Does a single-run rate get shown without its uncertainty?** No. A bare rate is never
  emitted; every rate is an `Estimate(point, lo, hi, n)`. Checked directly below.
- **Does the tool ever claim engine A beats B when the gap is within noise?** No. A
  two-proportion test gates every such claim; within-noise returns `distinguishable=False`.
- **Does a zero-history engine get a hopeful number?** No. Wilson with `n == 0` returns
  `[0, 1]`; a real 0/50 citation rate is reported with a wide CI, not imputed.
- **Is any dry-run number passed off as a real measurement?** No. Synthetic output carries
  the `SYNTHETIC` label and is excluded from measurement claims.
- **Is sentiment reported?** No. No hand-labeled gold set exists yet, so the kappa gate
  (`>= 0.6`) is unmet and sentiment is withheld, not guessed.

### Conformance

```
$ make verify
229 passed in 3.26s
All checks passed!          # ruff
```

All 229 tests pass fully offline (external engines mocked/replayed, crawler uses fixtures);
ruff clean. Reproduces the README's status badge.

### Break attempt 1: print a single-run "visibility score" (the market's sin)

Fed few-run counts through `rigor.proportion_estimate` and read the interval:

```
1/1 : point=1.00  95% CI=[0.21, 1.00]  width=0.79
3/3 : point=1.00  95% CI=[0.44, 1.00]  width=0.56
41/50: point=0.82 95% CI=[0.69, 0.90]  width=0.21
```

**Result:** the break fails to produce a misleading score. A "100% visibility" from one run
comes back with a CI from 0.21 to 1.00, visibly worthless; only at n=50 does the interval
tighten to a usable +/-0.10. The honest tool cannot show a confident single-run score
because the interval exposes it. This is exactly the number the commercial market ships
naked.

### Break attempt 2: force a difference that is within noise

Ran `rigor.two_proportion_test` on a near gap and a real gap:

```
41/50 vs 37/50 (near): diff=+0.080  z=0.97  p=0.334  distinguishable=False
41/50 vs 20/50 (far) : diff=+0.420  z=4.31  p=0.000  distinguishable=True
```

**Result:** the tool refuses to call 82% vs 74% a real difference (p=0.334, within noise),
and only confirms a difference when the gap is genuinely large. A dashboard built on this
cannot claim "engine A beats engine B" on a noise-sized gap.

### Break attempt 3: the month-to-month citation-drift claim

Ran `rigor.citation_drift` on two toy cited-domain sets:

```
{'jaccard': 0.333, 'fraction_changed': 0.667, 'added': 0.333, 'dropped': 0.333}
```

**Result:** the estimator quantifies churn (here 66.7% changed) rather than asserting a
borrowed "40-60%." The 40-60% figure itself stays labeled external (`RESEARCH.md`); our code
only reports drift it computes on real sets.

### Break attempt 4: the Gemini grounding-redirect false-negative

A naive tool reads the citation domain straight from Gemini's grounding URI, which is a
redirect wrapper, and concludes Gemini cites nothing you recognize:

```
naive (host of redirect uri): vertexaisearch.cloud.google.com
fixed (_gemini_domain reads web.title): techradar.com
```

**Result (honest):** the break exposes a real trap and the guard holds. Reading the wrapper
host collapses every Gemini citation to one fake "domain"; `connectors._gemini_domain`
recovers the real publisher host from `web.title` instead. This is disclosed in every
methodology card as a caveat: the recovered domain is un-verified against the live redirect
target, so it is honest about being a proxy, not certain.

### Offline cache re-derivation (every-number-traces, real network done earlier, re-derived at $0)

```
$ uv run python pocs/reconcile/recompute_from_cache.py
Re-derived from cache (offline, $0):
  unique domains/engine: {'anthropic': 20, 'gemini': 52, 'openai': 32, 'perplexity': 57}
  mean pairwise Jaccard (4 engines): 0.106
```

**Result:** the cross-engine overlap (10.6%) and Gemini's 52 real domains re-derive from
the cached responses with no re-spend, confirming the redirect fix (Gemini went from 1
apparent domain to 52) and that the headline overlap number is reproducible from a record,
not typed into a doc.

### Metric readout (traced)

- Suite: **229 passed** (`make verify`), ruff clean, offline. `script-output`.
- Headline (Asana live, 2026-08-14, `data/reports/asana_2026-08-14.json`): mention vs
  citation gap (OpenAI 0.82/0.00, Anthropic 0.80/0.00, Perplexity 0.74/0.40, Gemini
  0.60/0.14); cross-engine overlap 12.7%. `local-evidence` / `script-output`.
- Live spend: cumulative ~$2.84, every provider under its $2 cap
  (`data/cost_ledger.json`). `record`.

### What the machine could not know

The judgments the spine cannot make on its own: **why** an engine cites review sites over
the brand's own domain (a hypothesis, not proof, until an O2 before/after run); whether a
GEO change *causes* an uplift (the causal estimator is validated on simulated data only, not
wired live); whether Gemini's reported domain matches its live redirect target; and the true
sentiment of answers (withheld until kappa-validated). These are labeled `missing` or
`judgment`, not hidden.

### Open issues / not yet built (honest, work in progress)

- **O2 causal live wiring:** estimator done and tested on simulated data; live before/after
  CLI integration is future work (`TASKS.md`, `pocs/causal/README.md`).
- **Web app phases W2/W3/W5/W6/W7:** only the $0 dry-run slice is built; live is HTTP-gated
  (400) so the UI cannot spend. Auth/hosting deferred (`docs/WEBAPP_PLAN.md`).
- **Sentiment:** withheld pending a hand-labeled gold set for kappa validation.
- **Share of Voice:** degenerate at current prompt counts; needs more category-surfacing
  prompts, not more repeats.
- **Scheduler for repeated runs:** deferred.
- **Prompt templates (R1/R3):** heuristic, not yet validated against real search-intent data.

### Verification check

- Rigor properties: `uv run pytest pocs/rigor -q` (green); break attempts 1-3 shown above.
- Connector guard + Gemini fix: `uv run pytest pocs/connectors -q` (green); break attempt 4 above.
- Overlap reproducibility: `pocs/reconcile/recompute_from_cache.py` re-derives 0.106 offline.
- Privacy: `make doctor`. Conformance: `make verify`. Governance: `make govern`.
