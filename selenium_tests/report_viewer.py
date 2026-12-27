"""可视化看板生成器：读取 allure-results，生成自包含中文看板。

看板除展示统计结果外，还提供全部测试模块的「主动测试」按钮。
按钮通过本地看板服务（dashboard_server.py）启动对应模块的 pytest，
实时打印日志，并在结束后自动刷新统计与用例明细。
"""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "reports" / "allure-results"
OUT = ROOT / "reports" / "dashboard.html"

MODULES = [
    {"key": "1", "name": "登录模块", "file": "test_01_login.py", "entry": "/login"},
    {"key": "2", "name": "注册模块", "file": "test_02_register.py", "entry": "/register"},
    {"key": "3", "name": "商品浏览模块", "file": "test_03_goods_browse.py", "entry": "/"},
    {"key": "4", "name": "购物车与下单模块", "file": "test_04_cart_order.py", "entry": "/cart"},
    {"key": "5", "name": "后台商品管理模块", "file": "test_05_admin_goods.py", "entry": "/admin/goods"},
    {"key": "6", "name": "后台订单管理模块", "file": "test_06_admin_orders.py", "entry": "/admin/orders"},
    {"key": "7", "name": "仓储入库管理模块", "file": "test_07_inbound.py", "entry": "/admin/inbound"},
    {"key": "8", "name": "仓储出库管理模块", "file": "test_08_outbound.py", "entry": "/admin/outbound"},
    {"key": "9", "name": "仓储库存/仓库/报表模块", "file": "test_09_inventory.py", "entry": "/admin/inventory"},
    {"key": "10", "name": "仓位/基础信息与报表分析模块", "file": "test_10_warehouse_basic.py", "entry": "/admin/warehouses"},
]


def collect_data():
    """从 allure-results 汇总看板所需数据（供看板和服务共用）。"""
    cases = []
    for f in RESULTS.glob("*-result.json"):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        labels = {x.get("name"): x.get("value", "") for x in d.get("labels", [])}
        msg = ""
        if d.get("status") != "passed" and d.get("statusDetails"):
            msg = d["statusDetails"].get("message", "") or ""
        shot = ""
        for att in d.get("attachments", []):
            if "png" in (att.get("type") or ""):
                shot = att.get("source", "")
                break
        cases.append({
            "status": d.get("status", "unknown"),
            "module": labels.get("feature", "未分类"),
            "name": d.get("name", ""),
            "duration": max(0, (d.get("stop", 0) - d.get("start", 0)) / 1000),
            "error": msg[:400],
            "screenshot": shot,
        })
    cases.sort(key=lambda x: (x["module"], x["name"]))

    per = {}
    for c in cases:
        m = per.setdefault(c["module"], {"total": 0, "passed": 0})
        m["total"] += 1
        if c["status"] == "passed":
            m["passed"] += 1
    modules = [
        {"name": name, "total": v["total"], "passed": v["passed"]}
        for name, v in sorted(per.items())
    ]
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "passed")
    failed = sum(1 for c in cases if c["status"] in ("failed", "broken"))
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "rate": round(passed / total * 100, 1) if total else 0,
        "modules": modules,
        "cases": cases,
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


HTML = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>自动化测试可视化看板</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Microsoft YaHei",-apple-system,sans-serif;background:#f4f6f9;color:#1f2933;padding:28px}
.wrap{max-width:1180px;margin:0 auto}
h1{font-size:26px;margin-bottom:4px}
.sub{color:#7b8794;font-size:13px;margin-bottom:24px}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}
.card{background:#fff;border-radius:12px;padding:20px;box-shadow:0 2px 10px rgba(0,0,0,.05);text-align:center}
.card .num{font-size:34px;font-weight:700}
.card .lbl{color:#7b8794;font-size:13px;margin-top:6px}
.panel{background:#fff;border-radius:12px;padding:22px;margin-bottom:20px;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.panel h2{font-size:17px;margin-bottom:14px}
.panel-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;gap:12px;flex-wrap:wrap}
.run-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.run-btn{border:1px solid #d2d9e3;background:#f8fafc;border-radius:9px;padding:13px 12px;cursor:pointer;
 text-align:left;font-size:14px;color:#1f2933;transition:.15s;font-family:inherit}
.run-btn:hover:not(:disabled){border-color:#1565c0;background:#e8f1fd;transform:translateY(-1px)}
.run-btn:disabled{opacity:.55;cursor:not-allowed}
.run-btn b{display:block;font-size:14px;margin-bottom:3px}
.run-btn small{color:#7b8794;font-size:11px}
.run-btn.all{background:#1565c0;border-color:#1565c0;color:#fff}
.run-btn.all small{color:#cfe0f7}
.run-btn.all:hover:not(:disabled){background:#0d47a1;border-color:#0d47a1}
.status{margin-top:16px;padding:12px 14px;border-radius:8px;background:#f7f9fc;font-size:13px;color:#52606d;display:none}
.status.show{display:block}
.status.running{background:#e8f1fd;color:#0d47a1}
.status.done{background:#e8f5e9;color:#2e7d32}
.status.error{background:#ffebee;color:#c62828}
.status.stopped{background:#fff8e1;color:#b45309}
pre.log{margin-top:10px;max-height:210px;overflow:auto;background:#1e2430;color:#d7e2f0;border-radius:8px;
 padding:12px;font-size:12px;line-height:1.6;white-space:pre-wrap;word-break:break-all;display:none}
pre.log.show{display:block}
.tools{font-size:13px;color:#52606d;display:flex;gap:14px;align-items:center;flex-wrap:wrap}
.tools a{color:#1565c0;text-decoration:none}
.allure-link{display:inline-flex;align-items:center;gap:8px;padding:7px 13px;border-radius:8px;
 background:#1565c0;color:#fff!important;font-weight:600;border:1px solid #1565c0;transition:.15s}
.allure-link:hover{background:#0d47a1;border-color:#0d47a1;text-decoration:none!important}
.allure-badge{font-size:10px;letter-spacing:.5px;padding:2px 6px;border-radius:4px;background:rgba(255,255,255,.22)}
.allure-sub{font-size:11px;font-weight:400;color:#cfe0f7}
.allure-newtab{font-size:12px;color:#1565c0;text-decoration:none;border-bottom:1px dashed #90b4e6}
.allure-newtab:hover{text-decoration:none;color:#0d47a1}
.auto-open{display:inline-flex;align-items:center;gap:5px;font-size:12px;color:#52606d;cursor:pointer;user-select:none}
.auto-open input{accent-color:#1565c0;cursor:pointer}
.ver{font-size:11px;color:#1565c0;background:#e8f1fd;padding:1px 6px;border-radius:4px;margin-left:6px}
.allure-modal{position:fixed;inset:0;z-index:99999;background:rgba(15,23,42,.55);display:none;flex-direction:column}
.allure-modal.show{display:flex}
.allure-modal-bar{height:48px;background:#1e293b;color:#fff;display:flex;align-items:center;
 gap:12px;padding:0 16px;font-size:14px;font-weight:600;flex:none}
.allure-modal-bar a{color:#93c5fd;font-size:12px;text-decoration:none;padding:5px 10px;border:1px solid #475569;border-radius:6px}
.allure-modal-bar a:hover{background:#334155}
.allure-modal-bar .close{margin-left:auto;cursor:pointer;background:#c62828;border:none;color:#fff;
 font:inherit;font-size:13px;padding:6px 14px;border-radius:6px}
.allure-modal iframe{flex:1;width:100%;height:100%;border:0;background:#fff}
.allure-modal-note{font-size:11px;color:#fca5a5;margin-left:12px}
.speed{display:flex;align-items:center;gap:8px;margin-bottom:14px;font-size:13px;color:#52606d;flex-wrap:wrap}
.speed select{font-family:inherit;font-size:13px;padding:6px 10px;border:1px solid #d2d9e3;
 border-radius:7px;background:#fff;color:#1f2933;cursor:pointer}
.speed-hint{color:#7b8794;font-size:12px;flex:1}
.stop-btn{font-family:inherit;font-size:13px;font-weight:600;padding:7px 14px;border-radius:7px;
 border:1px solid #c62828;background:#c62828;color:#fff;cursor:pointer;transition:.15s}
.stop-btn:hover:not(:disabled){background:#a61c1c;border-color:#a61c1c}
.stop-btn:disabled{opacity:.45;cursor:not-allowed;background:#e57373;border-color:#e57373}
.mail-btn{font-family:inherit;font-size:13px;font-weight:600;padding:7px 14px;border-radius:7px;
 border:1px solid #1565c0;background:#fff;color:#1565c0;cursor:pointer;transition:.15s}
.mail-btn:hover:not(:disabled){background:#e8f1fd}
.mail-btn:disabled{opacity:.5;cursor:wait}
.mail-tip{font-size:12px;color:#7b8794}
.mail-tip.ok{color:#2e7d32}.mail-tip.bad{color:#c62828}
.tools a:hover{text-decoration:underline}
.mod{margin-bottom:14px}
.mod-head{display:flex;justify-content:space-between;margin-bottom:6px;font-size:14px}
.mod-name{font-weight:600}
.mod-meta{color:#7b8794;font-size:12px}
.bar{height:10px;background:#eef1f5;border-radius:6px;overflow:hidden}
.bar-fill{height:100%;border-radius:6px;transition:width .6s;background:#2e7d32}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid #eef1f5;vertical-align:top}
th{color:#7b8794;font-weight:600;background:#fafbfc}
.badge{display:inline-block;padding:3px 10px;border-radius:12px;font-size:12px;font-weight:600}
.ok{background:#e8f5e9;color:#2e7d32}.bad{background:#ffebee;color:#c62828}.skip{background:#fff8e1;color:#ef6c00}
.mod-col{color:#52606d}.err{color:#c62828;font-size:12px;margin-top:4px;max-width:460px}
a{color:#1565c0;text-decoration:none}
</style></head><body>
<div class="wrap">
  <h1>自动化测试可视化看板</h1>
  <div class="sub">Selenium + PO 模式 · 数据驱动 · 结果生成时间 <span id="generated">__GENERATED__</span><span class="ver">v4 · 自动报告 + 邮件通知</span></div>

  <div class="panel">
    <div class="panel-head">
      <h2>主动测试 · 按模块启动</h2>
      <div class="tools">
        <a class="allure-link" id="allure-link" href="allure-report/index.html" title="点击查看中文 Allure 详细报告">
          <span class="allure-badge">ALLURE</span>
          <span>查看 Allure 详细报告</span>
          <span class="allure-sub" id="allure-sub">中文详细报告 ↗</span>
        </a>
        <a class="allure-newtab" id="allure-newtab" href="allure-report/index.html" target="_blank" rel="noopener">新标签打开 ↗</a>
        <span id="server-tip">正在检测本地服务…</span>
      </div>
    </div>
    <div class="speed">
      <label for="speed">演示节奏：</label>
      <select id="speed">
        <option value="-1">极速（比原速更快）</option>
        <option value="0">原速（最快）</option>
        <option value="0.8" selected>慢速（推荐，看得清）</option>
        <option value="1.6">更慢（逐步演示）</option>
        <option value="2.5">超慢（教学演示）</option>
      </select>
      <span class="speed-hint">控制浏览器每次点击/输入后的停顿时间</span>
      <label class="auto-open"><input type="checkbox" id="auto-open" checked>完成后自动打开详细报告</label>
      <button class="stop-btn" id="stop-btn" disabled>■ 中途停止</button>
      <button class="mail-btn" id="mail-btn" type="button">✉ 发送测试报告邮件</button>
      <span class="mail-tip" id="mail-tip">正在检测邮件配置…</span>
    </div>
    <div class="run-grid" id="run-grid"></div>
    <div class="status" id="status"></div>
    <pre class="log" id="log"></pre>
  </div>

  <div class="cards">
    <div class="card"><div class="num" id="c-total">0</div><div class="lbl">用例总数</div></div>
    <div class="card"><div class="num" id="c-pass" style="color:#2e7d32">0</div><div class="lbl">通过</div></div>
    <div class="card"><div class="num" id="c-fail" style="color:#c62828">0</div><div class="lbl">失败/错误</div></div>
    <div class="card"><div class="num" id="c-rate" style="color:#1565c0">0%</div><div class="lbl">通过率</div></div>
  </div>
  <div class="panel">
    <h2>各模块通过率</h2>
    <div id="mods"></div>
  </div>
  <div class="panel">
    <h2>用例明细</h2>
    <table><thead><tr><th>状态</th><th>模块</th><th>用例</th><th>耗时</th><th>备注</th></tr></thead>
    <tbody id="cases"></tbody></table>
  </div>
</div>
<div class="allure-modal" id="allure-modal">
  <div class="allure-modal-bar">
    <span>Allure 详细报告（中文）</span>
    <span class="allure-modal-note" id="allure-modal-note"></span>
    <a id="allure-standalone" href="allure-report/index.html" target="_blank" rel="noopener">在新标签页打开 ↗</a>
    <button class="close" id="allure-close" type="button">关闭 ✕</button>
  </div>
  <div id="allure-frame-host" style="flex:1;display:flex;min-height:0">
    <iframe id="allure-frame" title="Allure 详细报告"></iframe>
  </div>
</div>
<script>
const MODULES = __MODULES__;
let DATA = __DATA__;
const API = location.protocol === 'http:' || location.protocol === 'https:'
  ? location.origin : 'http://127.0.0.1:8900';
let serverOK = false, timer = null, reconnectTimer = null;

function esc(s){return String(s == null ? '' : s).replace(/[&<>"']/g, c =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

let ALLURE_URL = 'allure-report/index.html';
function syncAllureLink(d){
  const link = document.getElementById('allure-link');
  const tab = document.getElementById('allure-newtab');
  const standalone = document.getElementById('allure-standalone');
  const sub = document.getElementById('allure-sub');
  // 本地服务 / 静态预览 / GitHub Pages 均指向可访问的绝对 Allure 地址
  const base = (location.protocol === 'http:' || location.protocol === 'https:')
    ? API : '';
  ALLURE_URL = base ? base + '/allure-report/index.html' : 'allure-report/index.html';
  link.href = ALLURE_URL;
  tab.href = ALLURE_URL;
  standalone.href = ALLURE_URL;
  if(d && d.total){
    sub.textContent = d.total + ' 用例 · 通过 ' + d.passed + ' · 中文详细报告 ↗';
  }
}

let allureOpenTimer = null;
function openAllure(e){
  if(e) e.preventDefault();
  const modal = document.getElementById('allure-modal');
  const host = document.getElementById('allure-frame-host');
  // 关键点：内嵌预览面板在 iframe 被置为 about:blank 后会失效，二次设置 src 不再渲染。
  // 因此每次打开都销毁旧 iframe、创建一个全新元素，保证重复打开/关闭始终有效。
  const old = document.getElementById('allure-frame');
  if(old) old.remove();
  const frame = document.createElement('iframe');
  frame.id = 'allure-frame';
  frame.title = 'Allure 详细报告';
  host.appendChild(frame);
  const note = document.getElementById('allure-modal-note');
  if(note) note.textContent = '';
  setStatus('正在打开 Allure 详细报告…', 'running');
  frame.onload = () => {
    frame.dataset.loaded = '1';
    setStatus('Allure 详细报告已打开，点右上角「关闭 ✕」或报告内「← 返回测试看板」返回', 'done');
  };
  frame.src = ALLURE_URL + '?t=' + Date.now();
  modal.classList.add('show');
  // 兜底：面板若仍未渲染 iframe，给出明确可点击的替代入口
  clearTimeout(allureOpenTimer);
  allureOpenTimer = setTimeout(() => {
    if(frame.isConnected && !frame.dataset.loaded && note){
      note.textContent = '加载较慢？点右上角「在新标签页打开 ↗」';
      setStatus('报告加载较慢，可点弹窗右上角「在新标签页打开 ↗」', 'error');
    }
  }, 5000);
}
function closeAllure(){
  clearTimeout(allureOpenTimer);
  // 只隐藏弹窗，不把 iframe 置为 about:blank，避免内嵌面板的 iframe 上下文被销毁
  document.getElementById('allure-modal').classList.remove('show');
  const note = document.getElementById('allure-modal-note');
  if(note) note.textContent = '';
}
window.addEventListener('message', e => {
  if(e.data && e.data.type === 'closeAllure') closeAllure();
});

function render(d){
  DATA = d;
  syncAllureLink(d);
  document.getElementById('generated').textContent = d.generated;
  document.getElementById('c-total').textContent = d.total;
  document.getElementById('c-pass').textContent = d.passed;
  document.getElementById('c-fail').textContent = d.failed;
  document.getElementById('c-rate').textContent = d.rate + '%';
  const mods = document.getElementById('mods');
  mods.innerHTML = d.modules.length ? d.modules.map(m => {
    const rate = m.total ? Math.round(m.passed / m.total * 100) : 0;
    return '<div class="mod"><div class="mod-head"><span class="mod-name">' + esc(m.name) +
      '</span><span class="mod-meta">' + m.passed + '/' + m.total + ' · ' + rate + '%</span></div>' +
      '<div class="bar"><div class="bar-fill" style="width:' + rate + '%"></div></div></div>';
  }).join('') : '<p style="color:#7b8794">暂无结果，请先运行测试</p>';
  document.getElementById('cases').innerHTML = d.cases.map(c => {
    const cls = c.status === 'passed' ? 'ok' : (c.status === 'skipped' ? 'skip' : 'bad');
    const label = c.status === 'passed' ? '通过' : c.status === 'skipped' ? '跳过' : '失败';
    let note = c.error ? '<div class="err">' + esc(c.error) + '</div>' : '';
    if (c.screenshot) note += '<a href="allure-results/' + esc(c.screenshot) +
      '" target="_blank">查看截图</a>';
    return '<tr><td><span class="badge ' + cls + '">' + label + '</span></td><td class="mod-col">' +
      esc(c.module) + '</td><td>' + esc(c.name) + '</td><td>' + c.duration.toFixed(2) +
      ' 秒</td><td>' + note + '</td></tr>';
  }).join('');
}

function setStatus(text, kind){
  const el = document.getElementById('status');
  el.textContent = text;
  el.className = 'status show' + (kind ? ' ' + kind : '');
}
function buttons(enabled){
  document.querySelectorAll('.run-btn').forEach(b => b.disabled = !enabled);
  document.getElementById('stop-btn').disabled = enabled || !serverOK;
}
async function stopRun(){
  const btn = document.getElementById('stop-btn');
  btn.disabled = true;
  setStatus('正在停止测试…', 'running');
  try{
    const r = await fetch(API + '/api/stop', {method:'POST'});
    const d = await r.json();
    if(!r.ok) throw new Error(d.error || '停止失败');
    if(!d.stopped) setStatus(d.message || '当前没有运行中的测试', 'stopped');
  }catch(e){
    setStatus('停止请求失败：' + e.message, 'error');
    btn.disabled = false;
  }
}
function initButtons(){
  document.getElementById('run-grid').innerHTML =
    MODULES.map(m => '<button class="run-btn" data-mods="' + m.key + '"><b>' + esc(m.name) +
      '</b><small>打开 ' + esc(m.entry) + ' 界面执行测试</small></button>').join('') +
    '<button class="run-btn all" data-mods="all"><b>全部模块</b><small>依次运行 ' + MODULES.length + ' 个模块</small></button>';
  document.querySelectorAll('.run-btn').forEach(b => b.addEventListener('click', () => run(b.dataset.mods)));
}

async function loadMailStatus(){
  const tip = document.getElementById('mail-tip');
  if(!tip) return;
  try{
    const r = await fetch(API + '/api/mail/status', {cache:'no-store'});
    if(!r.ok) throw new Error('bad status');
    const s = await r.json();
    if(s.configured){
      tip.className = 'mail-tip ok';
      tip.textContent = '✉ 已配置（' + esc(s.source) + ' → ' + esc(s.to.join(',')) + '），测试结束自动发信';
    }else{
      tip.className = 'mail-tip bad';
      tip.textContent = '✉ 未启用：缺少 ' + esc(s.missing.join('、')) + '（填 mail_config.local.json 即可）';
    }
  }catch(e){
    tip.className = 'mail-tip';
    tip.textContent = '✉ 邮件配置状态不可用（本地服务未连接）';
  }
}

async function sendMail(){
  const btn = document.getElementById('mail-btn');
  btn.disabled = true;
  setStatus('正在发送测试报告邮件…', 'running');
  try{
    const r = await fetch(API + '/api/mail', {method:'POST'});
    const d = await r.json();
    setStatus('[邮件] ' + (d.message || ''), d.ok ? 'done' : 'error');
  }catch(e){
    setStatus('邮件请求失败：' + e.message, 'error');
  }
  btn.disabled = false;
  await loadMailStatus();
}

async function refresh(){
  try{
    const r = await fetch(API + '/api/results', {cache:'no-store'});
    if(r.ok) render(await r.json());
  }catch(e){ /* 保留上次结果 */ }
}

async function probeServer(){
  try{
    const r = await fetch(API + '/api/modules', {cache:'no-store'});
    if(!r.ok) throw new Error('bad status');
    serverOK = true;
    if(reconnectTimer){ clearInterval(reconnectTimer); reconnectTimer = null; }
    const tip = document.getElementById('server-tip');
    tip.style.color = '';
    tip.textContent = '本地服务已连接，点击按钮即可启动测试';
    return true;
  }catch(e){
    serverOK = false;
    buttons(false);
    const tip = document.getElementById('server-tip');
    tip.style.color = '#c62828';
    tip.textContent = '本地服务未连接，正在自动重连…（或双击「启动看板服务.bat」）';
    if(!reconnectTimer) reconnectTimer = setInterval(probeServer, 2000);
    return false;
  }
}

function watchStatus(){
  const log = document.getElementById('log');
  log.classList.add('show');
  if(timer) clearInterval(timer);
  timer = setInterval(async () => {
    try{
      const r = await fetch(API + '/api/status', {cache:'no-store'});
      if(!r.ok) throw new Error('status ' + r.status);
      const s = await r.json();
      log.textContent = (s.log || []).join('\n');
      log.scrollTop = log.scrollHeight;
      if(!s.running){
        clearInterval(timer); timer = null; buttons(true);
        const job = s.job || {};
        const cls = job.returncode === -2 || s.stop_requested ? 'stopped'
          : (job.returncode === 0 ? 'done' : 'error');
        const mailPrefix = s.mail && s.mail.message
          ? (s.mail.ok ? '✓ 邮件已发送 · ' : '⚠ 邮件未发送（详见日志）· ') : '';
        const text = cls === 'stopped'
          ? mailPrefix + '已手动停止（中途终止）· ' + (job.finished || '') + '，已生成当前结果'
          : mailPrefix + '测试结束（退出码 ' + job.returncode + '）· ' + (job.finished || '') + '，统计已刷新';
        setStatus(text, cls);
        await refresh();
        await loadMailStatus();
        if(document.getElementById('auto-open').checked){
          setStatus(mailPrefix + (cls === 'stopped'
            ? '测试已停止，正在自动打开 Allure 详细报告…'
            : '测试完成，正在自动打开 Allure 详细报告…'), cls);
          setTimeout(openAllure, 900);
        }
      }
    }catch(e){
      clearInterval(timer); timer = null;
      setStatus('本地服务连接中断，正在自动重连…', 'error');
      await probeServer();
    }
  }, 800);
}

async function run(mods){
  if(!serverOK) return;
  buttons(false);
  const log = document.getElementById('log');
  log.textContent = ''; log.classList.add('show');
  setStatus('正在启动 ' + (mods === 'all' ? '全部模块' : '模块 ' + mods) + ' …', 'running');
  try{
    const delay = parseFloat(document.getElementById('speed').value) || 0;
    const r = await fetch(API + '/api/run', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({modules: mods === 'all' ? 'all' : mods, delay: delay})
    });
    const data = await r.json();
    if(!r.ok) throw new Error(data.error || '启动失败');
    setStatus('测试中，日志实时更新…（可点击「中途停止」随时终止）', 'running');
    watchStatus();
  }catch(e){
    buttons(true); setStatus('启动失败：' + e.message, 'error');
  }
}

(async function(){
  render(DATA);
  initButtons();
  document.getElementById('stop-btn').addEventListener('click', stopRun);
  document.getElementById('mail-btn').addEventListener('click', sendMail);
  document.getElementById('allure-link').addEventListener('click', openAllure);
  document.getElementById('allure-close').addEventListener('click', closeAllure);
  document.getElementById('allure-modal').addEventListener('click', e => {
    if(e.target.id === 'allure-modal') closeAllure();
  });
  if(await probeServer()){
    buttons(true);
    loadMailStatus();
    try{
      const s = await (await fetch(API + '/api/status', {cache:'no-store'})).json();
      if(s.running){
        buttons(false);
        setStatus('检测到已有测试正在运行，日志实时更新…（可点击「中途停止」）', 'running');
        watchStatus();
      }
    }catch(e){ /* 忽略状态恢复异常 */ }
  }
})();
</script></body></html>"""


def build():
    data = collect_data()
    doc = (HTML.replace("__GENERATED__", data["generated"])
               .replace("__MODULES__", json.dumps(MODULES, ensure_ascii=False))
          .replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print(f"看板已生成: {OUT}")
    print(f"用例 {data['total']} · 通过 {data['passed']} · 失败/错误 {data['failed']} · 通过率 {data['rate']}%")
    return data


if __name__ == "__main__":
    build()
