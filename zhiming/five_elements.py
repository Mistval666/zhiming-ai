# -*- coding: utf-8 -*-
"""五行统计（说明书 4.4）"""

from .constants import (
    HIDDEN,
    ROLE_NAMES,
    ROLE_WEIGHTS,
    STEM_ELEMENT,
)

ELEMENTS = ("木", "火", "土", "金", "水")
PILLAR_KEYS = ("year", "month", "day", "hour")


def hidden_weights(branch: str) -> list[float]:
    """该地支各藏干的归一化权重（本 0.6 / 中 0.3 / 余 0.1，逐支归一到 1）。"""
    stems = HIDDEN[branch]
    raw = [ROLE_WEIGHTS[ROLE_NAMES[i]] for i in range(len(stems))]
    total = sum(raw)
    return [w / total for w in raw]


def five_elements_scores(pillars: dict, method: str = "weighted") -> dict:
    """pillars: {"year"/"month"/"day"/"hour": {"stem","branch"} 或 None}

    method:
      weighted —— 天干 1.0；地支藏干按 6:3:1 归一分配（默认，说明书 R15）
      simple   —— 天干 1.0；地支本气 1.0（交叉验证用）
    """
    if method not in ("weighted", "simple"):
        raise ValueError(f"未知统计方法: {method}")

    scores = {e: 0.0 for e in ELEMENTS}
    coverage = 0

    for key in PILLAR_KEYS:
        p = pillars.get(key)
        if not p:
            continue
        coverage += 1
        scores[STEM_ELEMENT[p["stem"]]] += 1.0

        branch = p["branch"]
        if method == "simple":
            scores[STEM_ELEMENT[HIDDEN[branch][0]]] += 1.0
        else:
            for stem, w in zip(HIDDEN[branch], hidden_weights(branch)):
                scores[STEM_ELEMENT[stem]] += w

    total = 2.0 * coverage
    return {
        "scores": {e: round(scores[e], 2) for e in ELEMENTS},
        "total": total,
        "percent": {e: round(scores[e] / total * 100, 2) if total else 0.0 for e in ELEMENTS},
        "coverage": coverage,
    }
