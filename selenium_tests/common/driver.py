"""浏览器驱动工厂：负责创建/管理 WebDriver，支持 Edge / Chrome，headless 可配。"""
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.edge.service import Service as EdgeService
from config.config import BROWSER, HEADLESS, WINDOW_W, WINDOW_H, IMPLICIT_WAIT
from common.logger import log


def _common_options(options):
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={WINDOW_W},{WINDOW_H}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-extensions")
    options.add_argument("--hide-scrollbars")
    return options


def create_driver():
    """按配置创建 WebDriver。优先使用系统浏览器 + Selenium Manager 自动匹配驱动。"""
    log.info(f"创建浏览器驱动: browser={BROWSER}, headless={HEADLESS}")
    if BROWSER == "chrome":
        opts = _common_options(ChromeOptions())
        driver = webdriver.Chrome(options=opts, service=ChromeService())
    elif BROWSER == "edge":
        opts = _common_options(EdgeOptions())
        driver = webdriver.Edge(options=opts, service=EdgeService())
    else:
        raise ValueError(f"不支持的浏览器: {BROWSER}（仅支持 edge / chrome）")
    driver.implicitly_wait(IMPLICIT_WAIT)
    driver.set_window_size(WINDOW_W, WINDOW_H)
    return driver
