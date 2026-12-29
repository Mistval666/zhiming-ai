// 知命 AI · 前端逻辑

const $ = (s) => document.querySelector(s);

const STEM_ORDER = "甲乙丙丁戊己庚辛壬癸";
const BRANCH_ORDER = "子丑寅卯辰巳午未申酉戌亥";

const EL_COLORS = {
  "木": "#5c7a52",
  "火": "#a84a3a",
  "土": "#9a7b4f",
  "金": "#8a8f96",
  "水": "#4c6a8a",
};

let lastPaipan = null;
let aiHistory = [];
let knownCities = new Set();

function renderMarkdown(text) {
  const esc = text.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  return esc
    .replace(/^### (.+)$/gm, "<h4>$1</h4>")
    .replace(/^## (.+)$/gm, "<h3>$1</h3>")
    .replace(/^# (.+)$/gm, "<h3>$1</h3>")
    .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
    .replace(/^- (.+)$/gm, "· $1")
    .replace(/\n/g, "<br>");
}

function fillHours() {
  const sel = $("#hour");
  for (let h = 0; h < 24; h++) {
    const opt = document.createElement("option");
    const branch = BRANCH_ORDER[Math.floor((h + 1) / 2) % 12];
    opt.value = h;
    opt.textContent = `${String(h).padStart(2, "0")} 时（${branch}时）`;
    sel.appendChild(opt);
  }
  sel.value = 12;
}

async function loadCities() {
  try {
    const r = await fetch("/api/cities");
    const data = await r.json();
    const dl = $("#city-list");
    dl.innerHTML = "";
    knownCities = new Set(data.cities);
    for (const c of data.cities) {
      const opt = document.createElement("option");
      opt.value = c;
      dl.appendChild(opt);
    }
    updateCityHint();
  } catch (e) {
    // 忽略：城市列表只是辅助输入
  }
}

function updateCityHint() {
  const box = $("#city-hint");
  if (!box) return;
  const v = $("#city").value.trim();
  if (v && knownCities.size && !knownCities.has(v)) {
    box.textContent = "未找到该城市，将按北京时间（UTC+8）计算";
  } else {
    box.textContent = "";
  }
}


function showGlossary(key) {
  const g = window.GLOSSARY && window.GLOSSARY[key];
  if (!g) return;
  $("#glossary-title").textContent = key;
  $("#glossary-brief").textContent = g.brief || "";
  $("#glossary-detail").textContent = g.detail || "";
  $("#glossary-mask").classList.remove("hidden");
}

function hideGlossary() {
  $("#glossary-mask").classList.add("hidden");
}

function calendarValue() {
  return document.querySelector('input[name="calendar"]:checked').value;
}

function toggleLeap() {
  $("#leap-row").style.display = calendarValue() === "lunar" ? "flex" : "none";
}

function toggleTimeUnknown() {
  const unknown = $("#time_unknown").checked;
  $("#hour").disabled = unknown;
  $("#minute").disabled = unknown;
}

function renderPillars(result) {
  const box = $("#pillars");
  box.innerHTML = "";
  const labels = { year: "年柱", month: "月柱", day: "日柱", hour: "时柱" };

  for (const key of ["year", "month", "day", "hour"]) {
    const p = result.pillars[key];
    const div = document.createElement("div");
    div.className = "pillar";

    if (!p) {
      div.innerHTML = `<div class="plabel">${labels[key]}</div>
                       <div class="pchars">— 未知 —</div>
                       <div class="hidden-list"><span class="h-chip">出生时间未知</span></div>`;
      box.appendChild(div);
      continue;
    }

    const chips = p.hidden.map(h =>
      `<span class="h-chip">${h.stem}<small>(<button type="button" class="term" data-term="${h.ten_god}">${h.ten_god}</button>)</small> · <button type="button" class="term" data-term="${h.role}">${h.role}</button></span>`
    ).join("");

    div.innerHTML = `<div class="plabel">${labels[key]}</div>
                     <div class="pchars"><div class="stem">${p.stem}</div><div>${p.branch}</div></div>
                     <div class="hidden-list">${chips}</div>`;
    box.appendChild(div);
  }
}

function renderElements(result) {
  const box = $("#elements");
  box.innerHTML = "";
  const scores = result.five_elements.weighted;
  const percent = result.five_elements.percent;
  const maxScore = Math.max(...Object.values(scores), 1);

  for (const el of ["木", "火", "土", "金", "水"]) {
    const row = document.createElement("div");
    row.className = "el-row";
    const width = (scores[el] / maxScore) * 100;
    row.innerHTML = `<div class="el-name"><button type="button" class="term" data-term="${el}">${el}</button></div>
      <div class="el-track"><div class="el-fill" style="width:${width}%;background:${EL_COLORS[el]}"></div></div>
      <div class="el-val">${scores[el]}（${percent[el]}%）</div>`;
    box.appendChild(row);
  }
}

function renderTenGods(result) {
  const box = $("#ten-gods");
  box.innerHTML = "";
  const order = ["比肩", "劫财", "食神", "伤官", "偏财", "正财", "七杀", "正官", "偏印", "正印"];
  const counts = result.ten_god_counts || {};
  for (const tg of order) {
    const n = counts[tg];
    if (!n) continue;
    const span = document.createElement("span");
    span.className = "chip";
    span.innerHTML = `<button type="button" class="term" data-term="${tg}">${tg}</button><b>${n}</b>`;
    box.appendChild(span);
  }
  if (!box.children.length) {
    box.innerHTML = `<span class="msg">（时柱未知，仅统计三柱）</span>`;
  }
}

async function onSubmit(e) {
  e.preventDefault();
  const msg = $("#form-msg");
  msg.textContent = "排盘中…";

  const payload = {
    calendar: calendarValue(),
    year: Number($("#year").value),
    month: Number($("#month").value),
    day: Number($("#day").value),
    hour: Number($("#hour").value),
    minute: Number($("#minute").value),
    is_leap: $("#is_leap").checked,
    city: $("#city").value.trim() || "北京",
    time_known: !$("#time_unknown").checked,
  };

  try {
    const r = await fetch("/api/paipan", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const text = await r.text();
    let data;
    try { data = JSON.parse(text); } catch (e) {
      throw new Error(`服务器返回异常（HTTP ${r.status}），可能是访问地址已失效，请稍后重试`);
    }
    if (!r.ok) throw new Error(data.detail || "排盘失败");

    lastPaipan = data;
    aiHistory = [];
    $("#result").classList.remove("hidden");
    $("#ai").classList.remove("hidden");
    $("#four-pillars-line").textContent = data.four_pillars;
    renderPillars(data);
    renderElements(data);
    renderTenGods(data);
    $("#meta-line").textContent =
      `规则版本 ${data.meta.rules_version} · 换日 ${data.meta.day_boundary} · 节气来源 ${data.meta.solar_term_source} · 覆盖 ${data.meta.coverage} 柱`;
    $("#ai-answer").textContent = "";
    $("#ai-msg").textContent = "";
    msg.textContent = "排盘完成";
    $("#result").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (err) {
    msg.textContent = "错误：" + err.message;
  }
}

async function onAsk() {
  if (!lastPaipan) return;
  const btn = $("#ask-btn");
  const msg = $("#ai-msg");
  const answerBox = $("#ai-answer");
  const q = $("#question").value.trim() || "帮我看看";
  btn.disabled = true;
  msg.textContent = "AI 解读中，请稍候…";
  try {
    const r = await fetch("/api/interpret", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paipan: lastPaipan, question: q, history: aiHistory.slice(-10) }),
    });
    const text = await r.text();
    let data;
    try { data = JSON.parse(text); } catch (e) {
      throw new Error(`服务器返回异常（HTTP ${r.status}），可能是访问地址已失效，请稍后重试`);
    }
    if (!r.ok) throw new Error(data.detail || "解读失败");

    // 追加显示本轮问答，形成连续对话
    const turn = document.createElement("div");
    turn.className = "ai-turn";
    const qEl = document.createElement("div");
    qEl.className = "ai-q";
    qEl.textContent = "问：" + q;
    const aEl = document.createElement("div");
    aEl.className = "ai-a";
    aEl.innerHTML = renderMarkdown(data.answer);
    turn.appendChild(qEl);
    turn.appendChild(aEl);
    answerBox.appendChild(turn);

    aiHistory.push({ role: "user", content: q });
    aiHistory.push({ role: "assistant", content: data.answer });
    $("#question").value = "";
    answerBox.scrollIntoView({ behavior: "smooth", block: "end" });

    msg.textContent = data.violations && data.violations.length
      ? "已输出（守门提示：" + data.violations.join("；") + "）"
      : "已输出（可继续追问）";
  } catch (err) {
    msg.textContent = "错误：" + err.message;
  } finally {
    btn.disabled = false;
  }
}

window.addEventListener("DOMContentLoaded", () => {
  fillHours();
  loadCities();
  toggleLeap();
  toggleTimeUnknown();
  document.querySelectorAll('input[name="calendar"]').forEach(el => el.addEventListener("change", toggleLeap));
  $("#time_unknown").addEventListener("change", toggleTimeUnknown);
  $("#paipan-form").addEventListener("submit", onSubmit);
  $("#ask-btn").addEventListener("click", onAsk);
  $("#city").addEventListener("input", updateCityHint);
  $("#city").addEventListener("change", updateCityHint);
  $("#question").addEventListener("keydown", (e) => {
    if (e.key === "Enter") { e.preventDefault(); onAsk(); }
  });

  document.addEventListener("click", (e) => {
    const term = e.target.closest(".term");
    if (term) {
      e.preventDefault();
      showGlossary(term.dataset.term);
      return;
    }
    if (e.target.closest("#glossary-close") || e.target.id === "glossary-mask") {
      hideGlossary();
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") hideGlossary();
  });

  // 演示链接：?demo=1 自动填一次并排盘；?demo=1&ask=1 再自动解读一次
  const params = new URLSearchParams(location.search);
  if (params.has("demo")) {
    $("#paipan-form").dispatchEvent(new Event("submit"));
    if (params.has("ask")) {
      const timer = setInterval(() => {
        if (lastPaipan) {
          clearInterval(timer);
          $("#question").value = "帮我看看性格倾向";
          onAsk();
        }
      }, 300);
    }
  }
});
