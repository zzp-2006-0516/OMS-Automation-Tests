"""Selenium 测试全局 fixtures。
- session 级：确保前后端服务可用；
- 函数级：每个用例重置种子数据 + 独立浏览器 + 失败自动截图并附到 Allure 报告。
"""
import pytest
import allure

from common.driver import create_driver
from common.server_manager import ensure_servers, stop_servers, reset_seed
from common.logger import log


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
