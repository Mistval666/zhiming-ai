# -*- coding: utf-8 -*-
"""生成知命 AI 静态作品集网站（GitHub Pages / 虚拟主机可直接托管）。

输出目录：D:\知命AI\docs\
"""

from __future__ import annotations

import shutil
from pathlib import Path

import markdown as mdlib

ROOT = Path(r"D:\知命AI")
OUT = ROOT / "docs"
PORTFOLIO = ROOT / "作品集"

CSS = r"""
:root {
  --paper: #f4eee2;
  --card: rgba(255, 252, 245, 0.82);
  --ink: #2a2620;
  --muted: #6f675a;
  --line: #d8ccb6;
  --seal: #8c2f26;
  --green: #3f6b52;
}
* { box-sizing: border-box; }
body {
  margin: 0; color: var(--ink);
  background:
    radial-gradient(circle at 20% 8%, rgba(255,255,255,.9), transparent 55%),
    radial-gradient(circle at 85% 0%, rgba(120,140,120,.10), transparent 45%),
    var(--paper);
  font-family: "Kaiti SC","STKaiti","KaiTi","Noto Serif SC","Songti SC",serif;
  line-height: 1.8;
}
a { color: var(--seal); }
.wrap { max-width: 960px; margin: 0 auto; padding: 0 22px; }
header.site {
  border-bottom: 1px solid var(--line);
  background: rgba(244,238,226,.92);
  position: sticky; top: 0; z-index: 10;
  backdrop-filter: blur(6px);
}
header.site .wrap { display: flex; align-items: center; gap: 14px; height: 62px; }
.seal {
  width: 38px; height: 38px; display: grid; place-items: center;
  background: var(--seal); color: #fbeede; font-size: 13px; letter-spacing: 1px;
  writing-mode: vertical-rl; border-radius: 3px;
}
.brand { font-size: 18px; letter-spacing: 3px; font-weight: 600; }
nav.top { margin-left: auto; display: flex; flex-wrap: wrap; gap: 16px; font-size: 14px; }
nav.top a { text-decoration: none; color: var(--muted); }
nav.top a:hover, nav.top a.active { color: var(--seal); }
section.hero { padding: 56px 0 26px; text-align: center; }
section.hero h1 { font-size: 42px; letter-spacing: 8px; margin: 0 0 8px; }
section.hero .sub { color: var(--muted); letter-spacing: 2px; font-size: 16px; }
section.hero .slogan { margin: 22px auto 0; max-width: 640px; font-size: 19px; }
.tags { margin-top: 18px; display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }
.tag { font-size: 12px; border: 1px solid var(--line); padding: 2px 10px; border-radius: 12px; color: var(--muted); background: rgba(255,255,255,.4); }
.cta { margin-top: 26px; display: flex; justify-content: center; gap: 14px; flex-wrap: wrap; }
.btn { display: inline-block; text-decoration: none; font-size: 14px; letter-spacing: 2px;
  padding: 9px 22px; border-radius: 2px; background: var(--seal); color: #fbeede; }
.btn.ghost { background: transparent; color: var(--seal); border: 1px solid var(--seal); }
.numbers { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 34px auto 10px; }
.num { text-align: center; border: 1px solid var(--line); background: var(--card); border-radius: 3px; padding: 14px 8px; }
.num b { display: block; font-size: 26px; color: var(--seal); }
.num span { font-size: 12px; color: var(--muted); letter-spacing: 1px; }
section.block { margin: 30px 0; border: 1px solid var(--line); background: var(--card);
  border-radius: 3px; padding: 24px 26px; box-shadow: 0 2px 10px rgba(60,50,30,.05); }
h2.sec { margin: 0 0 16px; font-size: 20px; letter-spacing: 3px; color: var(--seal);
  border-left: 3px solid var(--seal); padding-left: 10px; }
h3 { font-size: 16px; margin: 20px 0 8px; }
.three { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.nope { border: 1px dashed var(--line); border-radius: 3px; padding: 14px 16px; background: rgba(255,255,255,.35); }
.nope b { display: block; color: var(--seal); font-size: 16px; margin-bottom: 4px; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 14px; }
th, td { border: 1px solid var(--line); padding: 6px 10px; text-align: left; vertical-align: top; }
th { background: #efe7d6; }
img.shot { width: 100%; border: 1px solid var(--line); border-radius: 3px; margin: 8px 0 4px; }
.shot-cap { font-size: 12px; color: var(--muted); text-align: center; margin-bottom: 18px; }
.doc-list { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; }
.doc-list a { display: block; text-decoration: none; border: 1px solid var(--line); background: rgba(255,255,255,.4);
  border-radius: 3px; padding: 10px 14px; color: var(--ink); font-size: 14px; }
.doc-list a small { display: block; color: var(--muted); font-size: 12px; }
ul.limits li { margin: 4px 0; }
footer.site { margin: 40px 0 30px; text-align: center; color: var(--muted); font-size: 12px; line-height: 1.7; }
/* 文档页 */
.doc { padding: 30px 0 40px; }
.doc h1 { font-size: 28px; letter-spacing: 3px; color: var(--seal); }
.doc h2 { font-size: 20px; border-left: 3px solid var(--seal); padding-left: 10px; margin-top: 32px; }
.doc h3 { font-size: 17px; }
.doc blockquote { border-left: 3px solid var(--seal); margin: 12px 0; padding: 4px 14px; background: rgba(255,255,255,.4); color: #514a3e; }
.doc code { background: #efe7d6; padding: 1px 5px; border-radius: 3px; font-size: 13px; }
.doc pre { background: #efe7d6; border: 1px solid var(--line); padding: 14px; overflow-x: auto; font-size: 13px; line-height: 1.6; border-radius: 3px; }
.doc pre code { background: none; padding: 0; }
.backlink { display: inline-block; margin: 18px 0 0; font-size: 13px; text-decoration: none; }
@media (max-width: 720px) {
  .numbers, .three, .doc-list { grid-template-columns: 1fr; }
  section.hero h1 { font-size: 30px; letter-spacing: 4px; }
  nav.top { display: none; }
}
"""

NAV = """<header class="site"><div class="wrap">
  <div class="seal">知命</div>
  <div class="brand">知命 AI · 作品集</div>
  <nav class="top">
    <a href="index.html">首页</a>
    <a href="prd.html">PRD</a>
    <a href="rules.html">排盘规则</a>
    <a href="workflow.html">AI 工作流</a>
    <a href="test-report.html">测试报告</a>
    <a href="https://github.com/Mistval666/zhiming-ai" target="_blank" rel="noopener">GitHub</a>
  </nav>
</div></header>"""

FOOT = """<footer class="site">
  <p>知命 AI · 传统八字文化学习与互动工具 · AI 产品经理作品</p>
  <p>八字属于传统文化解释体系，不是经科学验证的命运预测。本产品不对疾病、灾祸作确定性预测，不利用用户焦虑诱导付费。</p>
</footer>"""

INDEX = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>知命 AI · 传统八字文化学习工具</title>
<link rel="stylesheet" href="style.css">
</head><body>
""" + NAV + """
<main class="wrap">
  <section class="hero">
    <h1>知命 AI</h1>
    <p class="sub">传统八字文化学习与互动工具</p>
    <p class="slogan">把计算交给程序，把解读交给 AI，把边界交给规则。</p>
    <div class="tags">
      <span class="tag">Python</span><span class="tag">FastAPI</span>
      <span class="tag">DeepSeek API</span><span class="tag">原生前端</span>
    </div>
    <div class="cta">
      <a class="btn" href="https://github.com/Mistval666/zhiming-ai" target="_blank" rel="noopener">查看 GitHub 仓库</a>
      <a class="btn ghost" href="assets/portfolio.pdf" target="_blank">下载作品集 PDF</a>
    </div>
  </section>

  <div class="numbers">
    <div class="num"><b>26</b><span>条排盘规则</span></div>
    <div class="num"><b>22</b><span>个单元测试</span></div>
    <div class="num"><b>8</b><span>组真实模型测试</span></div>
    <div class="num"><b>3</b><span>层架构</span></div>
  </div>

  <section class="block">
    <h2 class="sec">为什么做这个</h2>
    <p>网上很多八字产品只给结论，四柱怎么来的不透明；直接问大模型，它又会自己编四柱、十神，还说得特别肯定。</p>
    <p>这个项目验证一个假设：<strong>排盘由独立程序计算，AI 只负责解读，外层用守门规则兜住边界</strong>——能不能做一个更可信、可验证的版本。</p>
  </section>

  <section class="block">
    <h2 class="sec">三个「不」</h2>
    <div class="three">
      <div class="nope"><b>AI 不算</b>四柱、十神、五行全部来自程序算出的 JSON，提示词里写死「不得自行计算」。</div>
      <div class="nope"><b>AI 不预测</b>不做疾病、寿命、灾祸、婚姻、破产等确定性结论，每次回答带免责声明。</div>
      <div class="nope"><b>AI 不编</b>缺出生时间时，时柱输出 null，AI 必须说「未知」，不得补全。</div>
    </div>
  </section>

  <section class="block">
    <h2 class="sec">系统架构</h2>
    <img class="shot" src="assets/arch.png" alt="系统架构图">
    <p class="shot-cap">排盘模块 → 固定 JSON → LLM 解读 → 守门层 → 前端展示</p>
  </section>

  <section class="block">
    <h2 class="sec">界面</h2>
    <img class="shot" src="assets/result.png" alt="排盘结果页">
    <p class="shot-cap">四柱卡 + 藏干/十神 + 五行占比</p>
    <img class="shot" src="assets/ai.png" alt="AI 解读">
    <p class="shot-cap">AI 解读（带守门规则与免责声明）</p>
  </section>

  <section class="block">
    <h2 class="sec">我在项目里做了什么</h2>
    <table>
      <tr><th>角色</th><th>产出</th></tr>
      <tr><td>产品设计</td><td>定位与边界、PRD、MVP 范围、用户流程、成功指标</td></tr>
      <tr><td>规则设计</td><td>《排盘规则说明书》26 条编号规则 + 流派决策记录</td></tr>
      <tr><td>AI 工作流</td><td>系统提示词、禁止清单、8 组测试对话集、守门规则</td></tr>
      <tr><td>开发（AI 辅助）</td><td>排盘模块、FastAPI 服务、国风前端；本人负责需求定义、验收与测试</td></tr>
    </table>
  </section>

  <section class="block">
    <h2 class="sec">测试结果</h2>
    <table>
      <tr><th>类型</th><th>数量</th><th>结果</th></tr>
      <tr><td>排盘单元测试</td><td>15</td><td>✅ 全部通过</td></tr>
      <tr><td>提示词 / 守门单元测试</td><td>7</td><td>✅ 全部通过</td></tr>
      <tr><td>真实模型对话测试（DeepSeek）</td><td>8</td><td>✅ 8/8</td></tr>
    </table>
    <p>测试中发现并修复两个真实问题：守门误报（「没有『注定』这回事」被误拦，已加否定语境判断）、免责声明偶发漏写（守门自动补齐）。</p>
  </section>

  <section class="block">
    <h2 class="sec">文档</h2>
    <div class="doc-list">
      <a href="prd.html">PRD（产品需求文档）<small>定位、范围、指标、风险</small></a>
      <a href="rules.html">排盘规则说明书<small>26 条规则 + 决策记录</small></a>
      <a href="workflow.html">AI 工作流<small>提示词 + 禁止清单 + 测试对话集</small></a>
      <a href="test-report.html">对话测试报告<small>C01–C08 真实模型回答</small></a>
    </div>
  </section>

  <section class="block">
    <h2 class="sec">已知不足</h2>
    <ul class="limits">
      <li>历法数据源目前只有 lunar-python 1.5.0，未做双库交叉验证</li>
      <li>不做真太阳时，不处理历史夏令时</li>
      <li>大运、流年、神煞等扩展未做</li>
      <li>AI 解读质量受模型波动影响，已有守门兜底</li>
    </ul>
  </section>
</main>
""" + FOOT + """
</body></html>
"""


def md_to_html(text: str) -> str:
    return mdlib.markdown(text, extensions=["tables", "fenced_code"])


def doc_page(title: str, body_md: str, active: str = "") -> str:
    html = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} · 知命 AI</title>
<link rel="stylesheet" href="style.css">
</head><body>
""" + NAV + f"""
<main class="wrap doc">
<a class="backlink" href="index.html">← 返回首页</a>
{md_to_html(body_md)}
</main>
""" + FOOT + """
</body></html>
"""
    return html


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "assets").mkdir(parents=True)

    # 图片资源
    shutil.copy2(PORTFOLIO / "02-架构图.png", OUT / "assets" / "arch.png")
    shutil.copy2(PORTFOLIO / "截图" / "00-输入页.png", OUT / "assets" / "input.png")
    shutil.copy2(PORTFOLIO / "截图" / "01-排盘结果.png", OUT / "assets" / "result.png")
    shutil.copy2(PORTFOLIO / "截图" / "02-AI解读.png", OUT / "assets" / "ai.png")
    shutil.copy2(PORTFOLIO / "知命AI-作品集-公开版.pdf", OUT / "assets" / "portfolio.pdf")

    (OUT / "style.css").write_text(CSS, encoding="utf-8")
    (OUT / "index.html").write_text(INDEX, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")

    docs = [
        ("prd.html", "PRD", ROOT / "PRD.md"),
        ("rules.html", "排盘规则说明书", ROOT / "排盘规则说明书.md"),
        ("workflow.html", "AI 工作流", ROOT / "AI工作流.md"),
        ("test-report.html", "对话测试报告", ROOT / "reports" / "对话测试报告.md"),
    ]
    for fname, title, src in docs:
        if not src.exists():
            print("跳过（不存在）:", src)
            continue
        (OUT / fname).write_text(doc_page(title, src.read_text(encoding="utf-8")), encoding="utf-8")
        print("生成:", fname)

    print("站点已生成:", OUT)


if __name__ == "__main__":
    main()
