# -*- coding: utf-8 -*-
"""出生城市 → IANA 时区（说明书第 7 章）。"""

from __future__ import annotations

# 中国大陆城市统一使用 Asia/Shanghai（UTC+8）
_CST_CITIES = (
    "北京", "上海", "天津", "重庆", "广州", "深圳", "杭州", "南京", "武汉", "成都",
    "西安", "苏州", "郑州", "长沙", "东莞", "沈阳", "青岛", "合肥", "宁波", "昆明",
    "无锡", "济南", "大连", "福州", "厦门", "哈尔滨", "长春", "石家庄", "太原", "南昌",
    "南宁", "贵阳", "兰州", "西宁", "银川", "乌鲁木齐", "拉萨", "海口", "三亚", "呼和浩特",
)

_TZ_BY_CITY = {
    "香港": "Asia/Hong_Kong",
    "澳门": "Asia/Macau",
    "台北": "Asia/Taipei",
    "高雄": "Asia/Taipei",
    "东京": "Asia/Tokyo",
    "大阪": "Asia/Tokyo",
    "首尔": "Asia/Seoul",
    "新加坡": "Asia/Singapore",
    "曼谷": "Asia/Bangkok",
    "吉隆坡": "Asia/Kuala_Lumpur",
    "雅加达": "Asia/Jakarta",
    "马尼拉": "Asia/Manila",
    "新德里": "Asia/Kolkata",
    "孟买": "Asia/Kolkata",
    "迪拜": "Asia/Dubai",
    "利雅得": "Asia/Riyadh",
    "伦敦": "Europe/London",
    "巴黎": "Europe/Paris",
    "柏林": "Europe/Berlin",
    "罗马": "Europe/Rome",
    "马德里": "Europe/Madrid",
    "莫斯科": "Europe/Moscow",
    "纽约": "America/New_York",
    "波士顿": "America/New_York",
    "华盛顿": "America/New_York",
    "芝加哥": "America/Chicago",
    "休斯顿": "America/Chicago",
    "丹佛": "America/Denver",
    "洛杉矶": "America/Los_Angeles",
    "旧金山": "America/Los_Angeles",
    "西雅图": "America/Los_Angeles",
    "多伦多": "America/Toronto",
    "温哥华": "America/Vancouver",
    "悉尼": "Australia/Sydney",
    "墨尔本": "Australia/Melbourne",
    "奥克兰": "Pacific/Auckland",
    "圣保罗": "America/Sao_Paulo",
    "墨西哥城": "America/Mexico_City",
}


def city_timezone(city: str) -> str:
    """城市名 → IANA 时区名；未收录的城市默认 Asia/Shanghai。"""
    if not city:
        return "Asia/Shanghai"
    return _TZ_BY_CITY.get(city.strip(), "Asia/Shanghai")


KNOWN_CITIES = sorted(list(_TZ_BY_CITY.keys()) + list(_CST_CITIES))
