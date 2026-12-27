# Vedic Astrology (Jyotisha) Agent Skill

A portable, research-grade AI agent skill for **Claude Code**, **OpenAI Codex**, and **Gemini CLI** that calculates, validates, and interprets traditional Indian astrology (Jyotisha) with strict astronomical provenance, zero-dependency deterministic math, and edition-verified classical references.

## Why This Skill?

LLMs routinely hallucinate planetary longitudes, nakshatra padas, divisional charts, Vimshottari dasha dates, and classical Sanskrit verse citations. This skill enforces:

- **Astronomical honesty**: Requires verified ephemeris data (e.g., Swiss Ephemeris) or user-supplied sidereal longitudes—never LLM-guessed charts.
- **Deterministic calculations**: Bundles `scripts/jyotish_calc.py` (pure Python 3.9+, zero external dependencies) to compute Rashis, Nakshatras/Padas, Whole-Sign Houses, Parashari Vargas (D1–D12), Dignities, Parashari & Jaimini Aspects, and Vimshottari Mahadasha/Antardasha schedules.
- **School separation**: Keeps Parashari, Jaimini, KP, Tajika, Nadi, Prashna, and Muhurta rules distinct instead of silently blending them.
- **Citation discipline**: Separates verified primary-edition citations from *traditional general knowledge* and respects copyright boundaries.
- **Non-deterministic ethics**: Presents balanced supporting and contrary indicators without fear-based or deterministic medical/financial/legal/longevity claims.

## Repository Structure

```text
vedic-astrology/
├── SKILL.md                           # Core agent instructions, mode routing, and quality gates
├── references/
│   ├── methods.md                     # Rashis, dignities, vargas, Vimshottari, aspects & protocol
│   └── library.md                     # Structured classical & modern bibliography + citation rules
├── scripts/
│   ├── jyotish_calc.py                # Zero-dependency deterministic Jyotisha calculator CLI
│   └── validate_skill.py              # Skill frontmatter, link, and fixture validator
├── tests/
│   └── test_jyotish_calc.py           # Unit tests covering boundary & reference validation cases
├── examples/
│   └── sample_chart.json              # Sample sidereal longitude fixture for CLI testing
├── .github/
│   ├── workflows/
│   │   ├── ci.yml                     # Matrix tests (Py 3.9–3.13), lint, coverage & CI stats
│   │   ├── release.yml                # Automated skill ZIP packaging & GitHub Releases
│   │   └── link-check.yml             # Weekly external bibliography URL health check
│   ├── ISSUE_TEMPLATE/                # Bug report & feature request templates
│   └── pull_request_template.md       # PR checklist
├── pyproject.toml                     # Ruff & coverage configuration
├── CONTRIBUTING.md                    # Contributor guidelines
└── LICENSE                            # MIT License
```

## Installation

### Claude Code
```bash
git clone https://github.com/thecoder8890/vedic-astrology.git ~/.claude/skills/vedic-astrology
```
Or copy into a project's `.claude/skills/vedic-astrology/` directory.

### OpenAI Codex
```bash
git clone https://github.com/thecoder8890/vedic-astrology.git ~/.agents/skills/vedic-astrology
```
Or copy into `.agents/skills/vedic-astrology/` inside a project.

### Claude Web
Download the latest `vedic-astrology-skill.zip` from the repository's **Releases** tab (built automatically by [release.yml](.github/workflows/release.yml)) or zip this repository and upload it where custom skill uploads are supported.

## Quickstart: Deterministic Calculator CLI

Run the bundled calculator on verified sidereal longitudes (no `pip install` required, Python 3.9+):

```bash
python3 scripts/jyotish_calc.py examples/sample_chart.json
```

Run the full validation & test suite locally:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/validate_skill.py
```

## CI/CD & Quality Pipelines

Every push and pull request runs automated checks via GitHub Actions, including a native **CI Stats Summary** posted directly to each workflow run:

| Workflow | Trigger | What It Checks |
| :--- | :--- | :--- |
| **[ci.yml](.github/workflows/ci.yml)** | Push / PR to `main` | Python `3.9`–`3.13` test matrix (Ubuntu + macOS), `ruff` lint check, line coverage report, `validate_skill.py`, and Markdown CI stats summary |
| **[release.yml](.github/workflows/release.yml)** | Tag `v*` / Manual | Runs full validation + tests, builds `vedic-astrology-skill.zip`, uploads artifact, and publishes a GitHub Release |
| **[link-check.yml](.github/workflows/link-check.yml)** | Weekly (Sunday) / Manual | Checks external Archive.org and research index links in `references/library.md` |

## Example Prompts

- *"Analyze my sidereal natal chart using Lahiri ayanamsha and show full calculation provenance."*
- *"Compare Parashari and Jaimini career indications from my verified longitudes without mixing rules."*
- *"Research classical definitions and cancellation rules of Gajakesari Yoga with verified edition citations."*
- *"Compute my Vimshottari Mahadasha and Antardasha windows from my Moon longitude and explain 2027 transits as traditional interpretations."*

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines on adding divisional charts, test fixtures, or verified classical references.

## Scope & Disclaimer

- No ephemeris binary or copyrighted books are bundled in this repository.
- Traditional astrological frameworks are presented as cultural and classical systems of interpretation, not scientifically validated predictions or substitutes for medical, legal, or financial advice.

## License

MIT License — see [LICENSE](LICENSE).
