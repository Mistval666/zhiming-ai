# -*- coding: utf-8 -*-
"""知命 AI · 排盘主流程（说明书 6.0）

输入：出生地当地民用时间 + 时区
输出：说明书第 10 章的 JSON 结构
"""

from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo

from .constants import HIDDEN, ROLE_NAMES, STEM_ELEMENT
from .ten_god import ten_god, hidden_with_ten_god
from .pillars import (
    year_pillar,
    month_pillar,
    day_pillar_with_boundary,
    hour_pillar,
)
from .solar_terms import jie_terms
from .five_elements import five_elements_scores

RULES_VERSION = "0.3"
SOLAR_TERM_SOURCE = "lunar-python 1.5.0"


def _terms_utc(year: int):
    """把北京时间的节气时刻转换成 UTC naive datetime。"""
    return [(t - timedelta(hours=8), name) for t, name in jie_terms(year)]


def compute_solar(
    local_dt: datetime,
    tz_name: str = "Asia/Shanghai",
    city: str = "",
    time_known: bool = True,
) -> dict:
    """公历出生信息排盘。

    local_dt: 出生地当地民用时间（naive）
    time_known: 若为 False，则不生成时柱（说明书 R24）
    """
    tz = ZoneInfo(tz_name)
    birth_utc = local_dt.replace(tzinfo=tz).astimezone(timezone.utc).replace(tzinfo=None)

    terms = _terms_utc(local_dt.year)

    # 年柱 / 月柱：与节气比较，统一在 UTC 下进行
    yp = year_pillar(birth_utc, terms)
    mp = month_pillar(birth_utc, yp, terms)

    # 日柱：当地民用日期 + 23:00 换日
    dp = day_pillar_with_boundary(local_dt)
    day_stem = dp[0]

    # 时柱：缺失时间则为 None
    hp = hour_pillar(local_dt) if time_known else None

    def pillar_dict(p: str):
        stem, branch = p[0], p[1]
        return {
            "stem": stem,
            "branch": branch,
            "hidden": hidden_with_ten_god(branch, day_stem),
        }

    pillars = {
        "year": pillar_dict(yp),
        "month": pillar_dict(mp),
        "day": pillar_dict(dp),
        "hour": pillar_dict(hp) if hp else None,
    }

    fe = five_elements_scores(pillars, method="weighted")

    return {
        "input": {
            "calendar": "solar",
            "birth_local": local_dt.isoformat(timespec="minutes"),
            "city": city,
            "timezone": tz_name,
        },
        "pillars": pillars,
        "five_elements": {
            "weighted": fe["scores"],
            "total": fe["total"],
            "percent": fe["percent"],
        },
        "meta": {
            "rules_version": RULES_VERSION,
            "day_boundary": "23:00",
            "solar_term_source": SOLAR_TERM_SOURCE,
            "coverage": fe["coverage"],
        },
    }


def compute_lunar(
    lunar_year: int,
    lunar_month: int,
    lunar_day: int,
    hour: int,
    minute: int = 0,
    is_leap: bool = False,
    tz_name: str = "Asia/Shanghai",
    city: str = "",
    time_known: bool = True,
) -> dict:
    """农历输入排盘：先转公历，再走公历流程。"""
    from .lunar import lunar_to_solar

    d = lunar_to_solar(lunar_year, lunar_month, lunar_day, is_leap=is_leap)
    local_dt = datetime(d.year, d.month, d.day, hour, minute)
    result = compute_solar(local_dt, tz_name=tz_name, city=city, time_known=time_known)
    result["input"]["calendar"] = "lunar"
    result["input"]["lunar"] = {
        "year": lunar_year, "month": lunar_month, "day": lunar_day, "is_leap": is_leap,
    }
    return result


def four_pillars_str(result: dict) -> str:
    """把结果拼成 '年 月 日 时' 四柱字符串，缺失时柱用 '未知'。"""
    ps = result["pillars"]
    parts = [
        ps["year"]["stem"] + ps["year"]["branch"],
        ps["month"]["stem"] + ps["month"]["branch"],
        ps["day"]["stem"] + ps["day"]["branch"],
    ]
    if ps.get("hour"):
        parts.append(ps["hour"]["stem"] + ps["hour"]["branch"])
    else:
        parts.append("未知")
    return " ".join(parts)
