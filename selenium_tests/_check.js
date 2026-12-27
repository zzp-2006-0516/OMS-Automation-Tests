
const MODULES = [{"key": "1", "name": "登录模块", "file": "test_01_login.py", "entry": "/login"}, {"key": "2", "name": "注册模块", "file": "test_02_register.py", "entry": "/register"}, {"key": "3", "name": "商品浏览模块", "file": "test_03_goods_browse.py", "entry": "/"}, {"key": "4", "name": "购物车与下单模块", "file": "test_04_cart_order.py", "entry": "/cart"}, {"key": "5", "name": "后台商品管理模块", "file": "test_05_admin_goods.py", "entry": "/admin/goods"}, {"key": "6", "name": "后台订单管理模块", "file": "test_06_admin_orders.py", "entry": "/admin/orders"}];
const DATA = {"total": 24, "passed": 24, "failed": 0, "rate": 100.0, "modules": [{"name": "后台商品管理模块", "total": 3, "passed": 3}, {"name": "后台订单管理模块", "total": 6, "passed": 6}, {"name": "商品模块", "total": 3, "passed": 3}, {"name": "注册模块", "total": 4, "passed": 4}, {"name": "登录模块", "total": 5, "passed": 5}, {"name": "购物车与订单模块", "total": 3, "passed": 3}], "cases": [{"status": "passed", "module": "后台商品管理模块", "name": "切换商品上下架状态", "duration": 1.612, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台商品管理模块", "name": "新增商品并搜索验证", "duration": 2.717, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台商品管理模块", "name": "管理员登录进入商品管理页", "duration": 0.887, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "按状态筛选订单：已付款", "duration": 2.155, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "按状态筛选订单：已完成", "duration": 1.663, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "按状态筛选订单：待付款", "duration": 2.136, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "按用户名搜索订单", "duration": 1.105, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "查看订单详情", "duration": 1.16, "error": "", "screenshot": ""}, {"status": "passed", "module": "后台订单管理模块", "name": "管理员登录后查看全部订单", "duration": 1.511, "error": "", "screenshot": ""}, {"status": "passed", "module": "商品模块", "name": "按商品名称搜索", "duration": 1.555, "error": "", "screenshot": ""}, {"status": "passed", "module": "商品模块", "name": "搜索不存在的商品显示空状态", "duration": 1.565, "error": "", "screenshot": ""}, {"status": "passed", "module": "商品模块", "name": "登录后进入商品列表，展示商品卡片", "duration": 0.909, "error": "", "screenshot": ""}, {"status": "passed", "module": "注册模块", "name": "注册场景：两次密码不一致", "duration": 0.384, "error": "", "screenshot": ""}, {"status": "passed", "module": "注册模块", "name": "注册场景：合法信息注册成功", "duration": 0.918, "error": "", "screenshot": ""}, {"status": "passed", "module": "注册模块", "name": "注册场景：密码过短", "duration": 0.387, "error": "", "screenshot": ""}, {"status": "passed", "module": "注册模块", "name": "注册页跳转到登录页", "duration": 1.265, "error": "", "screenshot": ""}, {"status": "passed", "module": "登录模块", "name": "登录场景：不存在用户登录失败", "duration": 0.345, "error": "", "screenshot": ""}, {"status": "passed", "module": "登录模块", "name": "登录场景：普通用户登录", "duration": 0.875, "error": "", "screenshot": ""}, {"status": "passed", "module": "登录模块", "name": "登录场景：管理员账号登录", "duration": 0.895, "error": "", "screenshot": ""}, {"status": "passed", "module": "登录模块", "name": "登录场景：错误密码登录失败", "duration": 0.601, "error": "", "screenshot": ""}, {"status": "passed", "module": "登录模块", "name": "记住用户名功能", "duration": 12.151, "error": "", "screenshot": ""}, {"status": "passed", "module": "购物车与订单模块", "name": "加购商品 → 进入购物车 → 修改数量", "duration": 2.164, "error": "", "screenshot": ""}, {"status": "passed", "module": "购物车与订单模块", "name": "勾选商品提交订单 → 跳转到我的订单", "duration": 1.668, "error": "", "screenshot": ""}, {"status": "passed", "module": "购物车与订单模块", "name": "取消待付款订单 → 订单状态变更", "duration": 12.715, "error": "", "screenshot": ""}], "generated": "2026-12-13 18:51:32"};
const SYSTEM = {"base": "https://oms-order-system-96359.app.workbuddy.host", "code": "MAEZ3IJ6OF"};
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
