# Contributing to Vedic Astrology Skill

Thank you for helping improve this skill! Please follow these guidelines to keep the skill accurate, portable, and respectful of classical traditions and copyright.

## Core Principles

1. **Zero external runtime dependencies**: `scripts/jyotish_calc.py` must use only the Python 3.9+ standard library so any agent environment can execute it immediately.
2. **No copyrighted books or translations**: Never commit copyrighted translations or scanned texts. Only add discovery links and verified edition metadata to `references/library.md`.
3. **Keep traditions separate**: Clearly label Parashari, Jaimini, KP, Tajika, or Nadi rules rather than mixing incompatible conventions.
4. **Test every formula**: Any new divisional chart (varga), dasha system, or calculation helper must include deterministic unit tests in `tests/test_jyotish_calc.py`.

## Local Validation Checklist

Before opening a pull request, run:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py
python3 scripts/jyotish_calc.py examples/sample_chart.json > /dev/null
```

If you have `ruff` installed:

```bash
ruff check scripts tests
```
