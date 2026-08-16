# AI_GEO Platform: measuring AI-answer visibility with the uncertainty the market hides

*A portfolio case study. Written for a technical hiring manager, not a grader.*

## The problem

Buyers increasingly ask ChatGPT, Perplexity, Google/Gemini, and Claude instead of typing
into a search box. So brands now need to know: **do the AI engines mention us, and do they
cite our site?** An entire "Generative Engine Optimization" (GEO) industry sprang up to
answer that, and it ships a single "visibility score" per brand. The problem: AI answers are
non-deterministic and the cited web churns 40-60% month to month, yet across ~28 surveyed
tools, **none report a confidence interval, prove causation, or reconcile the fact that each
engine cites a different web.** They sell a point estimate for something that is mostly noise.

## What I built

A local-first platform that measures AI-answer visibility **honestly**: every rate comes
with its uncertainty, differences are only claimed when they are statistically real, and the
method is disclosed in the output itself. It runs as a CLI and as a Dockerized web app
(FastAPI + Next.js + SQLite) that can analyze any brand.

The pipeline is three attested stages:

1. **prompt-set (R1):** turn a brand + category + competitors into an intent-labeled prompt
   set, guarded so it is not stacked with branded questions that would inflate every rate.
2. **measure:** ask all four engines each prompt many times; compute mention / citation /
   share-of-voice / position, each as an `Estimate(point, CI, n)` (Wilson interval, cluster
   bootstrap). Live calls are hard-capped at $2 per provider *before* the network call.
3. **reconcile (O3):** compute how little the engines' cited domains overlap, profile each
   engine's citation ecosystem, and attach a machine-readable methodology card with its
   caveats. No blended single score, ever.

Around that: a difference-in-differences causal estimator (validated on simulated data), an
append-only SQLite fact store, a robots-respecting sandbox-only site auditor, and a dark
Tailwind + D3 dashboard. Built POC-first, each with tests: **229 tests pass offline, ruff
clean.**

## The measurable improvement (one honest number)

On a real live run (Asana vs Monday/Trello/ClickUp, 10 prompts x 5 repeats x 4 engines, 200
API calls, ~$2.55 under the budget cap):

| Engine | Mentions Asana | Cites asana.com |
|---|---:|---:|
| OpenAI | 82% | **0%** (0/50) |
| Anthropic | 80% | **0%** (0/50) |
| Perplexity | 74% | 40% |
| Gemini | 60% | 14% |

**OpenAI and Anthropic recommend Asana in ~80% of answers but never link asana.com** (they
cite third-party review sites); Perplexity and Gemini do. A single blended "visibility score"
erases that. And cross-engine cited-domain overlap was just **12.7%**: the engines cite
largely different webs, so a one-number score is not even measuring one thing. Both figures
are reproducible: `pocs/reconcile/recompute_from_cache.py` re-derives the overlap offline at
$0.

## Verified vs inferred (the professional signal)

- **From records:** the mention/citation rates and their CIs, cross-engine overlap, and
  per-provider spend (the fact store, the response cache, and the cost ledger).
- **Inferred and labeled:** raw engine answers and any sentiment are model output; the
  recovered Gemini domains are a proxy (recovered from `web.title`, un-verified against the
  live redirect); recommendations are directional hypotheses, not proven levers.
- **Not claimed:** sentiment (withheld until a gold-set kappa >= 0.6), causal uplift (the
  estimator is simulation-validated, not wired live yet), and per-engine SoV as a ranking
  (degenerate at these prompt counts). These are named, not hidden.

## Failure modes I designed against

- The naked single-run score: every rate carries its interval, so a "100% from one run"
  shows a CI of [0.21, 1.00] and is visibly worthless.
- The false winner: a two-proportion test refuses to call an 82% vs 74% gap a difference
  (p=0.334, within noise).
- The Gemini redirect false-negative: a naive tool would report "Gemini cites nothing";
  I caught the redirect-wrapper artifact and recover the real domain (1 -> 52 domains).
- Runaway cost: a pre-flight budget guard makes it impossible to exceed $2 per provider.

## A demo you can open

- `make verify` (229 tests + ruff, offline, $0), then `uv run python app/geo.py run --brand
  "Asana" ...` for a $0 synthetic end-to-end run with real confidence intervals.
- `docker compose up --build` brings up the web app at localhost:3000 (dry-run, no keys).
- The rendered dark dashboard from the real Asana run
  (`data/reports/asana_2026-08-14.html`).

Built as an independent research + engineering project for a graduate course on
computational skepticism in AI. Local-only, no cloud deploy. Every number is backed by a
reproduction script; anything not measured is labeled a judgment or "not yet substantiated."
