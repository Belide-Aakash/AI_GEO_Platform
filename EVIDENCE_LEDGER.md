# EVIDENCE_LEDGER.md: verified vs inferred, and where every number comes from

The attestation's evidence base for the attested spine (prompt-set -> measure ->
reconcile). Two parts: (1) a boundary table labeling every field the pipeline emits, and
(2) an every-number-traces ledger naming the script and the record behind each figure. The
rule (from `recipes/_shared.md`): a number without a record is labeled a judgment or is not
shown.

**Provenance labels:** `record` · `script-output` · `external-source` · `model-inference` ·
`local-evidence` · `judgment` · `missing`.

**Snapshot + reproducibility note.** The headline numbers come from one real live run,
Asana, 2026-08-14, 10 prompts x 5 repeats x 4 engines. Its artifacts
(`data/reports/asana_2026-08-14.json`, `data/geo.sqlite`, `data/cache/`,
`data/cost_ledger.json`) live under gitignored `data/` (see `DATA_CONTRACT.md`): they are
`local-evidence`, reproducible offline via `pocs/reconcile/recompute_from_cache.py` and
`make report`, not committed. Rates are for one brand in one locale (us); a different brand
or locale yields different numbers.

---

## 1. Boundary table (what the pipeline emits)

| Field the pipeline emits | Label | Traces to |
|---|---|---|
| prompt set + intent labels | `script-output` (templates are `judgment`) | `pocs/onboarding/onboarding.py::build_prompt_set` |
| `skew` (branded ratio, ok) | `script-output` | `onboarding.py::skew_check` |
| `mention` rate + Wilson CI | `script-output` over `model-inference` | `metrics.py::mention_estimate` + `rigor.wilson_interval` |
| `citation` rate + Wilson CI | `script-output` over `record` | `metrics.py::citation_estimate` over fact-store rows |
| `share_of_voice` + bootstrap CI | `script-output` | `metrics.py::share_of_voice` + `rigor.share_of_voice_ci` |
| `position` (rank, offset) | `script-output` | `metrics.py::position_summary` |
| engine `distinguishable` verdict | `script-output` | `rigor.two_proportion_test` |
| raw engine answers / cited URLs | `model-inference` (`record` once stored) | `connectors.*` -> `data/geo.sqlite`, `data/cache/` |
| `mean_pairwise_jaccard`, per-engine domains | `script-output` | `reconcile.overlap_report` / `recompute_from_cache.py` |
| `ecosystem_profile`, `divergence` | `script-output` | `reconcile.reconcile` |
| methodology card + caveats | `script-output` (disclosure) | `reconcile.py` (Gemini-proxy, redirect, locale, single-run) |
| `spend` per provider | `record` | `budget.py::CostLedger` -> `data/cost_ledger.json` |
| findings / recommendations | `judgment` (directional hypothesis) | `insights.generate_findings` / `generate_recommendations` |
| sentiment | `missing` | withheld: no gold-set kappa >= 0.6 yet (`metrics.sentiment_kappa_report`) |
| causal uplift (before/after) | `missing` live | `pocs/causal` validated on simulated data only; not wired live |
| dry-run report | `script-output` labeled `SYNTHETIC` | `pipeline._synthetic_runs` (deterministic, $0, not a measurement) |

## 2. Every-number-traces ledger

Each figure the deliverables may cite, with its script + record. Numbers are from the
2026-08-14 Asana live run unless noted.

**Coverage / measurement (Asana, us locale, n=50 runs/engine):**
- **Mention vs citation, the headline finding.** OpenAI mention **0.82** (CI 0.69-0.90) /
  citation **0.00** (CI 0.00-0.07); Anthropic **0.80** / **0.00**; Perplexity **0.74** /
  **0.40**; Gemini **0.60** / **0.14**. Source: `data/reports/asana_2026-08-14.json`
  `per_engine_metrics` (lines 7-124); `script-output` over `record`. OpenAI and Anthropic
  recommend Asana ~80% of the time but never cite `asana.com` (they link third-party review
  sites); Perplexity and Gemini do link it.
- **Cross-engine cited-domain overlap = 12.7%** (`mean_pairwise_jaccard`
  0.12724613775566476, 4 engines). Source: same JSON line 229; `script-output`.
- **Cross-engine overlap = 10.6%** (the earlier O3 reconcile-only run) re-derived offline
  at $0: `pocs/reconcile/recompute_from_cache.py` prints `mean pairwise Jaccard = 0.106`
  from `data/cache/`. `script-output` / `local-evidence`.
- **Per-engine unique cited domains:** anthropic 23, gemini 94, openai 23, perplexity 81
  (JSON lines 239-244, full run); cache recompute gives anthropic 20 / gemini 52 / openai
  32 / perplexity 57. `script-output`.

**Spend (real metered cost, the record is the ledger):**
- **Cumulative live spend ~= $2.84** across all runs: openai $1.411891, anthropic
  $1.030239, perplexity $0.301286, gemini $0.100305. Source: `data/cost_ledger.json`
  (verbatim); `record`. Every provider is under its **$2.00** cap.
- **The Asana run cost ~= $2.55**; **the O3 reconcile run cost ~= $0.23**. Source:
  `ANALYSIS_REPORT.md`, `docs/OBSERVATIONS_AND_ANALYSIS.md`; `local-evidence`.

**Config / thresholds (developer-set, in source):**
- Budget cap **$2.00 / provider**, `pocs/connectors/budget.py` (`BUDGET_USD_PER_PROVIDER`).
- Branded-skew ceiling **0.30**, intent mix **80/10/10**, `pocs/onboarding/onboarding.py`.
- Sentiment trust threshold **kappa >= 0.6**, `pocs/metrics/metrics.py::sentiment_kappa_report`.
- Two-proportion test **alpha 0.05**, Wilson/bootstrap **confidence 0.95**, `pocs/rigor/rigor.py`.
- Live models: `gpt-4o-mini`, `sonar`, `gemini-2.5-flash`, `claude-haiku-4-5`
  (`app/pipeline.py`; confirmed in the report's methodology card, JSON lines 212-217).

**Suite / conformance (reproducible now):**
- **229 tests pass, ruff clean**, fully offline. Reproduce: `make verify`. `script-output`.
- Cross-engine overlap re-derivable offline: `recompute_from_cache.py`. `script-output`.

**External, not our measurement (labeled as such):**
- **40-60% monthly citation drift** is an industry finding cited from the literature, not
  measured here. `external-source` (`RESEARCH.md`). Our `rigor.citation_drift` computes the
  same statistic on whatever two sets you give it.
- **~28 GEO tools report no statistical confidence** is a competitor survey, `COMPETITIVE_LANDSCAPE.md`. `external-source`.

**Do NOT present as measured:**
- **Sentiment** of any engine's answers: `missing`, withheld until a gold-set kappa clears 0.6.
- **Causal uplift** from a GEO change: `missing` live; the estimator is validated only on
  simulated known-effect data (`pocs/causal`).
- **Per-engine SoV as a ranking:** degenerate at these prompt counts; reported with its wide
  CI, never as a leaderboard.
- **Any dry-run number** as a real-brand result: it carries the `SYNTHETIC` label.

## 3. Ethics gate: shown passing

**(a) Privacy.** `make doctor` (`scripts/doctor.py`) scans `git ls-files` against the
Layer 2-4 patterns in `DATA_CONTRACT.md` and hard-fails on any tracked `.env`, `secrets/`,
`*.key`, `data/`, `*.sqlite`, or credentials file. Latest run: the only sensitive-pattern
files tracked are `.env.example` and `web/.env.example`, both placeholders. `data/` is
entirely untracked (`git ls-files | grep '^data/'` returns nothing), so the real report,
fact store, cache, and spend ledger are never in history.

**(b) Honesty.** The measurement core mechanically resists the market's failure mode: every
rate is emitted with a confidence interval (`pocs/rigor`), a difference is only claimed when
`two_proportion_test` says `distinguishable`, sentiment is withheld until kappa-validated,
recommendations are labeled directional hypotheses, and dry-run output is labeled synthetic.
The Verified-Data Rules (`recipes/_shared.md`) and this ledger extend that discipline to
every number the deliverables cite. No component prints a rate it cannot back with a record.
