"""生成用于在线发布的静态站点（web_site/）。

特点：
- 单个 index.html 入口，内嵌全部测试数据，不依赖任何本地服务；
- 6 个模块按钮 + 全部按钮：点击筛选查看该模块用例明细与通过率；
- 附带完整中文 Allure 报告（allure-report/）与日志附件（allure-results/）；
- 顶部加入 WorkBuddy 匿名访问统计脚本。

用法：python build_web_site.py
"""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
SITE = ROOT / "web_site"

import report_viewer  # noqa: E402

# 已发布到公网的被测系统，用于在线看板上直达各模块界面
SYSTEM_BASE = "https://oms-order-system-96359.app.workbuddy.host"
SYSTEM_CODE = "MAEZ3IJ6OF"
SYSTEM = {"base": SYSTEM_BASE, "code": SYSTEM_CODE}

ANALYTICS = ('<script async src="https://cdn.jsdelivr.net/npm/@tencent-ai/'
             'workbuddy-analytics@latest/lib/analytics.global.js"></script>')

HTML = r"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>自动化测试可视化看板</title>
__ANALYTICS__
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:"Microsoft YaHei",-apple-system,sans-serif;background:#f4f6f9;color:#1f2933;padding:28px}
.wrap{max-width:1180px;margin:0 auto}
h1{font-size:26px;margin-bottom:4px}
.sub{color:#7b8794;font-size:13px;margin-bottom:14px}
.notice{background:#e8f1fd;border-left:4px solid #1565c0;color:#0d47a1;padding:12px 16px;
 border-radius:6px;font-size:13px;line-height:1.7;margin-bottom:22px}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}
.card{background:#fff;border-radius:12px;padding:20px;box-shadow:0 2px 10px rgba(0,0,0,.05);text-align:center}
.card .num{font-size:34px;font-weight:700}
.card .lbl{color:#7b8794;font-size:13px;margin-top:6px}
.panel{background:#fff;border-radius:12px;padding:22px;margin-bottom:20px;box-shadow:0 2px 10px rgba(0,0,0,.05)}
.panel h2{font-size:17px;margin-bottom:14px}
.panel-head{display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;gap:12px;flex-wrap:wrap}
.tools a{color:#1565c0;text-decoration:none;font-size:13px}
.tools a:hover{text-decoration:underline}
.run-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}
.run-btn{border:1px solid #d2d9e3;background:#f8fafc;border-radius:9px;padding:13px 12px;cursor:pointer;
 text-align:left;font-size:14px;color:#1f2933;transition:.15s;font-family:inherit}
.run-btn:hover{border-color:#1565c0;background:#e8f1fd;transform:translateY(-1px)}
.run-btn.active{background:#1565c0;border-color:#1565c0;color:#fff}
.run-btn.active small{color:#cfe0f7}
.run-btn b{display:block;font-size:14px;margin-bottom:3px}
.run-btn small{color:#7b8794;font-size:11px}
.run-btn.all{background:#1565c0;border-color:#1565c0;color:#fff}
.run-btn.all small{color:#cfe0f7}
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
.filter-tip{color:#1565c0;font-size:13px;margin-bottom:10px;display:none}
.filter-tip.show{display:block}
a{color:#1565c0;text-decoration:none}
.foot{color:#9aa5b1;font-size:12px;text-align:center;margin-top:8px}
.entries{display:flex;flex-wrap:wrap;gap:8px}
.entries a{display:inline-block;border:1px solid #d2d9e3;background:#fff;border-radius:8px;
 padding:8px 12px;font-size:13px;transition:.15s}
.entries a:hover{border-color:#1565c0;background:#e8f1fd}
.entries a.main{background:#1565c0;border-color:#1565c0;color:#fff}
.entries a.hot{background:#c62828;border-color:#c62828;color:#fff;font-weight:600}
.entries a.hot:hover{background:#a11c1c;border-color:#a11c1c}
.entries a:active{transform:translateY(1px)}
@media(max-width:760px){.cards{grid-template-columns:repeat(2,1fr)}.run-grid{grid-template-columns:repeat(2,1fr)}}
</style></head><body>
<div class="wrap">
  <h1>自动化测试可视化看板</h1>
  <div class="sub">商品订单管理系统 · Selenium + PO 模式 · 数据驱动 · 生成时间 __GENERATED__</div>
  <div class="notice">
    本页为<strong>在线展示版</strong>：点击任一<strong>模块按钮</strong>会打开被测系统对应界面，并筛选出该模块用例；
    点击「启动本地自动化测试」可进入能真实执行用例的本地看板。真正的自动化测试需在本机双击
    <code>启动看板服务.bat</code>（云端网页无法启动你电脑上的浏览器）。
  </div>

  <div class="panel">
    <div class="panel-head">
      <h2>被测系统在线入口</h2>
      <div class="tools"><span id="sys-host"></span></div>
    </div>
    <div class="entries" id="entries"></div>
    <div class="sub" style="margin:12px 0 0">点击直达已发布的被测系统对应界面（访问凭证已内置）；红色按钮打开本地测试看板，可执行真实自动化测试。</div>
  </div>

  <div class="cards">
    <div class="card"><div class="num" id="c-total">0</div><div class="lbl">用例总数</div></div>
    <div class="card"><div class="num" id="c-pass" style="color:#2e7d32">0</div><div class="lbl">通过</div></div>
    <div class="card"><div class="num" id="c-fail" style="color:#c62828">0</div><div class="lbl">失败/错误</div></div>
    <div class="card"><div class="num" id="c-rate" style="color:#1565c0">0%</div><div class="lbl">通过率</div></div>
  </div>

  <div class="panel">
    <div class="panel-head">
      <h2>按模块查看测试结果</h2>
      <div class="tools"><a href="allure-report/index.html" id="allure-link" target="_blank">查看 Allure 详细报告 ↗</a></div>
    </div>
    <div class="run-grid" id="run-grid"></div>
    <div class="filter-tip" id="filter-tip"></div>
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
  <div class="foot">自动化测试课程设计 · 测试报告在线展示</div>
</div>
<script>
const MODULES = __MODULES__;
const DATA = __DATA__;
const SYSTEM = __SYSTEM__;
let current = null;

const LOCAL_BOARD = 'http://127.0.0.1:8900/';
function sysUrl(entry){ return SYSTEM.base + entry + '?sharecode=' + encodeURIComponent(SYSTEM.code); }

// 预览面板是 iframe，target=_blank 常被拦截；iframe 内直接跳转，独立浏览器则开新标签
function openUrl(u){
  if(window.top !== window.self){ window.location.href = u; return; }
  var w = null;
  try { w = window.open(u, '_blank', 'noopener'); } catch(e) {}
  if(!w) window.location.href = u;
}
document.addEventListener('click', function(e){
  var a = (e.target && e.target.closest) ? e.target.closest('a[data-url]') : null;
  if(a){ e.preventDefault(); openUrl(a.getAttribute('data-url')); }
});

function esc(s){return String(s == null ? '' : s).replace(/[&<>"']/g, c =>
  ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}

function initButtons(){
  document.getElementById('run-grid').innerHTML =
    MODULES.map(m => '<button class="run-btn" data-mod="' + esc(m.name) + '"><b>' + esc(m.name) +
      '</b><small>进入 ' + esc(m.entry) + ' 界面 · ' + esc(m.file) + '</small></button>').join('') +
    '<button class="run-btn all active" data-mod=""><b>全部模块</b><small>查看所有用例</small></button>';
  document.querySelectorAll('.run-btn').forEach(b =>
    b.addEventListener('click', () => {
      const mod = b.dataset.mod;
      filter(mod);
      if(mod){
        const m = MODULES.find(x => x.name === mod);
        if(m) openUrl(sysUrl(m.entry));
      }
    }));
}

function initEntries(){
  document.getElementById('sys-host').textContent = SYSTEM.base;
  document.getElementById('entries').innerHTML =
    '<a class="hot" href="' + esc(LOCAL_BOARD) + '" data-url="' + esc(LOCAL_BOARD) +
      '">启动本地自动化测试（真实执行用例）↗</a>' +
    '<a class="main" href="' + esc(sysUrl('/')) + '" data-url="' + esc(sysUrl('/')) +
      '">打开系统首页 ↗</a>' +
    MODULES.map(m => '<a href="' + esc(sysUrl(m.entry)) + '" data-url="' + esc(sysUrl(m.entry)) + '">' +
      esc(m.name) + ' · ' + esc(m.entry) + ' ↗</a>').join('');
}

function filter(mod){
  current = mod || null;
  document.querySelectorAll('.run-btn').forEach(b =>
    b.classList.toggle('active', (b.dataset.mod || '') === (mod || '')));
  const tip = document.getElementById('filter-tip');
  if(mod){
    const m = MODULES.find(x => x.name === mod);
    tip.innerHTML = '正在查看【' + esc(mod) + '】的执行结果' + (m ? '（测试界面：' + esc(m.entry) + '）' : '') +
      ' · 点击"全部模块"返回' +
      (m ? ' · <a href="' + esc(sysUrl(m.entry)) + '" data-url="' + esc(sysUrl(m.entry)) +
        '">打开该模块被测界面 ↗</a>' : '');
    tip.classList.add('show');
  }else{
    tip.classList.remove('show');
  }
  render();
}

function render(){
  const d = DATA;
  document.getElementById('c-total').textContent = d.total;
  document.getElementById('c-pass').textContent = d.passed;
  document.getElementById('c-fail').textContent = d.failed;
  document.getElementById('c-rate').textContent = d.rate + '%';
  const mods = d.modules.filter(m => !current || m.name === current);
  document.getElementById('mods').innerHTML = mods.map(m => {
    const rate = m.total ? Math.round(m.passed / m.total * 100) : 0;
    return '<div class="mod"><div class="mod-head"><span class="mod-name">' + esc(m.name) +
      '</span><span class="mod-meta">' + m.passed + '/' + m.total + ' · ' + rate + '%</span></div>' +
      '<div class="bar"><div class="bar-fill" style="width:' + rate + '%"></div></div></div>';
  }).join('');
  const cases = d.cases.filter(c => !current || c.module === current);
  document.getElementById('cases').innerHTML = cases.map(c => {
    const cls = c.status === 'passed' ? 'ok' : (c.status === 'skipped' ? 'skip' : 'bad');
    const label = c.status === 'passed' ? '通过' : c.status === 'skipped' ? '跳过' : '失败';
    let note = c.error ? '<div class="err">' + esc(c.error) + '</div>' : '';
    return '<tr><td><span class="badge ' + cls + '">' + label + '</span></td><td class="mod-col">' +
      esc(c.module) + '</td><td>' + esc(c.name) + '</td><td>' + c.duration.toFixed(2) +
      ' 秒</td><td>' + note + '</td></tr>';
  }).join('');
}

// Allure 子页面需携带当前分享码才能访问
(function(){
  var m = location.search.match(/[?&]sharecode=([^&]+)/);
  if(m){
    var code = decodeURIComponent(m[1]);
    var u = 'allure-report/index.html?sharecode=' + encodeURIComponent(code);
    var a = document.getElementById('allure-link');
    a.href = u; a.setAttribute('data-url', u); a.removeAttribute('target');
  }
})();
initButtons();
initEntries();
render();
</script></body></html>"""


def build():
    data = report_viewer.collect_data()
    SITE.mkdir(parents=True, exist_ok=True)

    # 复制 Allure 报告与结果附件（不删除旧文件，避免批量删除拦截）
    for name in ("allure-report", "allure-results"):
        src = REPORTS / name
        if src.exists():
            shutil.copytree(src, SITE / name, dirs_exist_ok=True)

    doc = (HTML.replace("__ANALYTICS__", ANALYTICS)
               .replace("__GENERATED__", data["generated"])
               .replace("__MODULES__", json.dumps(report_viewer.MODULES, ensure_ascii=False))
               .replace("__SYSTEM__", json.dumps(SYSTEM, ensure_ascii=False))
               .replace("__DATA__", json.dumps(data, ensure_ascii=False)))
    (SITE / "index.html").write_text(doc, encoding="utf-8")
    print(f"在线站点已生成: {SITE / 'index.html'}")
    print(f"测试用例 {data['total']} · 通过 {data['passed']} · 通过率 {data['rate']}%")


if __name__ == "__main__":
    build()
