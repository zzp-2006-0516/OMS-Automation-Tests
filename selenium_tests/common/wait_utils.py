"""异步等待工具（工具类）：轮询等待条件成立。

用于替代测试脚本里的固定 sleep，兼容云端 CI（Linux runner、冷启动、
接口响应较慢）与本地环境之间的渲染速度差异，避免「请求还没回来就断言」
造成的偶发失败。用法与 ``test_10`` 模块的 ``wait_value`` 一致，但不改动
任何既有模块，仅供需要补强的用例按需引用。
"""
import time

from config.config import EXPLICIT_WAIT


def wait_until(predicate, timeout=None, interval=0.3, default=None):
    """轮询调用 ``predicate``，返回第一个真值；超时返回 ``default``。

    :param predicate: 无参可调用对象，返回真值表示条件满足；
                      内部抛出任何异常（如 StaleElementReferenceException）
                      均视为「尚未满足」，继续重试。
    :param timeout: 最长等待秒数，默认取全局 ``EXPLICIT_WAIT``。
    :param interval: 轮询间隔秒数。
    :param default: 超时后的返回值，便于交给原断言输出清晰的错误信息。
    """
    deadline = time.monotonic() + (EXPLICIT_WAIT if timeout is None else timeout)
    while True:
        try:
            value = predicate()
            if value:
                return value
        except Exception:
            pass
        if time.monotonic() >= deadline:
            return default
        time.sleep(interval)
