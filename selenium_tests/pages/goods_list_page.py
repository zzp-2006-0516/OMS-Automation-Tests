"""商品列表页 PO（普通用户视角）。"""
from selenium.webdriver.common.by import By
from common.base_page import BasePage
from pages.base import LayoutMixin
from common.logger import log


class GoodsListPage(LayoutMixin, BasePage):
    URL = "/goods"

    def open(self):
        self.go(self.URL)
        return self

    def search_by_name(self, name):
        # 用 JS 设置并派发 input/change 事件：云端 CI 的 headless Chrome 下
        # send_keys 未必同步到 Vue 的 v-model（后端会收到 name= 的空参数）。
        self.set_input("goods-list-name-input", name)
        # 记录点击前的列表快照，用于判断异步刷新是否已完成
        before = [e.text.strip() for e in self.driver.find_elements(
            By.CSS_SELECTOR, '[data-testid^="goods-list-name-"]')]
        self.click("goods-list-search-btn")
        # 轮询等待列表异步刷新（替代固定 sleep），兼容云端 CI 较慢的接口响应
        from common.wait_utils import wait_until

        def refreshed():
            now = [e.text.strip() for e in self.driver.find_elements(
                By.CSS_SELECTOR, '[data-testid^="goods-list-name-"]')]
            if now != before:
                return True
            # 无结果时列表被空状态替换，元素数量归零
            return self.is_visible("goods-list-empty", timeout=0.5)

        wait_until(refreshed, timeout=15)
        return self

    def reset_search(self):
        self.click("goods-list-reset-btn")
        return self

    def goods_count(self):
        return len(self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="goods-list-name-"]'))

    def card_names(self):
        import time
        for _ in range(5):
            try:
                return [e.text.strip() for e in self.driver.find_elements(
                    By.CSS_SELECTOR, '[data-testid^="goods-list-name-"]')]
            except Exception:
                time.sleep(0.3)
        return []

    def add_to_cart_by_id(self, goods_id):
        self.click(f"goods-list-add-btn-{goods_id}")
        return self

    def goto_cart(self):
        self.click("goods-list-goto-cart-btn")
        return self

    def is_on_page(self):
        return self.is_visible("goods-list-page", timeout=5)

    def is_empty(self):
        return self.is_visible("goods-list-empty", timeout=2)
