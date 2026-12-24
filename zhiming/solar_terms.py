# -*- coding: utf-8 -*-
"""节气时刻（说明书 6.1 / 6.2）。

数据源：lunar-python 的 JieQiTable。
返回值均为「北京时间（UTC+8）」的 naive datetime。
"""

from datetime import datetime

from lunar_python import Solar

# 十二节（用于月柱）
JIE_NAMES = (
    "立春", "惊蛰", "清明", "立夏", "芒种", "小暑",
    "立秋", "白露", "寒露", "立冬", "大雪", "小寒",
)

# 节 → 月支
JIE_TO_BRANCH = {
    "立春": "寅", "惊蛰": "卯", "清明": "辰", "立夏": "巳",
    "芒种": "午", "小暑": "未", "立秋": "申", "白露": "酉",
    "寒露": "戌", "立冬": "亥", "大雪": "子", "小寒": "丑",
}


def jie_terms(year: int) -> list[tuple[datetime, str]]:
    """返回 year 前后一年的全部十二节时刻，[(北京时间, 节名)] 升序。"""
    table: dict[datetime, str] = {}
    for y in (year - 1, year, year + 1):
        lunar = Solar.fromYmd(y, 6, 1).getLunar()
        for name, solar in lunar.getJieQiTable().items():
            if name in JIE_TO_BRANCH:
                dt = datetime.strptime(solar.toYmdHms(), "%Y-%m-%d %H:%M:%S")
                table[dt] = name
    return sorted(table.items())
