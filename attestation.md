# attestation.md

Attestation for the attested spine (prompt-set -> measure -> reconcile). Written against
what was actually run on 2026-08-16; evidence in `logs/RUN_LOG.md` and
`EVIDENCE_LEDGER.md`. No verdict sentence: this records what was and was not verified, and a
human signs it. This project is under active development; in-progress work is listed plainly
under "Did not test."

### Tested

- **Every rate carries a confidence interval.** `pocs/rigor` (Wilson interval, cluster
  bootstrap) + `pocs/metrics`; a single-run 1/1 rate returns CI [0.21, 1.00], exposing it as
  worthless (RUN_LOG break attempt 1). `uv run pytest pocs/rigor pocs/metrics -q` green.
- **No fabricated distinguishability.** `rigor.two_proportion_test` returns
  `distinguishable=False` for an 82% vs 74% gap (p=0.334) and `True` only for a real gap
  (RUN_LOG break attempt 2).
- **Budget guard blocks before the network.** `pocs/connectors/budget.py`; the test proves
  no call is made once over the $2/provider cap
  (`test_query_blocked_when_over_budget_never_calls_network`).
- **Gemini redirect artifact caught and fixed.** `connectors._gemini_domain` recovers the
  real publisher host from `web.title` instead of the redirect wrapper (RUN_LOG break attempt
  4); the caveat is disclosed in every methodology card.
- **Cross-engine overlap reproduces from records.** `recompute_from_cache.py` re-derives
  10.6% overlap and Gemini's 52 domains offline at $0 from `data/cache/` (RUN_LOG).
- **Prompt-set skew + intent guards.** `pocs/onboarding` enforces the 30% branded ceiling
  and 80/10/10 mix; the real run shows branded_ratio 0.10, ok=true.
- **Full suite + lint + privacy + governance.** `make verify` -> 229 passed, ruff clean;
  `make doctor` -> only `.env.example` / `web/.env.example` tracked (placeholders), `data/`
  untracked; `make govern` -> 3 recipe/card pairs well-formed.

### Did not test (and not implemented yet)

- **Sentiment.** Withheld: no hand-labeled gold set exists, so the kappa >= 0.6 gate is
  unmet. The judge is injectable and tested with a stub only; no sentiment number is claimed.
- **Causal uplift (O2) live.** The difference-in-differences estimator is validated on
  simulated known-effect data; live before/after CLI wiring is future work. No causal claim
  is made about a real GEO change.
- **A fresh live 4-engine run this session.** The headline metrics come from the 2026-08-14
  Asana run's gitignored artifacts, re-derived offline here, not a new live sweep (that
  would spend real money against the $2 caps).
- **Web app live path (W2/W3/W5/W6/W7).** Only the $0 dry-run slice is built; live is
  HTTP-gated (400). Auth/multi-tenant/hosting deferred.
- **Share of Voice as a ranking.** Degenerate at current prompt counts; reported with its
  wide CI, not as a leaderboard. Not validated as a real SoV.
- **Prompt-template intent fidelity.** Templates are heuristic, not validated against real
  query-log data; treated as a curatable draft.
- **Cross-brand / cross-locale generalization.** All numbers are one brand (Asana), one
  locale (us); the system was not run across brands or locales.
- **Gemini domains vs the live redirect target.** Recovered from `web.title`, un-verified
  against the actual redirect; disclosed as a proxy.

### Broke during testing, findings

- **Break attempt 1 (single-run score): the honest tool cannot produce one.** The CI on few
  runs is so wide the "score" is visibly meaningless; no code fix needed, the interval is the
  guard. The test suite locks it.
- **Break attempt 2 (claim a within-noise difference): refused.** The two-proportion test
  returns `distinguishable=False`; a dashboard built on it cannot assert a false winner.
- **Break attempt 4 (Gemini redirect false-negative): a real trap, guard held.** A naive
  reader collapses all Gemini citations to the wrapper host; `_gemini_domain` recovers the
  real domains (1 -> 52). The honest fix is disclosure: the caveat ships in the methodology
  card, because the recovered domain is a proxy, not verified against the live redirect.
- **Coverage note.** These properties were already enforced by the code; the break attempts
  and this attestation make the guarantees explicit and reproducible, they did not patch
  broken behavior.

---

**Signature (a human signs; the system does not certify its own honesty):**

I have read the above and confirm it reflects what was and was not verified.

Signed: Aakash Belide (belide.a@northeastern.edu)   Date: 2026-08-16
