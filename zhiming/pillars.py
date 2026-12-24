# -*- coding: utf-8 -*-
"""四柱计算（说明书第 6 章）"""

from datetime import date, datetime, timedelta

from .constants import STEMS, BRANCHES
from .solar_terms import JIE_TO_BRANCH, jie_terms

# 日柱锚点：2000-01-01 是戊午日，序 54
_DAY_ANCHOR = date(2000, 1, 1)
_DAY_ANCHOR_INDEX = 54

# 月支相对寅的偏移：寅=0 … 丑=11
_MONTH_ORDER = "寅卯辰巳午未申酉戌亥子丑"


def _index_to_pillar(idx: int) -> str:
    idx %= 60
    return STEMS[idx % 10] + BRANCHES[idx % 12]


def day_index(d: date) -> int:
    """日干支序号（0=甲子）。"""
    return (_DAY_ANCHOR_INDEX + (d - _DAY_ANCHOR).days) % 60


def day_pillar(d: date) -> str:
    return _index_to_pillar(day_index(d))


def _lichun(year: int, terms: list[tuple[datetime, str]]) -> datetime:
    for dt, name in terms:
        if name == "立春" and dt.year == year:
            return dt
    raise ValueError(f"未找到 {year} 年立春")


def year_pillar(dt: datetime, terms=None) -> str:
    """dt 为北京时间 naive；按立春换年。"""
    terms = terms or jie_terms(dt.year)
    year = dt.year if dt >= _lichun(dt.year, terms) else dt.year - 1
    return _index_to_pillar((year - 4) % 60)


def month_pillar(dt: datetime, year_pillar_value: str = "", terms=None) -> str:
    """dt 为北京时间 naive；按十二节换月，五虎遁定月干。"""
    terms = terms or jie_terms(dt.year)
    past = [(t, n) for t, n in terms if t <= dt]
    if not past:
        raise ValueError("找不到之前的节")
    _, jie_name = past[-1]
    branch = JIE_TO_BRANCH[jie_name]

    if not year_pillar_value:
        year_pillar_value = year_pillar(dt, terms)
    year_stem_idx = STEMS.index(year_pillar_value[0])

    # 五虎遁：寅月天干序号 = (年干序号 % 5) * 2 + 2
    yin_stem_idx = (year_stem_idx % 5) * 2 + 2
    offset = _MONTH_ORDER.index(branch)
    month_stem_idx = (yin_stem_idx + offset) % 10
    return STEMS[month_stem_idx] + branch


def hour_branch_index(local_dt: datetime) -> int:
    """时支序号：子=0 … 亥=11。23:00–00:59 为子时。"""
    return ((local_dt.hour + 1) // 2) % 12


def day_pillar_with_boundary(local_dt: datetime) -> str:
    """23:00 换日后的日柱。"""
    d = local_dt.date() + timedelta(days=1) if local_dt.hour >= 23 else local_dt.date()
    return day_pillar(d)


def hour_pillar(local_dt: datetime) -> str:
    """时柱；时干用已换日后的日干，五鼠遁。"""
    day_p = day_pillar_with_boundary(local_dt)
    day_stem_idx = STEMS.index(day_p[0])
    bi = hour_branch_index(local_dt)
    start = (day_stem_idx % 5) * 2
    stem_idx = (start + bi) % 10
    return STEMS[stem_idx] + BRANCHES[bi]
