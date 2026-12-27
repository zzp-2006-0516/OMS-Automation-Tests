"""Selenium 测试全局 fixtures。
- session 级：确保前后端服务可用；
- 函数级：每个用例重置种子数据 + 独立浏览器 + 失败自动截图并附到 Allure 报告。
"""
import time

import pytest
import allure

from config.config import TURBO
from common.driver import create_driver
from common.server_manager import ensure_servers, stop_servers, reset_seed
from common.logger import log

if TURBO:
    # 极速模式：压缩测试脚本中已有的固定 sleep（如 0.5s -> 0.125s），
    # 配合缩短的显式/隐式等待，实现比「原速」更快的整体执行速度。
    _orig_sleep = time.sleep

    def _fast_sleep(seconds):
        if seconds and seconds >= 0.1:
            return _orig_sleep(max(0.03, seconds * 0.25))
        return _orig_sleep(seconds)

    time.sleep = _fast_sleep
    log.info("[极速模式] 已启用：内置等待压缩至 25%，比原速更快")


@pytest.fixture(scope="session", autouse=True)
def services():
    started = ensure_servers()
    yield
    stop_servers(started)


@pytest.fixture()
def driver(request):
    """每个用例：重置种子数据 + 全新浏览器实例。"""
    reset_seed()
    d = create_driver()
    log.info(f"用例开始: {request.node.name}")
    yield d
    try:
        d.quit()
    except Exception:
        pass


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """失败用例自动截图并附加到 Allure 报告。"""
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        d = item.funcargs.get("driver")
        if d:
            try:
                from config.config import SCREENSHOT_DIR
                name = f"FAILED_{item.nodeid.replace('/', '_').replace('::', '_')}"
                path = SCREENSHOT_DIR / f"{name}.png"
                d.save_screenshot(str(path))
                allure.attach.file(str(path), name="失败截图", attachment_type=allure.attachment_type.PNG)
                allure.attach(d.page_source if hasattr(d, "page_source") else "",
                              name="页面源码", attachment_type=allure.attachment_type.HTML)
            except Exception as e:
                log.warning(f"失败截图失败: {e}")
