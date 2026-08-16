#!/usr/bin/env python3
"""doctor: privacy gate. Scan the git index for anything a protected DATA_CONTRACT layer
forbids (secrets, PII, raw run data). Exit non-zero if any protected artifact is tracked.

Run: `make doctor` (or `uv run python scripts/doctor.py`). Offline, $0.
"""
from __future__ import annotations

import re
import subprocess
import sys

# Layer 2-4 patterns from DATA_CONTRACT.md / .gitignore. A tracked path matching any of
# these (except the explicit placeholder allowlist) is a hard failure.
FORBIDDEN = [
    re.compile(r"(^|/)\.env(\..+)?$"),          # real env files
    re.compile(r"(^|/)secrets/"),               # secrets dir
    re.compile(r"\.key$"),
    re.compile(r"\.pem$"),
    re.compile(r"(^|/)credentials.*\.json$"),
    re.compile(r"(^|/)service-account.*\.json$"),
    re.compile(r"(^|/)data/"),                   # all run artifacts
    re.compile(r"\.sqlite3?$"),
    re.compile(r"\.db$"),
]
# Placeholders that are meant to be tracked.
ALLOW = {".env.example", "web/.env.example"}


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files"], capture_output=True, text=True, check=True
    ).stdout
    return [line for line in out.splitlines() if line]


def main() -> int:
    files = tracked_files()
    violations: list[str] = []
    for path in files:
        if path in ALLOW:
            continue
        if any(pat.search(path) for pat in FORBIDDEN):
            violations.append(path)

    if violations:
        print(f"doctor: FAIL - {len(violations)} protected file(s) tracked in git:")
        for v in violations:
            print(f"  - {v}")
        print("These belong to a gitignored DATA_CONTRACT layer. Remove from the index.")
        return 1

    print(f"doctor: OK - scanned {len(files)} tracked files, 0 secrets/PII/run-data tracked.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
