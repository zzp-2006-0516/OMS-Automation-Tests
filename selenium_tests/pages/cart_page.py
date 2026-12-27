"""购物车页 PO。"""
from selenium.webdriver.common.by import By
from common.base_page import BasePage
from pages.base import LayoutMixin


class CartPage(LayoutMixin, BasePage):
    URL = "/cart"

    def open(self):
        self.go(self.URL)
        return self

    def is_empty(self):
        return self.is_visible("cart-empty", timeout=2)

    def goods_names(self):
        return [e.text.strip() for e in self.driver.find_elements(
            By.CSS_SELECTOR, '[data-testid^="cart-goods-name-"]')]

    def item_ids(self):
        import re
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="cart-goods-name-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def set_quantity(self, cart_id, qty):
        self.number_input(f"cart-qty-input-{cart_id}", qty)
        return self

    def quantity(self, cart_id):
        return self.number_value(f"cart-qty-input-{cart_id}")

    def select_row(self, index=0):
        self.check_row_checkbox(index)
        return self

    def selected_count(self):
        return self.text("cart-selected-count")

    def selected_total(self):
        return self.text("cart-selected-total")

    def delete_item(self, cart_id):
        self.click(f"cart-delete-btn-{cart_id}")
        return self

    def batch_delete(self):
        self.click("cart-batch-delete-btn")
        return self

    def submit_order(self):
        """打开确认弹窗（若有）并提交订单。"""
        self.click("cart-submit-order-btn")
        return self

    def is_on_page(self):
        return self.is_visible("cart-page", timeout=5)
