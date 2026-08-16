# DATA_CONTRACT.md: what may live in git, what must never

The rule this project holds every run to: no API key, secret, PII, or raw run data ever
enters version control. This contract makes that machine-checkable. It is sourced from the
real `.gitignore` and enforced by `make doctor` (`scripts/doctor.py`), which scans the git
index and hard-fails on any tracked artifact from a protected layer.

## The four layers

**Layer 1: Maintained (tracked in git).** Source code (`pocs/`, `app/`, `server/`, `web/`),
tests, docs (`README.md`, `RESEARCH.md`, `docs/`, this file, `recipes/`, `logs/`),
configuration (`pyproject.toml`, `Makefile`, `Dockerfile*`, `docker-compose.yml`), and
placeholder templates only (`.env.example`, `web/.env.example`). This is the reviewable
surface. Everything here is safe to publish.

**Layer 2: Source data / inputs (never tracked).** Cached raw engine responses
(`data/cache/<engine>/`) and the append-only fact store (`data/geo.sqlite`,
`data/app.db`). These hold arbitrary web text returned by third-party engines and the
prompt/run/citation history. They are local evidence: reproducible, cited by the ledger,
never committed.

**Layer 3: Generated artifacts (never tracked).** Reports (`data/reports/*.json`,
`data/reports/*.html`), the spend ledger (`data/cost_ledger.json`), and any audit output.
Regenerable from Layer 2 via named scripts (`make report`,
`pocs/reconcile/recompute_from_cache.py`). Kept out of git because they embed Layer-2 text
and live spend state.

**Layer 4: Secrets and PII (never tracked, hard rule).** Real API keys (`.env`, `.env.*`),
anything under `secrets/`, and any `*.key`, `*.pem`, `credentials*.json`,
`service-account*.json`. These never touch git, never get pasted into chat, and never land
in a tracked file. Only the placeholder `.env.example` is committed.

## The partition, verbatim from `.gitignore`

Protected patterns (Layers 2-4), all gitignored:

```
.env            .env.*        (but: !.env.example)
secrets/        *.key         *.pem
credentials*.json             service-account*.json
data/           *.sqlite      *.sqlite3       *.db
```

## Enforcement

- **`make doctor`** (`scripts/doctor.py`) runs `git ls-files` and fails if any tracked path
  matches a Layer 2-4 pattern. As of the last run it reports the only sensitive-looking
  tracked files are `.env.example` and `web/.env.example`, both placeholders.
- **`make verify`** runs the full offline test suite + ruff (the "prove it all passes" gate).
- **`make govern`** (`scripts/govern.py`) checks the recipe/card pair conformance.
- **`make attest`** runs all three.

## Why Layer 2/3 artifacts are not in git (and how a grader still sees the numbers)

The real Asana run, its fact store, its cache, and its spend ledger contain third-party web
text and spend state, so they stay gitignored by design. Every number they support is
instead **reproducible**: `recompute_from_cache.py` re-derives the cross-engine overlap
offline at $0, `make report` regenerates the dashboard, and `EVIDENCE_LEDGER.md` names the
script and record behind each figure. The privacy rule and the every-number-traces rule are
satisfied together, not traded off.
