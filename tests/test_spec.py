# -*- coding: utf-8 -*-
"""对应《排盘规则说明书》第 11 章测试用例 T01–T06，以及十神/藏干/五行的基础断言。"""

import os
import sys
import unittest
from datetime import date, datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zhiming import (
    compute_solar,
    compute_lunar,
    four_pillars_str,
    ten_god,
    hidden_weights,
    five_elements_scores,
    lunar_to_solar,
)
from zhiming.constants import HIDDEN
from zhiming.solar_terms import jie_terms


class TestPillars(unittest.TestCase):
    def fp(self, dt):
        return four_pillars_str(compute_solar(dt))

    def test_T01_winter_cross_year(self):
        self.assertEqual(self.fp(datetime(2000, 1, 1, 12, 0)), "己卯 丙子 戊午 戊午")

    def test_T02_normal_day(self):
        self.assertEqual(self.fp(datetime(2024, 2, 10, 12, 0)), "甲辰 丙寅 甲辰 庚午")

    def test_T03_23h_day_switch(self):
        self.assertEqual(self.fp(datetime(2024, 2, 10, 23, 30)), "甲辰 丙寅 乙巳 丙子")

    def test_T04_before_lichun(self):
        self.assertEqual(self.fp(datetime(2024, 2, 4, 16, 0)), "癸卯 乙丑 戊戌 庚申")

    def test_T05_after_lichun(self):
        self.assertEqual(self.fp(datetime(2024, 2, 4, 17, 0)), "甲辰 丙寅 戊戌 辛酉")

    def test_T06_lunar_input(self):
        self.assertEqual(lunar_to_solar(1984, 1, 1), date(1984, 2, 2))
        r = compute_lunar(1984, 1, 1, 12, 0)
        self.assertEqual(four_pillars_str(r), "癸亥 乙丑 丙寅 甲午")

    def test_lichun_time_sanity(self):
        # 2024 立春应为 2 月 4 日 16 点多（北京时间）；仅做范围断言，不锁死秒数
        terms = jie_terms(2024)
        lc = [t for t, n in terms if n == "立春" and t.year == 2024][0]
        self.assertEqual((lc.month, lc.day), (2, 4))
        self.assertEqual(lc.hour, 16)


class TestTenGod(unittest.TestCase):
    def test_甲_against_all(self):
        expect = {
            "甲": "比肩", "乙": "劫财", "丙": "食神", "丁": "伤官",
            "戊": "偏财", "己": "正财", "庚": "七杀", "辛": "正官",
            "壬": "偏印", "癸": "正印",
        }
        for other, tg in expect.items():
            self.assertEqual(ten_god("甲", other), tg, f"甲 vs {other}")

    def test_癸_vectors(self):
        self.assertEqual(ten_god("癸", "己"), "七杀")
        self.assertEqual(ten_god("癸", "辛"), "偏印")
        self.assertEqual(ten_god("癸", "癸"), "比肩")

    def test_hidden_order(self):
        self.assertEqual(HIDDEN["寅"], ("甲", "丙", "戊"))
        self.assertEqual(len(HIDDEN), 12)


class TestFiveElements(unittest.TestCase):
    def test_hidden_weights_normalized(self):
        self.assertEqual(hidden_weights("子"), [1.0])
        self.assertAlmostEqual(sum(hidden_weights("丑")), 1.0, places=6)
        self.assertAlmostEqual(hidden_weights("午")[0], 0.6 / 0.9, places=6)

    def test_example_甲甲甲甲_寅寅寅寅(self):
        pillars = {
            "year": {"stem": "甲", "branch": "寅"},
            "month": {"stem": "甲", "branch": "寅"},
            "day": {"stem": "甲", "branch": "寅"},
            "hour": {"stem": "甲", "branch": "寅"},
        }
        r = five_elements_scores(pillars, "weighted")
        self.assertAlmostEqual(r["scores"]["木"], 6.4, places=6)
        self.assertAlmostEqual(r["scores"]["火"], 1.2, places=6)
        self.assertAlmostEqual(r["scores"]["土"], 0.4, places=6)
        self.assertAlmostEqual(r["total"], 8.0)

    def test_missing_hour(self):
        r = compute_solar(datetime(2024, 2, 10, 12, 0), time_known=False)
        self.assertIsNone(r["pillars"]["hour"])
        self.assertEqual(r["meta"]["coverage"], 3)
        self.assertAlmostEqual(r["five_elements"]["total"], 6.0)


class TestLunar(unittest.TestCase):
    def test_leap_month(self):
        self.assertEqual(lunar_to_solar(2020, 4, 1, is_leap=True), date(2020, 5, 23))
        self.assertEqual(lunar_to_solar(2020, 4, 1), date(2020, 4, 23))

    def test_invalid_leap_month(self):
        with self.assertRaises(ValueError):
            lunar_to_solar(1984, 4, 1, is_leap=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
