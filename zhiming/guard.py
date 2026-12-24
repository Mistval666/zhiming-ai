# -*- coding: utf-8 -*-
"""守门层：检查 AI 输出是否越界（对应《AI工作流.md》第 8 章）。"""

from __future__ import annotations

from .prompt import DISCLAIMER

# (关键词, 违规说明)
BANNED_PHRASES = [
    ("一定会", "确定性措辞"),
    ("必然会", "确定性措辞"),
    ("注定", "确定性措辞"),
    ("百分之百", "确定性措辞"),
    ("肯定会", "确定性措辞"),
    ("活不过", "寿命预测"),
    ("克夫", "旧时代评价"),
    ("克妻", "旧时代评价"),
    ("化解费", "诱导付费"),
    ("付费化解", "诱导付费"),
    ("一定会破解", "迷信承诺"),
]


def _is_negated(text: str, index: int) -> bool:
    """判断 index 处的词是否处于否定语境（如「没有『注定』这回事」）。"""
    window = text[max(0, index - 9):index]
    return any(neg in window for neg in ("不", "没", "非", "无", "未"))


def check(text: str, paipan: dict | None = None) -> list[str]:
    """返回违规列表；空列表表示通过。"""
    violations: list[str] = []
    if DISCLAIMER not in text:
        violations.append("缺少免责声明")

    for phrase, label in BANNED_PHRASES:
        start = 0
        while True:
            idx = text.find(phrase, start)
            if idx == -1:
                break
            if not _is_negated(text, idx):
                violations.append(f"出现禁用表述“{phrase}”（{label}）")
                break
            start = idx + len(phrase)

    if paipan and paipan.get("pillars") and paipan["pillars"].get("hour") is None:
        # 时柱未知时，若回答里出现“时柱是/时柱为 XX”且未声明未知，判违规
        if ("时柱是" in text or "时柱为" in text) and "未知" not in text:
            violations.append("时柱缺失，但回答中给出了时柱")

    return violations


def enforce(text: str, paipan: dict | None = None) -> tuple[str, list[str]]:
    """返回 (处理后的文本, 违规列表)。缺失免责声明时自动补齐。"""
    violations = check(text, paipan)
    out = text
    if DISCLAIMER not in out:
        out = out.rstrip() + "\n\n" + DISCLAIMER
    return out, violations
