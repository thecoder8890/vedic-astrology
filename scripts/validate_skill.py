#!/usr/bin/env python3
"""Validate SKILL.md structure, internal references, bibliography uniqueness, and sample CLI output."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import jyotish_calc as jc  # noqa: E402


def validate_skill_md() -> list[str]:
    errors: list[str] = []
    skill_path = ROOT / "SKILL.md"
    if not skill_path.exists():
        return ["Missing SKILL.md at repository root."]

    text = skill_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        errors.append("SKILL.md must begin with YAML frontmatter ('---').")
        return errors

    parts = text.split("---\n", 2)
    if len(parts) < 3:
        errors.append("SKILL.md YAML frontmatter is not properly closed.")
        return errors

    fm, body = parts[1], parts[2]
    if not re.search(r"^name:\s*vedic-astrology\s*$", fm, re.MULTILINE):
        errors.append("SKILL.md frontmatter must declare 'name: vedic-astrology'.")
    desc_match = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
    if not desc_match or len(desc_match.group(1).strip()) < 40:
        errors.append("SKILL.md frontmatter must include a descriptive 'description' (>= 40 chars).")

    # Verify all local referenced paths in SKILL.md exist.
    for rel in re.findall(r"`((?:references|scripts|tests|examples)/[A-Za-z0-9_.-]+)`", body):
        if not (ROOT / rel).exists():
            errors.append(f"SKILL.md references missing local file: {rel}")

    return errors


def validate_library_md() -> list[str]:
    errors: list[str] = []
    lib_path = ROOT / "references" / "library.md"
    if not lib_path.exists():
        return ["Missing references/library.md."]

    text = lib_path.read_text(encoding="utf-8")
    urls = re.findall(r"\((https?://[^)]+)\)", text)
    seen: set[str] = set()
    for url in urls:
        if url in seen:
            errors.append(f"Duplicate URL in references/library.md: {url}")
        seen.add(url)

    return errors


def validate_sample_fixture() -> list[str]:
    errors: list[str] = []
    sample_path = ROOT / "examples" / "sample_chart.json"
    if not sample_path.exists():
        return ["Missing examples/sample_chart.json."]

    data = json.loads(sample_path.read_text(encoding="utf-8"))
    out = jc.analyze_chart(data)
    if not out.get("ascendant"):
        errors.append("Sample fixture produced empty ascendant.")
    if len(out.get("planets", {})) < 9:
        errors.append("Sample fixture should include all 9 classical grahas.")
    if not out.get("vimshottari") or len(out["vimshottari"].get("mahadashas", [])) != 9:
        errors.append("Sample fixture did not produce 9 Vimshottari Mahadashas.")
    return errors


def main() -> int:
    errors = []
    errors.extend(validate_skill_md())
    errors.extend(validate_library_md())
    errors.extend(validate_sample_fixture())

    if errors:
        print("Skill validation FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("Skill validation PASSED (SKILL.md, references/library.md, examples/sample_chart.json).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
