# 知命 AI · 排盘规则说明书与排盘模块

> 传统八字文化学习与互动工具（AI 产品经理求职作品）

## 这是什么

「知命 AI」是一个国风 Web 应用：**排盘由独立程序计算，AI 只负责解释**，避免大模型编造四柱与十神。

本仓库当前包含：

1. `排盘规则说明书.md` —— 可执行、可测试的计算规则（v0.4）
2. `AI工作流.md` —— AI 解读层的提示词、守门规则、测试对话集（v0.3）
3. `zhiming/` —— 排盘模块 + 提示词构造 + 守门检查（22 个单元测试）
4. `server.py` + `web/` —— 国风网页版（FastAPI + 原生前端）
5. `docs/` —— 静态作品集网站（可直接托管 GitHub Pages）

## 快速开始

```powershell
cd D:\知命AI
pip install -r requirements.txt

# 命令行排盘
python -m zhiming "2024-02-10 12:00" --city 北京

# 启动网页版（默认 http://127.0.0.1:8000）
python server.py

# 打印完整 JSON（AI 解读模块的输入）
python examples/demo.py

# 跑测试
python -m unittest discover -s tests -v
```

## 当前能力

- 公历 / 农历输入（含闰月校验）
- 年柱（精确立春时刻）、月柱（十二节 + 五虎遁）
- 日柱（23:00 换日）、时柱（十二时辰 + 五鼠遁）
- 地支藏干（本气 / 中气 / 余气）与藏干十神
- 五行加权统计（天干 1.0，本气 0.6 / 中气 0.3 / 余气 0.1，逐支归一）
- 输出固定 JSON 结构，供 AI 解读消费
- 缺失出生时间时不做时柱，并标注 `coverage`

## 目录

```
知命AI/
├── 排盘规则说明书.md      # 规则是"源"，代码是实现
├── AI工作流.md             # AI 解读层规范
├── PRD.md                  # 产品需求文档
├── docs/                   # 静态作品集网站（GitHub Pages 可直接托管）
├── requirements.txt
├── server.py               # FastAPI 本地服务
├── web/                    # 国风前端（html/css/js）
├── reports/                # 测试对话报告
├── zhiming/                # 排盘模块
│   ├── constants.py        # 天干地支五行阴阳、藏干
│   ├── ten_god.py          # 十神
│   ├── solar_terms.py      # 节气时刻
│   ├── pillars.py          # 四柱
│   ├── five_elements.py    # 五行统计
│   ├── lunar.py            # 农历转换
│   ├── cities.py           # 城市 → 时区
│   ├── bazi.py             # 主流程
│   ├── prompt.py           # AI 提示词构造
│   └── guard.py            # AI 输出守门
├── examples/demo.py
└── tests/                  # test_spec.py（排盘）+ test_guard.py（守门）
```

## 测试

22 个单元测试全部通过（排盘 15 + 提示词/守门 7）；真实模型对话测试 8/8（`reports/对话测试报告.md`）。

```powershell
python -m zhiming "2024-02-10 12:00" --city 北京 --prompt
```

## 已知限制

- 历法数据源目前仅 `lunar-python 1.5.0`（`sxtwl` 在 Python 3.13 下无 wheel），未做双库交叉验证
- 不做真太阳时；不处理历史夏令时
- 不包含大运、流年、神煞等扩展

## 合规声明

八字属于传统文化解释体系，**不是经过科学验证的命运预测**。本产品不对疾病、灾祸作确定性预测，不利用用户焦虑诱导付费。


## AI 解读（可选）

1. 在 `D:\知命AI\.env` 写入：
   ```
   DEEPSEEK_API_KEY=sk-xxx
   DEEPSEEK_MODEL=deepseek-chat
   ```
   （`.env` 已在 `.gitignore` 中，不会进版本库）
2. 启动 `python server.py`，排盘后点「解读」。

## 部署到公网（固定链接）

推荐 **Render**（免费、Docker、无需信用卡），详细步骤见 [`部署说明.md`](部署说明.md)。

仓库里已经准备好：

| 文件 | 作用 |
| --- | --- |
| `Dockerfile` | 容器构建：`python:3.13-slim` + uvicorn |
| `render.yaml` | Render 一键蓝图（免费方案 + 环境变量） |
| `.dockerignore` | 排除 `.env`、测试、作品集等 |
| `部署说明.md` | 从 GitHub 上传到 Render 部署的逐步说明 |

要点：部署时在平台控制台填环境变量 `DEEPSEEK_API_KEY`（不要写进代码）；免费层会休眠，首次访问需等 30–60 秒。
服务端已加内存限流（排盘 60 次/分钟/IP，解读 6 次/分钟/IP）。

> 临时分享也可以用 `ssh -R 80:localhost:8000 serveo.net`，但免费匿名隧道只有 **10 分钟**，不适合写进简历。
