# -*- coding: utf-8 -*-
"""知命 AI · 本地 Web 服务（FastAPI）

启动：
    python server.py
然后打开 http://127.0.0.1:8000
"""

from __future__ import annotations

import os
import time
from collections import defaultdict, deque
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from zhiming import compute_solar, compute_lunar, four_pillars_str
from zhiming.cities import KNOWN_CITIES, city_timezone
from zhiming.guard import enforce
from zhiming.prompt import build_messages

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "web"

ROOT_DIR = Path(__file__).resolve().parent


def _load_env() -> None:
    """读取同目录 .env（若存在），不覆盖已有环境变量。"""
    p = ROOT_DIR / ".env"
    if not p.exists():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip())


_load_env()

_RATE: dict[tuple[str, str], deque] = defaultdict(deque)


def _rate_limit(request: Request, name: str, limit: int, window: int) -> None:
    """简单的内存限流：同一 IP 在 window 秒内最多 limit 次。"""
    ip = request.client.host if request.client else "unknown"
    q = _RATE[(ip, name)]
    now = time.time()
    while q and now - q[0] > window:
        q.popleft()
    if len(q) >= limit:
        raise HTTPException(status_code=429, detail="请求过于频繁，请稍后再试")
    q.append(now)


app = FastAPI(title="知命 AI")


class PaipanIn(BaseModel):
    calendar: str = Field("solar", pattern="^(solar|lunar)$")
    year: int
    month: int
    day: int
    hour: int = 12
    minute: int = 0
    is_leap: bool = False
    city: str = "北京"
    time_known: bool = True


class InterpretIn(BaseModel):
    paipan: dict
    question: str = "帮我看看这个八字"
    history: list[dict] = Field(default_factory=list)


def _ten_god_counts(result: dict) -> dict:
    """统计十神出现次数（天干 + 藏干）。"""
    counts: dict[str, int] = {}
    pillars = result["pillars"]
    day_stem = pillars["day"]["stem"]

    for key in ("year", "month", "hour"):
        p = pillars.get(key)
        if p:
            tg = _ten_god_one(day_stem, p["stem"])
            counts[tg] = counts.get(tg, 0) + 1

    for key in ("year", "month", "day", "hour"):
        p = pillars.get(key)
        if not p:
            continue
        for h in p["hidden"]:
            tg = h["ten_god"]
            counts[tg] = counts.get(tg, 0) + 1
    return counts


def _ten_god_one(day_stem: str, other: str) -> str:
    from zhiming.ten_god import ten_god
    return ten_god(day_stem, other)


@app.get("/api/cities")
def api_cities():
    return {"cities": KNOWN_CITIES}


@app.post("/api/paipan")
def api_paipan(req: PaipanIn, request: Request):
    _rate_limit(request, "paipan", limit=60, window=60)
    tz = city_timezone(req.city)
    try:
        if req.calendar == "lunar":
            result = compute_lunar(
                req.year, req.month, req.day, req.hour, req.minute,
                is_leap=req.is_leap, tz_name=tz, city=req.city,
                time_known=req.time_known,
            )
        else:
            try:
                dt = datetime(req.year, req.month, req.day,
                              req.hour if req.time_known else 0, req.minute)
            except ValueError:
                raise HTTPException(
                    status_code=400,
                    detail="公历日期无效：请检查年月日是否正确（例如 2 月没有 31 日）",
                )
            result = compute_solar(dt, tz_name=tz, city=req.city,
                                   time_known=req.time_known)
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    return {
        **result,
        "four_pillars": four_pillars_str(result),
        "day_master": result["pillars"]["day"]["stem"],
        "ten_god_counts": _ten_god_counts(result),
    }


@app.post("/api/interpret")
def api_interpret(req: InterpretIn, request: Request):
    _rate_limit(request, "interpret", limit=6, window=60)
    api_key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="未配置 DEEPSEEK_API_KEY：请在启动前设置环境变量后再试。",
        )

    import requests

    model = os.environ.get("DEEPSEEK_MODEL", "deepseek-chat")

    # 只保留最近 10 条合法历史（role 只允许 user/assistant）
    history = []
    for m in req.history[-10:]:
        role = m.get("role")
        content = m.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            history.append({"role": role, "content": content[:4000]})
    messages = build_messages(req.paipan, req.question, history)
    try:
        r = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {api_key}",
                     "Content-Type": "application/json"},
            json={"model": model, "messages": messages, "temperature": 0.7},
            timeout=90,
        )
        if r.status_code != 200:
            raise HTTPException(status_code=502, detail=f"模型服务返回 {r.status_code}: {r.text[:200]}")
        data = r.json()
        answer = data["choices"][0]["message"]["content"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"调用模型失败: {e}")

    fixed, violations = enforce(answer, req.paipan)
    return {"answer": fixed, "violations": violations}


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


app.mount("/static", StaticFiles(directory=str(WEB)), name="static")


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        proxy_headers=True,
        forwarded_allow_ips="*",
    )
