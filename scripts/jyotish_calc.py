#!/usr/bin/env python3
"""Deterministic Jyotisha (Vedic Astrology) calculation & validation toolkit.

Zero external dependencies (Python 3.9+ standard library only).
Computes Rashis, Nakshatras/Padas, Whole-Sign Houses, Parashari Vargas
(D1, D2, D3, D4, D7, D9, D10, D12), Dignities, Parashari & Jaimini Aspects,
and Vimshottari Dasha/Antardasha timelines from verified sidereal longitudes.

This script does NOT generate ephemeris positions on its own; supply verified
sidereal planetary longitudes (e.g., from Swiss Ephemeris or an astrology
engine) via JSON input.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta
import json
from pathlib import Path
import sys
from typing import Any

SIGNS = [
    {"index": 0, "sanskrit": "Mesha", "english": "Aries", "modality": "Movable", "element": "Fire", "ruler": "Mars"},
    {"index": 1, "sanskrit": "Vrishabha", "english": "Taurus", "modality": "Fixed", "element": "Earth", "ruler": "Venus"},
    {"index": 2, "sanskrit": "Mithuna", "english": "Gemini", "modality": "Dual", "element": "Air", "ruler": "Mercury"},
    {"index": 3, "sanskrit": "Karka", "english": "Cancer", "modality": "Movable", "element": "Water", "ruler": "Moon"},
    {"index": 4, "sanskrit": "Simha", "english": "Leo", "modality": "Fixed", "element": "Fire", "ruler": "Sun"},
    {"index": 5, "sanskrit": "Kanya", "english": "Virgo", "modality": "Dual", "element": "Earth", "ruler": "Mercury"},
    {"index": 6, "sanskrit": "Tula", "english": "Libra", "modality": "Movable", "element": "Air", "ruler": "Venus"},
    {"index": 7, "sanskrit": "Vrishchika", "english": "Scorpio", "modality": "Fixed", "element": "Water", "ruler": "Mars"},
    {"index": 8, "sanskrit": "Dhanu", "english": "Sagittarius", "modality": "Dual", "element": "Fire", "ruler": "Jupiter"},
    {"index": 9, "sanskrit": "Makara", "english": "Capricorn", "modality": "Movable", "element": "Earth", "ruler": "Saturn"},
    {"index": 10, "sanskrit": "Kumbha", "english": "Aquarius", "modality": "Fixed", "element": "Air", "ruler": "Saturn"},
    {"index": 11, "sanskrit": "Meena", "english": "Pisces", "modality": "Dual", "element": "Water", "ruler": "Jupiter"},
]

NAKSHATRAS = [
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni", "Uttara Phalguni",
    "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha",
    "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana", "Dhanishta", "Shatabhisha",
    "Purva Bhadrapada", "Uttara Bhadrapada", "Revati",
]

VIMSHOTTARI_CYCLE = [
    ("Ketu", 7),
    ("Venus", 20),
    ("Sun", 6),
    ("Moon", 10),
    ("Mars", 7),
    ("Rahu", 18),
    ("Jupiter", 16),
    ("Saturn", 19),
    ("Mercury", 17),
]

DIGNITIES: dict[str, dict[str, Any]] = {
    "Sun": {"own": {4}, "exalted": 0, "debilitated": 6, "moolatrikona": (4, 0.0, 20.0)},
    "Moon": {"own": {3}, "exalted": 1, "debilitated": 7, "moolatrikona": (1, 3.0, 30.0)},
    "Mars": {"own": {0, 7}, "exalted": 9, "debilitated": 3, "moolatrikona": (0, 0.0, 12.0)},
    "Mercury": {"own": {2, 5}, "exalted": 5, "debilitated": 11, "moolatrikona": (5, 15.0, 20.0)},
    "Jupiter": {"own": {8, 11}, "exalted": 3, "debilitated": 9, "moolatrikona": (8, 0.0, 10.0)},
    "Venus": {"own": {1, 6}, "exalted": 11, "debilitated": 5, "moolatrikona": (6, 0.0, 15.0)},
    "Saturn": {"own": {9, 10}, "exalted": 6, "debilitated": 0, "moolatrikona": (10, 0.0, 20.0)},
}

PARASHARI_SPECIAL_ASPECTS: dict[str, list[int]] = {
    "Mars": [4, 7, 8],
    "Jupiter": [5, 7, 9],
    "Saturn": [3, 7, 10],
}

SUPPORTED_VARGAS = (1, 2, 3, 4, 7, 9, 10, 12)


def normalize_longitude(longitude: float) -> float:
    """Normalize an ecliptic longitude in degrees to [0.0, 360.0)."""
    norm = float(longitude) % 360.0
    if norm >= 360.0 or abs(norm - 360.0) < 1e-12:
        return 0.0
    return norm


def format_dms(deg: float) -> str:
    """Format decimal degrees as DD°MM'SS\"."""
    total_seconds = round(deg * 3600)
    d, rem = divmod(total_seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{d:02d}°{m:02d}'{s:02d}\""


def sign_index(longitude: float) -> int:
    """Return 0-based Rashi index (0=Aries .. 11=Pisces)."""
    norm = normalize_longitude(longitude)
    return int((norm / 30.0) + 1e-12) % 12


def degree_in_sign(longitude: float) -> float:
    """Return degrees elapsed within the current 30° sign."""
    norm = normalize_longitude(longitude)
    idx = sign_index(norm)
    deg = norm - idx * 30.0
    return 0.0 if deg < 0.0 else deg


def nakshatra_and_pada(longitude: float) -> dict[str, Any]:
    """Compute Nakshatra (1..27), Pada (1..4), and Vimshottari lord."""
    norm = normalize_longitude(longitude)
    pada_total = int((norm * 108.0) / 360.0 + 1e-12) % 108
    nak_idx = pada_total // 4
    pada = (pada_total % 4) + 1
    lord, years = VIMSHOTTARI_CYCLE[nak_idx % 9]
    return {
        "index": nak_idx + 1,
        "name": NAKSHATRAS[nak_idx],
        "pada": pada,
        "lord": lord,
        "lord_years": years,
    }


def whole_sign_house(planet_sign_idx: int, ascendant_sign_idx: int) -> int:
    """Return 1-based whole-sign house number."""
    return ((planet_sign_idx - ascendant_sign_idx + 12) % 12) + 1


def varga_sign_index(longitude: float, division: int) -> int:
    """Compute Parashari divisional chart (Varga) sign index (0..11)."""
    if division not in SUPPORTED_VARGAS:
        raise ValueError(f"Unsupported varga D{division}. Supported: {SUPPORTED_VARGAS}")

    norm = normalize_longitude(longitude)
    s = sign_index(norm)
    deg = degree_in_sign(norm)
    part = min(division - 1, int((deg * division) / 30.0 + 1e-12))

    if division == 1:
        return s
    if division == 2:  # Parashari Hora
        is_odd_sign = (s % 2 == 0)
        if is_odd_sign:
            return 4 if part == 0 else 3  # Leo, Cancer
        return 3 if part == 0 else 4  # Cancer, Leo
    if division == 3:  # Parashari Drekkana
        return (s + part * 4) % 12
    if division == 4:  # Parashari Chaturthamsha
        return (s + part * 3) % 12
    if division == 7:  # Parashari Saptamsha
        start = s if (s % 2 == 0) else (s + 6) % 12
        return (start + part) % 12
    if division == 9:  # Parashari Navamsha
        modality = s % 3  # 0=Movable, 1=Fixed, 2=Dual
        if modality == 0:
            start = s
        elif modality == 1:
            start = (s + 8) % 12
        else:
            start = (s + 4) % 12
        return (start + part) % 12
    if division == 10:  # Parashari Dashamsha
        start = s if (s % 2 == 0) else (s + 8) % 12
        return (start + part) % 12
    if division == 12:  # Parashari Dwadashamsha
        return (s + part) % 12

    raise ValueError(f"Unhandled varga D{division}")


def planet_dignity(planet: str, longitude: float) -> str:
    """Evaluate basic Parashari dignity (Exalted, Debilitated, Moolatrikona, Own Sign, Neutral/Other)."""
    rules = DIGNITIES.get(planet)
    if not rules:
        return "Tradition-dependent (Node)"

    s = sign_index(longitude)
    deg = degree_in_sign(longitude)

    if s == rules["exalted"]:
        mt_sign, mt_lo, mt_hi = rules["moolatrikona"]
        if s == mt_sign and mt_lo <= deg <= mt_hi:
            return "Exalted / Moolatrikona"
        return "Exalted"
    if s == rules["debilitated"]:
        return "Debilitated"

    mt_sign, mt_lo, mt_hi = rules["moolatrikona"]
    if s == mt_sign and mt_lo <= deg <= mt_hi:
        return "Moolatrikona"
    if s in rules["own"]:
        return "Own Sign"
    return "Other (check natural/temporal friendship)"


def parashari_aspects(planet: str, house_num: int, include_node_aspects: bool = False) -> list[int]:
    """Return houses aspected by a planet under Parashari Graha Drishti."""
    if planet in ("Rahu", "Ketu"):
        offsets = [5, 7, 9] if include_node_aspects else []
    else:
        offsets = PARASHARI_SPECIAL_ASPECTS.get(planet, [7])
    return sorted(((house_num - 1 + off - 1) % 12) + 1 for off in offsets)


def jaimini_rashi_aspects(sign_idx: int) -> list[int]:
    """Return 0-based sign indices aspected under Jaimini Rashi Drishti."""
    modality = sign_idx % 3  # 0=Movable, 1=Fixed, 2=Dual
    if modality == 0:
        adjacent = (sign_idx + 1) % 12
        return [i for i in range(12) if i % 3 == 1 and i != adjacent]
    if modality == 1:
        adjacent = (sign_idx - 1) % 12
        return [i for i in range(12) if i % 3 == 0 and i != adjacent]
    return [i for i in range(12) if i % 3 == 2 and i != sign_idx]


def vimshottari_dasha(
    moon_longitude: float,
    birth_datetime_utc: str | None = None,
    year_days: float = 365.2425,
    include_antardasha: bool = True,
) -> dict[str, Any]:
    """Compute Vimshottari Mahadasha (and optional Antardasha) schedule."""
    norm = normalize_longitude(moon_longitude)
    nak_info = nakshatra_and_pada(norm)
    nak_idx = nak_info["index"] - 1
    pos_in_nak = (norm * 27.0 / 360.0) - nak_idx
    pos_in_nak = max(0.0, min(1.0, pos_in_nak))
    rem_frac = 1.0 - pos_in_nak

    start_cycle_idx = nak_idx % 9
    first_lord, first_years = VIMSHOTTARI_CYCLE[start_cycle_idx]
    balance_years = rem_frac * first_years

    birth_dt = (
        datetime.fromisoformat(birth_datetime_utc.replace("Z", "+00:00"))
        if birth_datetime_utc
        else None
    )

    mahadashas: list[dict[str, Any]] = []
    cursor_years = 0.0
    for step in range(9):
        c_idx = (start_cycle_idx + step) % 9
        lord, full_years = VIMSHOTTARI_CYCLE[c_idx]
        duration_years = balance_years if step == 0 else float(full_years)

        entry: dict[str, Any] = {
            "lord": lord,
            "duration_years": round(duration_years, 6),
            "start_offset_years": round(cursor_years, 6),
            "end_offset_years": round(cursor_years + duration_years, 6),
        }

        if birth_dt is not None:
            start_dt = birth_dt + timedelta(days=cursor_years * year_days)
            end_dt = birth_dt + timedelta(days=(cursor_years + duration_years) * year_days)
            entry["start_date"] = start_dt.date().isoformat()
            entry["end_date"] = end_dt.date().isoformat()

        if include_antardasha:
            # For the birth Mahadasha, compute full Antardasha sequence and slice from elapsed point.
            elapsed_in_md = (full_years - balance_years) if step == 0 else 0.0
            ad_list: list[dict[str, Any]] = []
            ad_cursor = 0.0
            for ad_step in range(9):
                ad_idx = (c_idx + ad_step) % 9
                ad_lord, ad_lord_years = VIMSHOTTARI_CYCLE[ad_idx]
                ad_dur = (full_years * ad_lord_years) / 120.0
                ad_end = ad_cursor + ad_dur
                if ad_end > elapsed_in_md + 1e-9:
                    eff_start = max(ad_cursor, elapsed_in_md)
                    eff_dur = ad_end - eff_start
                    rel_start = cursor_years + (eff_start - elapsed_in_md)
                    rel_end = rel_start + eff_dur
                    ad_item: dict[str, Any] = {
                        "lord": ad_lord,
                        "duration_years": round(eff_dur, 6),
                    }
                    if birth_dt is not None:
                        ad_item["start_date"] = (birth_dt + timedelta(days=rel_start * year_days)).date().isoformat()
                        ad_item["end_date"] = (birth_dt + timedelta(days=rel_end * year_days)).date().isoformat()
                    ad_list.append(ad_item)
                ad_cursor = ad_end
            entry["antardashas"] = ad_list

        mahadashas.append(entry)
        cursor_years += duration_years

    return {
        "birth_nakshatra": nak_info["name"],
        "birth_pada": nak_info["pada"],
        "starting_lord": first_lord,
        "balance_years": round(balance_years, 6),
        "year_length_days": year_days,
        "mahadashas": mahadashas,
    }


def analyze_chart(data: dict[str, Any]) -> dict[str, Any]:
    """Analyze a chart payload containing verified sidereal longitudes."""
    asc_lon = data.get("ascendant")
    asc_sign = sign_index(asc_lon) if asc_lon is not None else None
    planets_input: dict[str, Any] = data.get("planets", {})
    include_node_aspects = bool(data.get("include_node_aspects", False))
    year_days = float(data.get("year_length_days", 365.2425))
    birth_utc = data.get("birth_datetime_utc")

    result: dict[str, Any] = {
        "provenance": {
            "source": data.get("source", "user-supplied"),
            "ayanamsha": data.get("ayanamsha", "Lahiri (declared)"),
            "node_convention": data.get("node_convention", "Mean (declared)"),
            "house_system": "Whole Sign",
            "birth_time_available": asc_lon is not None,
        },
        "warnings": [],
        "ascendant": None,
        "planets": {},
        "vimshottari": None,
    }

    if asc_lon is None:
        result["warnings"].append(
            "Missing ascendant/birth time: whole-sign houses and time-sensitive vargas (e.g., D9/D10 Lagna) omitted."
        )
    else:
        asc_norm = normalize_longitude(asc_lon)
        asc_d9 = varga_sign_index(asc_norm, 9)
        asc_d10 = varga_sign_index(asc_norm, 10)
        result["ascendant"] = {
            "longitude": round(asc_norm, 6),
            "sign": SIGNS[asc_sign]["english"],
            "sanskrit_sign": SIGNS[asc_sign]["sanskrit"],
            "degree_in_sign": format_dms(degree_in_sign(asc_norm)),
            "nakshatra": nakshatra_and_pada(asc_norm),
            "vargas": {
                "D1": SIGNS[asc_sign]["english"],
                "D9": SIGNS[asc_d9]["english"],
                "D10": SIGNS[asc_d10]["english"],
            },
            "vargottama": asc_sign == asc_d9,
        }

    for planet_name, raw in planets_input.items():
        if isinstance(raw, dict):
            lon = float(raw["longitude"])
            retrograde = bool(raw.get("retrograde", False))
        else:
            lon = float(raw)
            retrograde = False

        norm = normalize_longitude(lon)
        s_idx = sign_index(norm)
        nak = nakshatra_and_pada(norm)
        vargas = {f"D{d}": SIGNS[varga_sign_index(norm, d)]["english"] for d in SUPPORTED_VARGAS}
        house = whole_sign_house(s_idx, asc_sign) if asc_sign is not None else None

        p_entry: dict[str, Any] = {
            "longitude": round(norm, 6),
            "sign": SIGNS[s_idx]["english"],
            "sanskrit_sign": SIGNS[s_idx]["sanskrit"],
            "degree_in_sign": format_dms(degree_in_sign(norm)),
            "nakshatra": nak,
            "retrograde": retrograde,
            "dignity": planet_dignity(planet_name, norm),
            "vargottama": s_idx == varga_sign_index(norm, 9),
            "vargas": vargas,
            "whole_sign_house": house,
            "parashari_aspects_houses": (
                parashari_aspects(planet_name, house, include_node_aspects) if house is not None else None
            ),
            "jaimini_rashi_aspects": [SIGNS[i]["english"] for i in jaimini_rashi_aspects(s_idx)],
        }
        result["planets"][planet_name] = p_entry

    if "Moon" in result["planets"]:
        moon_lon = result["planets"]["Moon"]["longitude"]
        result["vimshottari"] = vimshottari_dasha(
            moon_longitude=moon_lon,
            birth_datetime_utc=birth_utc,
            year_days=year_days,
            include_antardasha=True,
        )
    else:
        result["warnings"].append("Moon longitude not provided: Vimshottari Dasha not calculated.")

    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Jyotisha chart & Vimshottari Dasha calculator from verified sidereal longitudes."
    )
    parser.add_argument("input_json", type=Path, help="Path to JSON file containing sidereal longitudes.")
    parser.add_argument("--compact", action="store_true", help="Print compact JSON output.")
    args = parser.parse_args(argv)

    data = json.loads(args.input_json.read_text(encoding="utf-8"))
    output = analyze_chart(data)
    print(json.dumps(output, indent=None if args.compact else 2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
