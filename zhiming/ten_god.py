# -*- coding: utf-8 -*-
"""十神判定（说明书 5.4 / 4.3）"""

from .constants import (
    STEM_ELEMENT,
    STEM_POLARITY,
    HIDDEN,
    ROLE_NAMES,
)

# 五行相生：木→火→土→金→水→木
_GEN = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
# 五行相克
_OVERCOME = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}


def ten_god(day_stem: str, other_stem: str) -> str:
    """以日干为日主，返回 other_stem 相对日干的十神名。"""
    de = STEM_ELEMENT[day_stem]
    oe = STEM_ELEMENT[other_stem]
    same = STEM_POLARITY[day_stem] == STEM_POLARITY[other_stem]

    if oe == de:
        return "比肩" if same else "劫财"
    if _GEN[de] == oe:
        return "食神" if same else "伤官"
    if _OVERCOME[de] == oe:
        return "偏财" if same else "正财"
    if _OVERCOME[oe] == de:
        return "七杀" if same else "正官"
    if _GEN[oe] == de:
        return "偏印" if same else "正印"
    raise ValueError(f"无法判定十神: {day_stem} -> {other_stem}")


def hidden_with_ten_god(branch: str, day_stem: str) -> list[dict]:
    """返回该地支的藏干及各自十神（按 本气→中气→余气 顺序）。"""
    out = []
    stems = HIDDEN[branch]
    for i, stem in enumerate(stems):
        out.append({
            "stem": stem,
            "role": ROLE_NAMES[i],
            "ten_god": ten_god(day_stem, stem),
        })
    return out
