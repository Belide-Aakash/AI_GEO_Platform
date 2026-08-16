#!/usr/bin/env python3
"""govern: governance conformance gate. Verify the recipe/card pairs are well-formed:
each recipe has its nine required sections, each card has its required parts and >= 4
failure modes including drift and contract-violation, and every recipe has a card (and
vice versa).

Run: `make govern` (or `uv run python scripts/govern.py`). Offline, $0.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RECIPES = Path(__file__).resolve().parent.parent / "recipes"

# The nine required recipe sections (INFO7375 rubric wording), matched loosely by keyword.
RECIPE_SECTIONS = [
    "executive summary",
    "required reads",
    "phase gates",
    "primary stored tools",
    "workflow",
    "output contract",
    "verification checks",
    "logging rules",
    "stop conditions",
]
CARD_PARTS = [
    "purpose",
    "what it can verify",
    "what it cannot verify",
    "dependencies",
    "what it produces",
    "failure modes",
]


def check_recipe(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8").lower()
    return [f"{path.name}: missing section '{s}'" for s in RECIPE_SECTIONS if s not in text]


def check_card(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8").lower()
    errs = [f"{path.name}: missing part '{p}'" for p in CARD_PARTS if p not in text]
    # >= 4 numbered failure modes.
    modes = re.findall(r"^\s*\d+\.\s", text, flags=re.MULTILINE)
    if len(modes) < 4:
        errs.append(f"{path.name}: only {len(modes)} failure modes (need >= 4)")
    if "drift" not in text:
        errs.append(f"{path.name}: no 'drift' failure mode")
    if "contract-violation" not in text and "contract violation" not in text:
        errs.append(f"{path.name}: no 'contract-violation' failure mode")
    return errs


def main() -> int:
    if not RECIPES.is_dir():
        print("govern: FAIL - no recipes/ directory")
        return 1
    if not (RECIPES / "_shared.md").exists():
        print("govern: FAIL - recipes/_shared.md missing")
        return 1

    recipes = sorted(
        p for p in RECIPES.glob("*.md")
        if not p.name.startswith("_") and not p.name.endswith(".card.md")
    )
    errs: list[str] = []
    if not recipes:
        return _fail("no recipe files found")

    for r in recipes:
        card = r.with_suffix(".card.md")
        if not card.exists():
            errs.append(f"{r.name}: no paired card ({card.name})")
            continue
        errs += check_recipe(r)
        errs += check_card(card)

    # Orphan cards (card without a recipe).
    for c in RECIPES.glob("*.card.md"):
        if not c.with_name(c.name.replace(".card.md", ".md")).exists():
            errs.append(f"{c.name}: card without a recipe")

    if errs:
        print(f"govern: FAIL - {len(errs)} issue(s):")
        for e in errs:
            print(f"  - {e}")
        return 1

    print(f"govern: OK - {len(recipes)} recipe/card pairs well-formed.")
    return 0


def _fail(msg: str) -> int:
    print(f"govern: FAIL - {msg}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
