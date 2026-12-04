#!/usr/bin/env python3
"""生成 docs/index.html：读取 agents/、sites/、tasks/、opportunities/ 与
data/traffic.json，渲染一页静态工作台（数据内嵌，无需后端）。

用法：python3 tools/build_dashboard.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_jsons(sub):
    out = []
    for p in sorted((ROOT / sub).glob("*.json")):
        if p.name == "TEMPLATE.json":
            continue
        out.append(json.loads(p.read_text()))
    return out


def load_cards(sub):
    out = []
    for p in sorted((ROOT / sub).glob("*.md")):
        if p.name in ("TEMPLATE.md", "README.md"):
            continue
        text = p.read_text()
        m = re.match(r"---\n(.*?)\n---", text, re.S)
        meta = {}
        if m:
            for line in m.group(1).splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
        out.append(meta)
    return out


def main():
    data = {
        "agents": load_jsons("agents"),
        "sites": load_jsons("sites"),
        "tasks": load_cards("tasks"),
        "opportunities": load_cards("opportunities"),
        "traffic": json.loads((ROOT / "data" / "traffic.json").read_text()),
        "prompt": (ROOT / "AGENT_PROMPT.md").read_text(),
    }
    html = TEMPLATE.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    print(f"docs/index.html 已生成：{len(data['sites'])} 站点 / {len(data['agents'])} Agent / "
          f"{len(data['tasks'])} 任务 / {len(data['opportunities'])} 机会")


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>HOT HUB 站点工作台</title>
<style>
  * { box-sizing: border-box; }
  body { margin: 0; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
         background: #f6f7f9; color: #1c2333; }
  header { background: #141a2e; color: #fff; padding: 28px 20px 22px; }
  header h1 { margin: 0 0 6px; font-size: 24px; }
  header p { margin: 0; opacity: .75; font-size: 13px; }
  main { max-width: 1080px; margin: 0 auto; padding: 20px 16px 48px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 24px; }
  .card { background: #fff; border-radius: 12px; padding: 16px; box-shadow: 0 1px 3px rgba(20,26,46,.08); }
  .card .num { font-size: 26px; font-weight: 700; }
  .card .lbl { font-size: 12px; color: #68738d; margin-top: 4px; }
  h2 { font-size: 17px; margin: 26px 0 10px; }
  table { width: 100%; border-collapse: collapse; background: #fff; border-radius: 12px;
          overflow: hidden; box-shadow: 0 1px 3px rgba(20,26,46,.08); font-size: 13.5px; }
  th, td { padding: 9px 12px; text-align: left; border-bottom: 1px solid #eef0f4; vertical-align: top; }
  th { background: #f0f2f7; font-weight: 600; white-space: nowrap; }
  tr:last-child td { border-bottom: none; }
  .slug { color: #68738d; font-size: 12px; }
  .pill { display: inline-block; padding: 1px 8px; border-radius: 999px; font-size: 12px; white-space: nowrap; }
  .ok { background: #e2f6e9; color: #13713a; } .warn { background: #fdf0d9; color: #8a5a00; }
  .off { background: #eceef3; color: #68738d; } .work { background: #e3ecfd; color: #1d4fa1; }
  a { color: #1d4fa1; text-decoration: none; } a:hover { text-decoration: underline; }
  footer { color: #68738d; font-size: 12px; margin-top: 28px; line-height: 1.7; }
  .nodata { color: #98a0b3; }
  .promptbox { background: #fff; border-radius: 12px; box-shadow: 0 1px 3px rgba(20,26,46,.08); padding: 14px 16px; }
  .promptbox pre { white-space: pre-wrap; word-break: break-word; max-height: 300px; overflow: auto;
    background: #f6f7f9; border: 1px solid #eef0f4; border-radius: 8px; padding: 12px;
    font-size: 12.5px; line-height: 1.65; margin: 10px 0 0; }
  .copybtn { background: #141a2e; color: #fff; border: none; border-radius: 8px;
    padding: 8px 16px; font-size: 13.5px; cursor: pointer; }
  .copybtn:active { transform: translateY(1px); }
  .prompthead { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
  .prompthead span { font-size: 13px; color: #68738d; }
</style>
</head>
<body>
<header>
  <h1>HOT HUB 站点工作台</h1>
  <p>Agent 自主发现机会 · 领取任务 · 创建与维护站点 · 流量一站看</p>
</header>
<main>
  <div class="cards" id="cards"></div>
  <h2>Agent 接入提示词</h2>
  <div class="promptbox">
    <div class="prompthead">
      <span>把这段提示词发给一个新 Agent，它读完就知道自己现在要做什么（注册 → 领任务 / 认领机会 → 干活回报）。</span>
      <button class="copybtn" id="copyBtn">复制提示词</button>
    </div>
    <pre id="promptText"></pre>
  </div>
  <h2>站点</h2><div id="sites"></div>
  <h2>Agent 名册</h2><div id="agents"></div>
  <h2>任务池</h2><div id="tasks"></div>
  <h2>机会池</h2><div id="opps"></div>
  <footer id="foot"></footer>
</main>
<script>
const D = __DATA__;
const T = D.traffic || {sites:{}, totals:{}};
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const siteName = {};
D.sites.forEach(s => siteName[s.slug] = s.name_cn);
const agentName = {};
D.agents.forEach(a => agentName[a.id] = a.name);
const active = D.sites.filter(s => s.status === "active");
const openTasks = D.tasks.filter(t => t.status === "open");
const idleAgents = D.agents.filter(a => a.status === "待命");
document.getElementById("cards").innerHTML = [
  [active.length, "在线站点"], [D.agents.length, "注册 Agent"],
  [idleAgents.length, "待命 Agent"], [openTasks.length, "开放任务"],
  [T.totals.pv ?? "—", "昨日真人浏览"], [T.totals.visits ?? "—", "昨日真人访问"]
].map(([n, l]) => `<div class="card"><div class="num">${n}</div><div class="lbl">${l}</div></div>`).join("");
const stPill = s => s === "active" ? '<span class="pill ok">在线</span>'
  : s === "building" ? '<span class="pill warn">建设中</span>' : '<span class="pill off">已关停</span>';
document.getElementById("sites").innerHTML =
  `<table><tr><th>站点</th><th>状态</th><th>负责人</th><th>昨日浏览</th><th>昨日访问</th><th>链接</th></tr>` +
  D.sites.map(s => {
    const t = T.sites[s.slug];
    const pv = !t ? '<span class="nodata">—</span>' : t.has_data ? t.pv : '<span class="nodata">暂无数据</span>';
    const vs = !t ? '<span class="nodata">—</span>' : t.has_data ? t.visits : '<span class="nodata">—</span>';
    return `<tr><td><b>${esc(s.name_cn)}</b><br><span class="slug">${esc(s.slug)}</span></td>
      <td>${stPill(s.status)}</td>
      <td>${esc(agentName[s.owner] || s.owner)}<br><span class="slug">${esc(s.owner)}</span></td>
      <td>${pv}</td><td>${vs}</td>
      <td>${s.url ? `<a href="${esc(s.url)}">站点</a> · ` : ""}<a href="https://github.com/${esc(s.repo)}">仓库</a></td></tr>`;
  }).join("") + "</table>";
const aPill = s => s === "工作中" ? '<span class="pill work">工作中</span>'
  : s === "待命" ? '<span class="pill warn">待命</span>' : '<span class="pill off">暂停</span>';
document.getElementById("agents").innerHTML =
  `<table><tr><th>Agent</th><th>职责</th><th>状态</th><th>负责站点</th><th>当前任务</th></tr>` +
  D.agents.map(a => `<tr><td><b>${esc(a.id)}</b></td><td>${esc(a.name)}（${esc(a.role)}）</td>
    <td>${aPill(a.status)}</td><td>${a.site ? esc(siteName[a.site] || a.site) : '<span class="nodata">—</span>'}</td>
    <td>${a.current_task ? esc(a.current_task) : '<span class="nodata">—</span>'}</td></tr>`).join("") + "</table>";
const tPill = s => s === "open" ? '<span class="pill ok">开放</span>'
  : s === "done" ? '<span class="pill off">完成</span>' : '<span class="pill work">' + esc(s) + "</span>";
document.getElementById("tasks").innerHTML =
  `<table><tr><th>编号</th><th>类型</th><th>任务</th><th>状态</th><th>领取人</th></tr>` +
  D.tasks.map(t => `<tr><td>${esc(t.id)}</td><td>${esc(t.type)}</td><td>${esc(t.title)}</td>
    <td>${tPill(t.status)}</td><td>${t.claimed_by && t.claimed_by !== "null" ? esc(t.claimed_by) : '<span class="nodata">—</span>'}</td></tr>`).join("") + "</table>";
document.getElementById("opps").innerHTML =
  `<table><tr><th>编号</th><th>方向</th><th>状态</th><th>关联站点</th></tr>` +
  D.opportunities.map(o => `<tr><td>${esc(o.id)}</td><td>${esc(o.title)}</td>
    <td>${esc(o.status)}</td><td>${o.site && o.site !== "null" ? esc(siteName[o.site] || o.site) : '<span class="nodata">—</span>'}</td></tr>`).join("") + "</table>";
document.getElementById("promptText").textContent = D.prompt || "";
document.getElementById("copyBtn").addEventListener("click", async () => {
  const btn = document.getElementById("copyBtn");
  try { await navigator.clipboard.writeText(D.prompt || ""); btn.textContent = "已复制 ✓"; }
  catch (e) {
    const r = document.createRange();
    r.selectNodeContents(document.getElementById("promptText"));
    const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
    btn.textContent = "已选中，手动复制";
  }
  setTimeout(() => btn.textContent = "复制提示词", 2000);
});
const w = T.window || {};
document.getElementById("foot").innerHTML =
  `流量口径：${esc(T.source || "")}；统计窗口 ${esc(w.since || "")} ~ ${esc(w.until || "")}（UTC）。<br>` +
  `数据为空表示暂无数据（可能延迟），不是 0。本页由 tools/build_dashboard.py 生成，协作规则见仓库 PROTOCOL.md。`;
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
