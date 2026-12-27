"""UI 自动化测试公共 fixtures（Playwright）。

运行前会自动：
1. 重置后端种子数据（调用 seed.py）；
2. 启动后端 Uvicorn（8000）与前端 Vite（5173），若端口已有服务则复用；
3. 每个用例使用全新浏览器上下文（localStorage 隔离）。

采用运行期动态导入 playwright，未安装时给出明确中文提示，
避免影响 backend/tests 下的单元/接口测试。
"""
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent          # backend/
PROJECT = ROOT.parent                                   # 项目根（含 frontend/）
FRONTEND = PROJECT / "frontend"
BACKEND = ROOT

BASE_URL = os.environ.get("UI_BASE_URL", "http://localhost:5173")


def _port_open(host: str, port: int) -> bool:
    """同时探测 IPv4 / IPv6：Vite 常绑定 localhost 的 IPv6 地址 [::1]。"""
    for family, addr in ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET6, "::1")):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as s:
                s.settimeout(0.5)
                if s.connect_ex((addr, port)) == 0:
                    return True
        except OSError:
            continue
    return False


def _wait_port(host: str, port: int, timeout: int = 60) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        if _port_open(host, port):
            return True
        time.sleep(0.5)
    return False


@pytest.fixture(scope="session", autouse=True)
def servers():
    """会话级：确保前后端服务可用（种子数据由用例级 fixture 重置）。"""
    procs = []

    # 后端
    if not _port_open("localhost", 8000):
        p = subprocess.Popen(
            [sys.executable, "main.py"], cwd=str(BACKEND),
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        procs.append(p)
        assert _wait_port("localhost", 8000), "后端服务启动失败（端口 8000）"

    # 3. 前端
    if not _port_open("localhost", 5173):
        npm = "npm.cmd" if os.name == "nt" else "npm"
        p = subprocess.Popen(
            [npm, "run", "dev", "--", "--host", "localhost"],
            cwd=str(FRONTEND), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        procs.append(p)
        assert _wait_port("localhost", 5173), "前端服务启动失败（端口 5173）"

    yield

    for p in procs:
        p.terminate()
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()


@pytest.fixture()
def page():
    """每个用例前重置种子数据 + 独立浏览器上下文，保证用例完全隔离。"""
    # 每个用例重建固定种子场景，避免后台数据被上一个用例修改
    subprocess.run([sys.executable, "seed.py"], cwd=str(BACKEND), check=True,
                   stdout=subprocess.DEVNULL)

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        pytest.fail("未安装 Playwright，请先执行：pip install playwright && playwright install chromium")

    with sync_playwright() as pw:
        # 通过 UI_CHANNEL 可指定系统浏览器（如 msedge / chrome），
        # 未设置时使用 Playwright 自带的 Chromium。
        channel = os.environ.get("UI_CHANNEL")
        launch_kwargs = {"headless": True}
        if channel:
            launch_kwargs["channel"] = channel
        browser = pw.chromium.launch(**launch_kwargs)
        context = browser.new_context(base_url=BASE_URL, viewport={"width": 1440, "height": 900})
        pg = context.new_page()
        yield pg
        context.close()
        browser.close()


def fill(page, testid: str, value: str):
    """Element Plus 输入框：data-testid 直接透传到 <input>，可直接使用。"""
    page.get_by_test_id(testid).fill(value)


def login(page, username: str, password: str):
    """通用登录动作：打开登录页 → 输入账号密码 → 提交 → 等待登录完成。"""
    page.goto("/login")
    fill(page, "username-input", username)
    fill(page, "password-input", password)
    page.get_by_test_id("login-submit-btn").click()
    # 等待离开登录页，确保 token 已写入、路由守卫放行后再继续
    page.wait_for_url(lambda url: "/login" not in url, timeout=15000)
