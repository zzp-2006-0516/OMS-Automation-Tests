"""我的订单页 PO（普通用户视角）。"""
from selenium.webdriver.common.by import By
from common.base_page import BasePage
from pages.base import LayoutMixin


class MyOrdersPage(LayoutMixin, BasePage):
    URL = "/my-orders"

    def open(self):
        self.go(self.URL)
        return self

    def order_ids(self):
        import re
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="my-order-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def pending_order_ids(self):
        """返回可取消/付款的待付款订单 id（这些订单才有 cancel/pay 按钮）。"""
        import re
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="my-order-cancel-btn-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def status_of(self, order_id):
        return self.text(f"my-order-status-tag-{order_id}")

    def pay(self, order_id):
        self.click(f"my-order-pay-btn-{order_id}")
        return self

    def cancel(self, order_id):
        self.click(f"my-order-cancel-btn-{order_id}")
        self.confirm_dialog("确定取消")
        return self

    def open_detail(self, order_id):
        self.click(f"my-order-detail-btn-{order_id}")
        return self

    def detail_order_no(self):
        return self.text("detail-order-no")

    def close_detail(self):
        dlg = self.find("order-detail-dialog")
        btns = dlg.find_elements(By.CSS_SELECTOR, "button")
        for b in btns:
            if "关闭" in b.text or "取消" in b.text:
                b.click(); break
        return self

    def filter_by_status(self, text):
        self.select_option("my-orders-status-select", text)
        self.click("my-orders-search-btn")
        return self

    def is_on_page(self):
        return self.is_visible("my-orders-page", timeout=5)
