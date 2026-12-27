# Jyotisha Analysis & Validation Methods

Reference manual for deterministic chart calculations, classical Parashari/Jaimini rules, and validation checks. Use `scripts/jyotish_calc.py` to execute these formulas programmatically rather than doing mental arithmetic.

---

## 1. Core Mathematical Conventions

### Longitude Normalization & Indexing
- **Normalization**: `lon = longitude % 360.0` (always in `[0, 360)`). Always use **unrounded** longitudes for boundary checks.
- **Sign (Rashi) Index** (`0–11`): `floor(lon / 30)` where `0 = Aries (Mesha)` through `11 = Pisces (Meena)`.
- **Degree in Sign**: `lon % 30`.
- **Nakshatra Index** (`0–26`): `floor(lon / (360 / 27))` (`13°20′` per nakshatra).
- **Pada** (`1–4`): `floor((lon % (360 / 27)) / (360 / 108)) + 1` (`3°20′` per pada).
- **Whole-Sign House** (`1–12`): `((planet_sign - ascendant_sign + 12) % 12) + 1`.

### The 12 Rashis (Signs)

| # | Sanskrit | English | Modality | Element | Ruler |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | Mesha | Aries | Movable (Chara) | Fire | Mars |
| 2 | Vrishabha | Taurus | Fixed (Sthira) | Earth | Venus |
| 3 | Mithuna | Gemini | Dual (Dwiswabhava) | Air | Mercury |
| 4 | Karka | Cancer | Movable (Chara) | Water | Moon |
| 5 | Simha | Leo | Fixed (Sthira) | Fire | Sun |
| 6 | Kanya | Virgo | Dual (Dwiswabhava) | Earth | Mercury |
| 7 | Tula | Libra | Movable (Chara) | Air | Venus |
| 8 | Vrishchika | Scorpio | Fixed (Sthira) | Water | Mars |
| 9 | Dhanu | Sagittarius | Dual (Dwiswabhava) | Fire | Jupiter |
| 10 | Makara | Capricorn | Movable (Chara) | Earth | Saturn |
| 11 | Kumbha | Aquarius | Fixed (Sthira) | Air | Saturn |
| 12 | Meena | Pisces | Dual (Dwiswabhava) | Water | Jupiter |

### Planetary Dignities (Parashari)

| Planet | Own Sign(s) | Exaltation (Deepest) | Debilitation (Deepest) | Moolatrikona |
| :--- | :--- | :--- | :--- | :--- |
| **Sun** | Leo | Aries (`10°`) | Libra (`10°`) | Leo (`0°–20°`) |
| **Moon** | Cancer | Taurus (`3°`) | Scorpio (`3°`) | Taurus (`3°–30°`) |
| **Mars** | Aries, Scorpio | Capricorn (`28°`) | Cancer (`28°`) | Aries (`0°–12°`) |
| **Mercury** | Gemini, Virgo | Virgo (`15°`) | Pisces (`15°`) | Virgo (`15°–20°`) |
| **Jupiter** | Sagittarius, Pisces | Cancer (`5°`) | Capricorn (`5°`) | Sagittarius (`0°–10°`) |
| **Venus** | Taurus, Libra | Pisces (`27°`) | Virgo (`27°`) | Libra (`0°–15°`) |
| **Saturn** | Capricorn, Aquarius | Libra (`20°`) | Aries (`20°`) | Aquarius (`0°–20°`) |

*Note: Rahu and Ketu exaltation/debilitation signs vary across classical traditions (e.g., Taurus/Scorpio vs. Gemini/Sagittarius). Always declare the tradition if citing nodal dignity.*

---

## 2. Divisional Charts (Vargas)

Never infer higher divisional charts from D1 alone; compute them from unrounded sidereal longitudes and declare the mapping variant when traditions differ.

| Varga | Divisions / Sign | Primary Domain | Standard Parashari Mapping Rule |
| :--- | :--- | :--- | :--- |
| **D1 (Rashi)** | 1 (`30°`) | Overall life, body, baseline promise | Sidereal sign |
| **D2 (Hora)** | 2 (`15°`) | Wealth, resources | Odd signs: `0–15°` Leo, `15–30°` Cancer; Even signs: `0–15°` Cancer, `15–30°` Leo |
| **D3 (Drekkana)** | 3 (`10°`) | Siblings, courage, initiative | 1st: same sign; 2nd: 5th from sign; 3rd: 9th from sign |
| **D4 (Chaturthamsha)** | 4 (`7°30′`) | Property, residence, fortune | 1st: same; 2nd: 4th; 3rd: 7th; 4th: 10th from sign |
| **D7 (Saptamsha)** | 7 (`4°17′08.6″`) | Children, creative progeny | Odd signs: start from same sign; Even signs: start from 7th from sign |
| **D9 (Navamsha)** | 9 (`3°20′`) | Marriage, dharma, inner strength | Movable: same sign; Fixed: 9th from sign; Dual: 5th from sign (equivalent to continuous Aries start from `0°` Aries) |
| **D10 (Dashamsha)** | 10 (`3°`) | Career, public standing, karma | Odd signs: start from same sign; Even signs: start from 9th from sign |
| **D12 (Dwadashamsha)** | 12 (`2°30′`) | Parents, lineage | Start from same sign, count sequentially |

*Note: D60 (Shashtiamsha) and alternative Hora/Drekkana schemes (e.g., Jagannatha, Parivritti) require high-accuracy birth times and explicit tradition disclosure.*

---

## 3. Vimshottari Dasha Calculation

### Nakshatra Lord Cycle (120-Year Total)

| Order | Lord | Years | Nakshatras (1-indexed) |
| :-: | :--- | :-: | :--- |
| 1 | Ketu | 7 | 1 Ashwini, 10 Magha, 19 Mula |
| 2 | Venus | 20 | 2 Bharani, 11 Purva Phalguni, 20 Purva Ashadha |
| 3 | Sun | 6 | 3 Krittika, 12 Uttara Phalguni, 21 Uttara Ashadha |
| 4 | Moon | 10 | 4 Rohini, 13 Hasta, 22 Shravana |
| 5 | Mars | 7 | 5 Mrigashira, 14 Chitra, 23 Dhanishta |
| 6 | Rahu | 18 | 6 Ardra, 15 Swati, 24 Shatabhisha |
| 7 | Jupiter | 16 | 7 Punarvasu, 16 Vishakha, 25 Purva Bhadrapada |
| 8 | Saturn | 19 | 8 Pushya, 17 Anuradha, 26 Uttara Bhadrapada |
| 9 | Mercury | 17 | 9 Ashlesha, 18 Jyeshtha, 27 Revati |

### Formulas
- **Remaining fraction at birth**: `rem_frac = 1 - ((moon_lon % (360 / 27)) / (360 / 27))`
- **Initial Mahadasha balance**: `balance_years = rem_frac * lord_years`
- **Antardasha (Bhukti) duration**: `ad_years = (md_years * ad_lord_years) / 120`
- **Pratyantardasha duration**: `pd_years = (ad_years * pd_lord_years) / 120`
- **Year-length convention**: Always declare whether dates are converted using **365.2425 days** (Gregorian solar mean, default), **365.25 days** (Julian), or **360 days** (Savana year). Validate period boundaries against a known reference implementation when high precision matters.

---

## 4. Aspects (Drishti) — Keep Schools Separate

### Parashari Graha Drishti (Planetary Aspects)
- **All planets**: full aspect on the **7th** house/sign from their position.
- **Mars**: special full aspects on the **4th** and **8th**.
- **Jupiter**: special full aspects on the **5th** and **9th**.
- **Saturn**: special full aspects on the **3rd** and **10th**.
- **Rahu / Ketu**: disputed across traditions (some apply 5th/7th/9th; others omit nodal aspects). Always disclose the convention used.

### Jaimini Rashi Drishti (Sign Aspects — Do Not Mix with Parashari)
- **Movable signs** aspect all **Fixed** signs except the adjacent one.
- **Fixed signs** aspect all **Movable** signs except the adjacent one.
- **Dual signs** aspect all other **Dual** signs.

---

## 5. Interpretation Order & Verification Rules

1. **Foundation**: Assess Lagna, Lagna lord (strength, house, dignity, aspects), and Sun/Moon vitality.
2. **Moon & Nakshatra**: Evaluate Chandra Lagna, lunar phase (Paksha Bala), and Moon's nakshatra lord.
3. **Topic Analysis**: Examine the relevant house, its lord, planets occupying/aspecting it, and the natural significator (Karaka).
4. **Modifiers**: Check functional benefic/malefic status for the specific Lagna, dignity, Vargottama (same sign in D1 and D9), combustion (disclose Surya Siddhanta vs. BPHS orbs), retrogression, and planetary war (Graha Yuddha).
5. **Yogas**: Verify exact classical conditions and cancellation (Bhanga) rules against a named edition. Do not label every conjunction a yoga.
6. **Strength Systems**: Compute Shadbala and Ashtakavarga only with a verified implementation—never fabricate point totals.
7. **Timing Hierarchy**: Confirm natal promise first, then Mahadasha/Antardasha activation, then transit (Gochara) overlays from both Lagna and Moon.
8. **Balanced Synthesis**: Present contrary and mitigating indicators alongside supportive ones. Avoid unsubstantiated numerical probabilities.

---

## 6. Reference Validation Test Cases

All test cases below are automated in `tests/test_jyotish_calc.py`:

| Input | Expected Output |
| :--- | :--- |
| Longitude `0°` | Aries, Ashwini Pada 1, D9 Aries |
| Longitude `30°` | Taurus, Krittika Pada 2, D9 Capricorn |
| Ascendant Pisces (`330°–360°`), Planet Aries (`0°–30°`) | Whole-sign House 2 |
| Moon halfway through Ashwini (`6°40′`) | Ketu balance = `3.5` convention-years |
| Missing birth time | No reliable Lagna or time-sensitive vargas; report limitations explicitly |
| Conflicting source rules | Identify both editions/traditions; do not silently merge them |
