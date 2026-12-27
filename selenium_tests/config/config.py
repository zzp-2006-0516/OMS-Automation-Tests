"""全局配置：路径、服务地址、浏览器、测试账号等。"""
import os
from pathlib import Path

# selenium_tests 根目录
BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BASE_DIR.parent                       # 项目根（含 backend/ frontend/）
BACKEND_DIR = PROJECT_DIR / "backend"
FRONTEND_DIR = PROJECT_DIR / "frontend"

# 被测系统地址
BASE_URL = os.environ.get("UI_BASE_URL", "http://localhost:5173")
BACKEND_URL = "http://localhost:8000"

# 浏览器配置：默认使用系统 Edge（无需下载驱动），可选 chrome
BROWSER = os.environ.get("UI_BROWSER", "edge").lower()
HEADLESS = os.environ.get("UI_HEADLESS", "1") not in ("0", "false", "False")
WINDOW_W, WINDOW_H = 1440, 900
# 极速模式：比「原速」更快，压缩测试脚本内置等待与显式等待时间
TURBO = os.environ.get("UI_TURBO", "0") in ("1", "true", "True", "yes")
IMPLICIT_WAIT = 5 if TURBO else 10       # 隐式等待（秒）
EXPLICIT_WAIT = 12 if TURBO else 15      # 显式等待（秒）
# 演示节奏：每个关键操作后的停顿秒数（0=原速，0.8=慢速，1.6=更慢，2.5=超慢）
# 负值（UI_STEP_DELAY=-1）表示极速模式，由 conftest 压缩脚本内置 sleep
# 仅影响看板可视化测试，便于观察浏览器中的每一步操作
try:
    _raw_delay = float(os.environ.get("UI_STEP_DELAY", "0"))
except ValueError:
    _raw_delay = 0.0
STEP_DELAY = 0.0 if TURBO else max(0.0, _raw_delay)

# 报告 / 日志目录
REPORT_DIR = BASE_DIR / "reports"
ALLURE_RESULTS = REPORT_DIR / "allure-results"
LOG_DIR = BASE_DIR / "logs"
SCREENSHOT_DIR = REPORT_DIR / "screenshots"
DATA_DIR = BASE_DIR / "data"

for d in (REPORT_DIR, ALLURE_RESULTS, LOG_DIR, SCREENSHOT_DIR):
    d.mkdir(parents=True, exist_ok=True)

# 测试账号（与 seed.py 种子数据一致）
ACCOUNTS = {
    "admin": {"username": "admin", "password": "admin123", "role": "管理员"},
    "user1": {"username": "user1", "password": "user123", "role": "普通用户"},
    "user2": {"username": "user2", "password": "user123", "role": "普通用户"},
}
