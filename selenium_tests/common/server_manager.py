"""服务管理器：确保被测系统前后端可用、种子数据新鲜。

关键设计：后端与种子脚本必须在「后端自己的虚拟环境」中执行，
因为 fastapi/uvicorn/sqlalchemy 等依赖装在 backend/.venv，而不是测试环境。
本模块会自动探测正确的解释器，避免 ModuleNotFoundError 导致全量测试崩溃。
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

from config.config import BACKEND_DIR, FRONTEND_DIR, BACKEND_URL, BASE_URL, LOG_DIR
from common.logger import log

_procs = []


def _backend_python():
    """探测后端 Python 解释器：优先 backend/.venv，其次项目根 .venv，最后 sys.executable。"""
    candidates = [
        BACKEND_DIR / ".venv" / "Scripts" / "python.exe",   # Windows
        BACKEND_DIR / ".venv" / "bin" / "python",           # Linux / macOS
        BACKEND_DIR.parent / ".venv" / "Scripts" / "python.exe",
        BACKEND_DIR.parent / ".venv" / "bin" / "python",
    ]
    for c in candidates:
        if c.exists():
            log.info(f"后端解释器探测成功: {c}")
            return str(c)
    log.warning("未发现 backend/.venv，回退到当前解释器（可能因缺少依赖而启动失败）")
    return sys.executable


def port_open(host, port):
    """同时探测 IPv4/IPv6，Vite 常绑定 [::1]。"""
    for family, addr in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((addr, port)) == 0:
                    return True
        except OSError:
            continue
    return False


def _wait_port(port, timeout=90, proc=None):
    """等待端口就绪；若被监控进程提前退出，立即失败并读取日志。"""
    end = time.time() + timeout
    while time.time() < end:
        if port_open("localhost", port):
            return True
        if proc is not None and proc.poll() is not None:
            raise RuntimeError(
                f"服务进程提前退出（退出码 {proc.returncode}），请查看日志: {LOG_DIR / 'server_stdout.log'}"
            )
        time.sleep(0.5)
    raise RuntimeError(f"等待端口 {port} 超时（{timeout}s），请查看日志: {LOG_DIR / 'server_stdout.log'}")


def _log_handle(tag):
    """为子进程创建追加模式日志文件句柄，保留真实错误输出。"""
    path = LOG_DIR / f"server_{tag}.log"
    return open(path, "a", encoding="utf-8"), path


def reset_seed():
    """重置种子数据，保证每个模块断言场景固定（使用后端 venv 解释器）。

    极速档下 SQLite 偶发 UNIQUE 冲突会让 seed.py 退出码 1，进而使 1~2 条用例
    在 setup 阶段直接 ERROR。这里最多重试 3 次消除抖动，不改变任何业务断言。
    """
    py = _backend_python()
    for attempt in range(1, 4):
        log.info(f"重置种子数据 ...（第 {attempt} 次）")
        fh, path = _log_handle("seed")
        try:
            result = subprocess.run([py, "seed.py"], cwd=str(BACKEND_DIR), check=False,
                                    stdout=fh, stderr=subprocess.STDOUT, timeout=120)
        finally:
            fh.close()
        if result.returncode == 0:
            return
        if attempt < 3:
            log.warning(f"种子数据重置失败，稍后重试（日志: {path}）")
            time.sleep(0.6)
    raise RuntimeError(f"种子数据重置失败（退出码 {result.returncode}），日志: {path}")


def ensure_servers():
    """确保后端(8000)、前端(5173)服务可用，返回本次启动的进程列表。"""
    started = []
    py = _backend_python()

    if not port_open("localhost", 8000):
        log.info("启动后端服务 ...")
        fh, path = _log_handle("backend")
        p = subprocess.Popen([py, "main.py"], cwd=str(BACKEND_DIR),
                             stdout=fh, stderr=subprocess.STDOUT)
        started.append(p)
        try:
            _wait_port(8000, proc=p)
        except Exception:
            fh.flush()
            fh.close()
            raise
        log.info(f"后端服务已就绪: {BACKEND_URL}")

    if not port_open("localhost", 5173):
        log.info("启动前端服务 ...")
        npm = "npm.cmd" if os.name == "nt" else "npm"
        fh, path = _log_handle("frontend")
        p = subprocess.Popen([npm, "run", "dev", "--", "--host", "localhost"],
                             cwd=str(FRONTEND_DIR), stdout=fh, stderr=subprocess.STDOUT)
        started.append(p)
        try:
            _wait_port(5173, proc=p)
        except Exception:
            fh.flush()
            fh.close()
            raise
        log.info(f"前端服务已就绪: {BASE_URL}")
    return started


def stop_servers(procs):
    for p in procs:
        try:
            p.terminate()
            p.wait(timeout=8)
        except Exception:
            try:
                p.kill()
            except Exception:
                pass
