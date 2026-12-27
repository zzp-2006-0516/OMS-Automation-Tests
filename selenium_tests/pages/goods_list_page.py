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
        self.type_text("goods-list-name-input", name)
        self.click("goods-list-search-btn")
        import time
        time.sleep(0.6)   # 等待列表异步刷新，避免 StaleElement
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
