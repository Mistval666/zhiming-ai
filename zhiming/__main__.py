# -*- coding: utf-8 -*-
"""命令行入口：

    python -m zhiming "2024-02-10 12:00"
    python -m zhiming "2024-02-10 12:00" --city 北京 --tz Asia/Shanghai
"""

import argparse
import json
from datetime import datetime

from .bazi import compute_solar, four_pillars_str


def main() -> None:
    parser = argparse.ArgumentParser(description="知命 AI 排盘（命令行）")
    parser.add_argument("birth", help='当地出生时间，如 "2024-02-10 12:00"')
    parser.add_argument("--city", default="")
    parser.add_argument("--tz", default="Asia/Shanghai")
    parser.add_argument("--no-time", action="store_true", help="出生时间未知（不排时柱）")
    parser.add_argument("--json", action="store_true", help="输出完整 JSON")
    parser.add_argument("--prompt", action="store_true", help="输出可直接粘贴的系统提示词")
    args = parser.parse_args()

    dt = datetime.fromisoformat(args.birth)
    result = compute_solar(dt, tz_name=args.tz, city=args.city, time_known=not args.no_time)

    if args.prompt:
        from .prompt import build_system_prompt
        print(build_system_prompt(result))
    elif args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("四柱：", four_pillars_str(result))
        print("五行：", result["five_elements"]["weighted"])
        print("占比：", result["five_elements"]["percent"])


if __name__ == "__main__":
    main()
