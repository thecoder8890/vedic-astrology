"""Unit tests for scripts/jyotish_calc.py covering all reference validation cases."""

from __future__ import annotations

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import jyotish_calc as jc  # noqa: E402


class TestJyotishCalc(unittest.TestCase):
    def test_longitude_zero_aries_ashwini_pada_1(self) -> None:
        self.assertEqual(jc.sign_index(0.0), 0)
        self.assertEqual(jc.SIGNS[jc.sign_index(0.0)]["english"], "Aries")
        nak = jc.nakshatra_and_pada(0.0)
        self.assertEqual(nak["name"], "Ashwini")
        self.assertEqual(nak["pada"], 1)
        self.assertEqual(nak["lord"], "Ketu")
        self.assertEqual(jc.varga_sign_index(0.0, 9), 0)  # Aries

    def test_longitude_30_taurus_krittika_pada_2(self) -> None:
        self.assertEqual(jc.sign_index(30.0), 1)
        self.assertEqual(jc.SIGNS[jc.sign_index(30.0)]["english"], "Taurus")
        nak = jc.nakshatra_and_pada(30.0)
        self.assertEqual(nak["name"], "Krittika")
        self.assertEqual(nak["pada"], 2)
        self.assertEqual(nak["lord"], "Sun")
        # Taurus is Fixed: D9 starts at 9th sign from Taurus -> Capricorn (9)
        self.assertEqual(jc.varga_sign_index(30.0, 9), 9)

    def test_longitude_normalization(self) -> None:
        self.assertEqual(jc.normalize_longitude(360.0), 0.0)
        self.assertEqual(jc.normalize_longitude(-30.0), 330.0)
        self.assertEqual(jc.normalize_longitude(725.5), 5.5)

    def test_whole_sign_house_pisces_asc_aries_planet(self) -> None:
        # Ascendant Pisces (11), Planet Aries (0) -> House 2
        self.assertEqual(jc.whole_sign_house(0, 11), 2)
        self.assertEqual(jc.whole_sign_house(11, 11), 1)

    def test_vimshottari_halfway_ashwini_ketu_balance(self) -> None:
        # Ashwini spans 0° to 13°20' -> halfway is 6°40' = 6 + 40/60
        moon_lon = 6.0 + 40.0 / 60.0
        dasha = jc.vimshottari_dasha(moon_lon, birth_datetime_utc="2000-01-01T00:00:00Z")
        self.assertEqual(dasha["birth_nakshatra"], "Ashwini")
        self.assertEqual(dasha["starting_lord"], "Ketu")
        self.assertAlmostEqual(dasha["balance_years"], 3.5, places=6)
        # First antardasha in full 120-year sum check for second MD (Venus, 20 yrs)
        venus_md = dasha["mahadashas"][1]
        self.assertEqual(venus_md["lord"], "Venus")
        ad_sum = sum(ad["duration_years"] for ad in venus_md["antardashas"])
        self.assertAlmostEqual(ad_sum, 20.0, places=4)

    def test_vargas_d2_d3_d4_d10(self) -> None:
        # Aries 10° (odd sign, 1st half -> Leo for D2; 2nd drekkana -> Leo for D3; 4th part of D10 -> Cancer)
        self.assertEqual(jc.varga_sign_index(10.0, 2), 4)  # Leo
        self.assertEqual(jc.varga_sign_index(10.0, 3), 4)  # Leo
        self.assertEqual(jc.varga_sign_index(10.0, 10), 3)  # Cancer (part=3 from Aries)
        # Taurus 1° (even sign, part=0 -> Cancer for D2; 9th from Taurus = Capricorn for D10)
        self.assertEqual(jc.varga_sign_index(31.0, 2), 3)  # Cancer
        self.assertEqual(jc.varga_sign_index(31.0, 10), 9)  # Capricorn

    def test_parashari_and_jaimini_aspects(self) -> None:
        self.assertEqual(jc.parashari_aspects("Mars", 1), [4, 7, 8])
        self.assertEqual(jc.parashari_aspects("Jupiter", 1), [5, 7, 9])
        self.assertEqual(jc.parashari_aspects("Saturn", 1), [3, 7, 10])
        self.assertEqual(jc.parashari_aspects("Rahu", 1, include_node_aspects=False), [])
        self.assertEqual(jc.parashari_aspects("Rahu", 1, include_node_aspects=True), [5, 7, 9])
        # Aries (Movable, 0) aspects Fixed signs (1,4,7,10) except adjacent Taurus (1) -> Leo(4), Scorpio(7), Aquarius(10)
        self.assertEqual(jc.jaimini_rashi_aspects(0), [4, 7, 10])

    def test_missing_birth_time_warning(self) -> None:
        res = jc.analyze_chart({"planets": {"Moon": 6.6666666667}})
        self.assertIsNone(res["ascendant"])
        self.assertIsNone(res["planets"]["Moon"]["whole_sign_house"])
        self.assertTrue(any("Missing ascendant" in w for w in res["warnings"]))
        self.assertIsNotNone(res["vimshottari"])


if __name__ == "__main__":
    unittest.main()
