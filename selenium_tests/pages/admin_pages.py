"""后台页面 PO：商品管理、全部订单。"""
from selenium.webdriver.common.by import By
from common.base_page import BasePage
from pages.base import LayoutMixin


class AdminGoodsPage(LayoutMixin, BasePage):
    URL = "/admin/goods"

    def open(self):
        self.go(self.URL)
        return self

    def click_add(self):
        self.click("goods-add-btn")
        self.wait_visible("goods-dialog")
        return self

    def fill_form(self, name, category, price, stock, description=""):
        self.type_text("goods-name-input", name)
        self.type_text("goods-category-input", category)
        self.number_input("goods-price-input", price)
        self.number_input("goods-stock-input", stock)
        if description:
            self.type_text("goods-description-input", description)
        return self

    def submit_dialog(self):
        self.click("goods-dialog-submit-btn")
        return self

    def add_goods(self, name, category, price, stock, description=""):
        self.click_add().fill_form(name, category, price, stock, description).submit_dialog()
        return self

    def search_by_name(self, name):
        self.type_text("goods-name-search-input", name)
        self.click("goods-search-btn")
        return self

    def reset_search(self):
        self.click("goods-reset-btn")
        return self

    def row_ids(self):
        import re
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="goods-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def toggle_status(self, goods_id):
        self.click(f"goods-toggle-btn-{goods_id}")
        return self

    def status_of(self, goods_id):
        return self.text(f"goods-status-tag-{goods_id}")

    def delete_goods(self, goods_id):
        self.click(f"goods-delete-btn-{goods_id}")
        self.confirm_dialog()
        return self

    def is_on_page(self):
        return self.is_visible("goods-manage-page", timeout=5)


class AdminOrdersPage(LayoutMixin, BasePage):
    URL = "/admin/orders"

    def open(self):
        self.go(self.URL)
        return self

    def search_by_no(self, order_no):
        self.type_text("all-orders-no-input", order_no)
        self.click("all-orders-search-btn")
        return self

    def search_by_user(self, username):
        self.type_text("all-orders-user-input", username)
        self.click("all-orders-search-btn")
        return self

    def reset_search(self):
        self.click("all-orders-reset-btn")
        return self

    def filter_status(self, text):
        self.select_option("all-orders-status-select", text)
        self.click("all-orders-search-btn")
        return self

    def order_ids(self):
        import re
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="all-order-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def complete(self, order_id):
        self.click(f"all-order-complete-btn-{order_id}")
        self.confirm_dialog("确定")
        return self

    def open_detail(self, order_id):
        self.click(f"all-order-detail-btn-{order_id}")
        return self

    def detail_order_no(self):
        """等待详情弹窗中的订单号加载完成（v-if 渲染 + 异步 API 返回）。"""
        from selenium.webdriver.support.ui import WebDriverWait
        from config.config import EXPLICIT_WAIT
        el = WebDriverWait(self.driver, EXPLICIT_WAIT).until(
            lambda d: next((
                e for e in d.find_elements(By.CSS_SELECTOR, '[data-testid="all-detail-order-no"]')
                if e.is_displayed() and e.text.strip().startswith("ORD")
            ), False)
        )
        return el.text.strip()

    def is_on_page(self):
        return self.is_visible("all-orders-page", timeout=5)
