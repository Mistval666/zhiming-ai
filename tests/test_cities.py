# -*- coding: utf-8 -*-
"""城市 → 时区测试。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from zhiming.cities import KNOWN_CITIES, city_timezone


class TestCities(unittest.TestCase):
    def test_known_cities(self):
        self.assertGreater(len(KNOWN_CITIES), 300)
        for city in ("杭州", "拉萨", "香港", "纽约"):
            self.assertIn(city, KNOWN_CITIES)

    def test_timezone(self):
        self.assertEqual(city_timezone("杭州"), "Asia/Shanghai")
        self.assertEqual(city_timezone("香港"), "Asia/Hong_Kong")
        self.assertEqual(city_timezone("纽约"), "America/New_York")
        self.assertEqual(city_timezone("某个小县城"), "Asia/Shanghai")


if __name__ == "__main__":
    unittest.main(verbosity=2)
