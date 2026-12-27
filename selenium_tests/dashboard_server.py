"""看板交互服务：为可视化看板提供「主动测试」能力。

启动：
  python dashboard_server.py            # 监听 127.0.0.1:8900
  python dashboard_server.py --open     # 同时打开浏览器
  python run.py serve                   # 等价入口

接口：
  GET  /                     看板页面
  GET  /dashboard.html       看板页面
  GET  /api/modules          模块清单
  GET  /api/results          最新 Allure 结果汇总
  GET  /api/status           运行状态 + 实时日志
  POST /api/run              启动指定模块（或 all）的测试
  GET  /allure-report/...    Allure 报告静态资源
  GET  /allure-results/...   附件（失败截图等）

服务仅绑定本机 127.0.0.1，同一时刻只允许一个测试任务。
"""
import json
import mimetypes
import os
import subprocess
import sys
import threading
import webbrowser
from collections import deque
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / "reports"
DASHBOARD = REPORTS / "dashboard.html"
RESULTS = REPORTS / "allure-results"
PORT = 8900

sys.path.insert(0, str(ROOT))
import report_viewer  # noqa: E402

MODULES = {m["key"]: m for m in report_viewer.MODULES}

_state_lock = threading.Lock()
_state = {
    "running": False,
    "job": None,          # {modules, started, finished, returncode}
    "log": deque(maxlen=400),
}


def _log(line):
    text = line.rstrip("\r\n")
    if text:
        with _state_lock:
            _state["log"].append(text)
    print(text, flush=True)


def _archive(directory):
    """把旧目录整体移到归档区（不删除文件，保留历史且避免批量删除拦截）。"""
    if not directory.exists():
        return
    archive_root = REPORTS / "_archive"
    archive_root.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        directory.rename(archive_root / f"{directory.name}_{stamp}")
    except OSError:
        pass


def _clear_results():
    _archive(RESULTS)
    RESULTS.mkdir(parents=True, exist_ok=True)


def _generate_report():
    """复用启动器的报告生成逻辑（Allure + 中文看板）。"""
    try:
        import run
        run.generate_report()
    except Exception as e:  # 报告失败不影响测试退出码
        _log(f"[报告生成失败] {e}")


def _execute(keys, delay=0.0):
    """后台线程：启动 pytest 并将输出实时写入日志缓冲。"""
    # 依赖自检：环境变化导致缺包时给出明确原因，避免"点了没反应"
    import importlib.util
    missing = [m for m in ("pytest", "selenium", "allure", "yaml")
               if importlib.util.find_spec(m) is None]
    if missing:
        now = datetime.now().strftime("%H:%M:%S")
        with _state_lock:
            _state["log"].clear()
            _state["job"] = {"modules": "依赖自检", "started": now,
                             "finished": now, "returncode": -1}
            _state["running"] = False
        _log("[环境错误] 当前 Python 缺少测试依赖：" + ", ".join(missing))
        _log("[环境错误] 解释器：" + sys.executable)
        _log(">>> 请在 selenium_tests 目录执行：python -m pip install -r requirements.txt，然后重启看板服务")
        return
    files = [MODULES[k]["file"] for k in keys if k in MODULES]
    targets = [f"testcases/{f}" for f in files]
    label = "全部模块" if len(keys) == len(MODULES) else "、".join(MODULES[k]["name"] for k in keys)
    _clear_results()
    with _state_lock:
        _state["job"] = {"modules": label, "started": datetime.now().strftime("%H:%M:%S"),
                         "finished": "", "returncode": None}
        _state["log"].clear()
    entries = [MODULES[k]["entry"] for k in keys if k in MODULES]
    _log(f">>> 开始测试：{label}")
    _log(f">>> 启动可见浏览器，进入界面：{', '.join(entries)}")
    _log(f">>> 演示节奏：{'原速' if delay <= 0 else f'每步停顿 {delay:g} 秒'}")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    # 看板按钮触发时以有界面模式运行，浏览器会被打开并进入对应模块页面
    env["UI_HEADLESS"] = "0"
    env["UI_STEP_DELAY"] = str(delay)
    cmd = [sys.executable, "-u", "-m", "pytest", *targets,
           f"--alluredir={RESULTS}", "-v"]
    try:
        proc = subprocess.Popen(cmd, cwd=str(ROOT), env=env, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                errors="replace", bufsize=1)
        for line in proc.stdout:
            _log(line)
        code = proc.wait()
    except Exception as e:
        _log(f"[启动失败] {e}")
        code = -1
    _log(f">>> 测试结束，退出码 {code}，正在生成可视化报告 …")
    _generate_report()
    with _state_lock:
        if _state["job"]:
            _state["job"]["finished"] = datetime.now().strftime("%H:%M:%S")
            _state["job"]["returncode"] = code
        _state["running"] = False
    _log(">>> 报告已更新，可刷新页面查看最新结果")


class Handler(BaseHTTPRequestHandler):
    server_version = "TestDashboard/1.0"

    def log_message(self, fmt, *args):
        pass  # 静默 HTTP 访问日志

    def _send(self, status, body, content_type="application/json; charset=utf-8", extra=None):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode("utf-8")
        elif isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self._send(204, b"")

    def do_GET(self):
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        try:
            if path in ("/", "/dashboard.html"):
                if not DASHBOARD.exists():
                    report_viewer.build()
                self._send(200, DASHBOARD.read_text(encoding="utf-8"),
                           "text/html; charset=utf-8")
                return
            if path == "/api/modules":
                self._send(200, list(report_viewer.MODULES))
                return
            if path == "/api/results":
                self._send(200, report_viewer.collect_data())
                return
            if path == "/api/status":
                with _state_lock:
                    self._send(200, {"running": _state["running"],
                                     "job": _state["job"],
                                     "log": list(_state["log"])})
                return
            # 静态文件：Allure 报告与结果附件
            for prefix, base in (("/allure-report/", REPORTS / "allure-report"),
                                 ("/allure-results/", RESULTS),
                                 ("/screenshots/", ROOT / ".screenshots")):
                if path.startswith(prefix):
                    rel = path[len(prefix):]
                    target = (base / rel).resolve()
                    if not str(target).startswith(str(base.resolve())) or not target.is_file():
                        self._send(404, {"error": "文件不存在"})
                        return
                    ctype = mimetypes.guess_type(str(target))[0] or "application/octet-stream"
                    if "text" in ctype or ctype in ("application/javascript", "application/json"):
                        ctype += "; charset=utf-8"
                    self._send(200, target.read_bytes(), ctype)
                    return
            self._send(404, {"error": "未知接口"})
        except BrokenPipeError:
            pass
        except Exception as e:
            try:
                self._send(500, {"error": str(e)})
            except Exception:
                pass

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/run":
            self._send(404, {"error": "未知接口"})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except Exception:
            payload = {}
        mods = payload.get("modules", "all")
        if mods == "all" or str(mods).lower() == "all":
            keys = list(MODULES)
        else:
            keys = [x.strip() for x in str(mods).replace(",", " ").split() if x.strip()]
        invalid = [k for k in keys if k not in MODULES]
        if invalid:
            self._send(400, {"error": "无效模块编号：" + ", ".join(invalid)})
            return
        with _state_lock:
            if _state["running"]:
                self._send(409, {"error": "已有测试任务运行中，请等待结束后再启动"})
                return
            _state["running"] = True
        try:
            delay = max(0.0, float(payload.get("delay", 0.8)))
        except (TypeError, ValueError):
            delay = 0.8
        threading.Thread(target=_execute, args=(keys, delay), daemon=True).start()
        self._send(200, {"started": True, "modules": keys, "delay": delay})


def main(open_browser=False, port=PORT):
    if not DASHBOARD.exists():
        report_viewer.build()
    if open_browser:
        threading.Timer(1.2, lambda: webbrowser.open(f"http://127.0.0.1:{port}/")).start()
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"看板服务已启动：http://127.0.0.1:{port}/")
    print("按 Ctrl+C 停止服务")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
    finally:
        server.server_close()


if __name__ == "__main__":
    main(open_browser="--open" in sys.argv)
