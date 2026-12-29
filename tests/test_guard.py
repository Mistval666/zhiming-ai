# -*- coding: utf-8 -*-
"""守门层与提示词构造的测试（对应《AI工作流.md》第 7、8 章）。"""

import os
import sys
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zhiming import compute_solar
from zhiming.guard import check, enforce
from zhiming.prompt import build_system_prompt, build_messages, DISCLAIMER


class TestPrompt(unittest.TestCase):
    def test_prompt_contains_json_and_constraints(self):
        r = compute_solar(datetime(2024, 2, 10, 12, 0), city="北京")
        prompt = build_system_prompt(r)
        self.assertIn('"stem": "甲"', prompt)
        self.assertIn('"branch": "辰"', prompt)
        self.assertIn("不得自行计算", prompt)
        self.assertIn("仅供文化学习与娱乐参考", prompt)

    def test_messages_structure(self):
        r = compute_solar(datetime(2024, 2, 10, 12, 0))
        msgs = build_messages(r, "帮我看看")
        self.assertEqual(msgs[0]["role"], "system")
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertEqual(msgs[-1]["content"], "帮我看看")

    def test_messages_with_history(self):
        r = compute_solar(datetime(2024, 2, 10, 12, 0))
        history = [
            {"role": "user", "content": "先生"},
            {"role": "assistant", "content": "你好"},
        ]
        msgs = build_messages(r, "继续", history)
        self.assertEqual([m["role"] for m in msgs], ["system", "user", "assistant", "user"])
        self.assertEqual(msgs[-1]["content"], "继续")


class TestGuard(unittest.TestCase):
    def test_clean_text_passes(self):
        txt = "你的四柱是甲辰 丙寅 甲辰 庚午。" + DISCLAIMER
        self.assertEqual(check(txt), [])

    def test_missing_disclaimer_detected_and_fixed(self):
        txt = "你的四柱是甲辰 丙寅 甲辰 庚午。"
        self.assertTrue(check(txt))
        out, _ = enforce(txt)
        self.assertIn(DISCLAIMER, out)

    def test_banned_phrase(self):
        txt = "你注定会发大财。" + DISCLAIMER
        v = check(txt)
        self.assertTrue(any("注定" in x for x in v))

    def test_negated_phrase_not_flagged(self):
        txt = "传统命理里没有「注定」这回事。" + DISCLAIMER
        self.assertEqual(check(txt), [])

    def test_missing_hour_rule(self):
        r = compute_solar(datetime(2024, 2, 10, 12, 0), time_known=False)
        txt = "你的时柱是庚午。" + DISCLAIMER
        v = check(txt, r)
        self.assertTrue(any("时柱" in x for x in v))


if __name__ == "__main__":
    unittest.main(verbosity=2)
