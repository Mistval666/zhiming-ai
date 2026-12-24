# -*- coding: utf-8 -*-
"""示例：排盘并打印 JSON。运行：python examples/demo.py"""
import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from zhiming import compute_solar  # noqa: E402

if __name__ == "__main__":
    r = compute_solar(datetime(2024, 2, 10, 12, 0), city="北京")
    print(json.dumps(r, ensure_ascii=False, indent=2))
