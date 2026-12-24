# -*- coding: utf-8 -*-
"""农历 → 公历（说明书第 8 章）"""

from datetime import date

from lunar_python import Lunar, LunarYear


def lunar_to_solar(year: int, month: int, day: int, is_leap: bool = False) -> date:
    """农历日期转公历日期。

    is_leap=True 时要求该年确实存在该闰月，否则抛 ValueError（不静默纠正）。
    """
    if is_leap:
        leap = LunarYear.fromYear(year).getLeapMonth()
        if leap != month:
            raise ValueError(f"{year} 年没有闰{month}月（该年闰月: {leap or '无'}）")
        lunar_month = -month
    else:
        lunar_month = month

    try:
        lunar = Lunar.fromYmd(year, lunar_month, day)
        solar = lunar.getSolar()
    except Exception as e:
        raise ValueError(f"无效农历日期: {year}年{'闰' if is_leap else ''}{month}月{day}日") from e

    return date(solar.getYear(), solar.getMonth(), solar.getDay())
