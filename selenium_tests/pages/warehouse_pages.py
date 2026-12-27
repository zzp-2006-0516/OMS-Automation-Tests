"""仓储管理页面对象：仓库、入库、出库、库存、报表（PO 模式）。"""
import re
from selenium.webdriver.common.by import By

from common.base_page import BasePage
from pages.base import LayoutMixin


class WarehousePage(LayoutMixin, BasePage):
    """仓库管理页。"""
    URL = "/admin/warehouses"

    def open(self):
        self.go(self.URL)
        return self

    def click_add(self):
        self.click("warehouse-add-btn")
        self.wait_visible("warehouse-dialog")
        return self

    def fill_form(self, code, name, location="", capacity=0, status="enabled"):
        self.type_text("warehouse-code-input", code)
        self.type_text("warehouse-name-input", name)
        if location:
            self.type_text("warehouse-location-input", location)
        self.number_input("warehouse-capacity-input", capacity)
        # 状态开关：默认 enabled，需要 disabled 时点击一次
        cur = self.find("warehouse-status-switch").get_attribute("class")
        if status == "disabled" and "is-checked" in (cur or ""):
            self.click("warehouse-status-switch")
        elif status == "enabled" and "is-checked" not in (cur or ""):
            self.click("warehouse-status-switch")
        return self

    def submit_dialog(self):
        self.click("warehouse-dialog-submit-btn")
        return self

    def add_warehouse(self, code, name, location="", capacity=0, status="enabled"):
        self.click_add().fill_form(code, name, location, capacity, status).submit_dialog()
        return self

    def search_by_name(self, name):
        self.type_text("warehouse-name-search-input", name)
        self.click("warehouse-search-btn")
        return self

    def search_by_code(self, code):
        self.type_text("warehouse-code-search-input", code)
        self.click("warehouse-search-btn")
        return self

    def reset_search(self):
        self.click("warehouse-reset-btn")
        return self

    def row_ids(self):
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="warehouse-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def codes_in_table(self):
        # 仓库编码在第 2 列
        return self.column_texts(2)

    def status_of(self, wid):
        return self.text(f"warehouse-status-tag-{wid}")

    def toggle_status(self, wid):
        self.click(f"warehouse-toggle-btn-{wid}")
        return self

    def delete_warehouse(self, wid):
        self.click(f"warehouse-delete-btn-{wid}")
        self.confirm_dialog()
        return self

    def is_on_page(self):
        return self.is_visible("warehouse-manage-page", timeout=5)


class InboundPage(LayoutMixin, BasePage):
    """入库管理页。"""
    URL = "/admin/inbound"

    def open(self):
        self.go(self.URL)
        return self

    def click_add(self):
        self.click("inbound-add-btn")
        self.wait_visible("inbound-dialog")
        return self

    def select_goods(self, option_text):
        self.select_option("inbound-goods-select", option_text)
        return self

    def select_warehouse(self, option_text):
        self.select_option("inbound-warehouse-select", option_text)
        return self

    def fill_quantity(self, qty):
        self.set_input("inbound-qty-input", qty)
        return self

    def fill_remark(self, remark):
        if remark:
            self.type_text("inbound-remark-input", remark)
        return self

    def submit_dialog(self):
        self.click("inbound-dialog-submit-btn")
        return self

    def add_inbound(self, goods, warehouse, qty, remark=""):
        self.click_add()
        if goods:
            self.select_goods(goods)
        if warehouse:
            self.select_warehouse(warehouse)
        if qty is not None:
            self.fill_quantity(qty)
        self.fill_remark(remark)
        self.submit_dialog()
        return self

    def cancel_dialog(self):
        self.click("inbound-dialog-cancel-btn")
        return self

    def search_by_keyword(self, keyword):
        self.type_text("inbound-keyword-search-input", keyword)
        self.click("inbound-search-btn")
        return self

    def reset_search(self):
        self.click("inbound-reset-btn")
        return self

    def filter_status(self, text):
        self.select_option("inbound-status-search-select", text)
        self.click("inbound-search-btn")
        return self

    def row_ids(self):
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="inbound-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def no_texts(self):
        # 入库单号在第 2 列
        return self.column_texts(2)

    def qty_texts(self):
        # 入库数量在第 5 列
        return self.column_texts(5)

    def delete_inbound(self, oid):
        self.click(f"inbound-delete-btn-{oid}")
        self.confirm_dialog()
        return self

    def dialog_visible(self):
        return self.is_visible("inbound-dialog", timeout=3)

    def is_on_page(self):
        return self.is_visible("inbound-manage-page", timeout=5)


class OutboundPage(LayoutMixin, BasePage):
    """出库管理页。"""
    URL = "/admin/outbound"

    def open(self):
        self.go(self.URL)
        return self

    def click_add(self):
        self.click("outbound-add-btn")
        self.wait_visible("outbound-dialog")
        return self

    def select_goods(self, option_text):
        self.select_option("outbound-goods-select", option_text)
        return self

    def select_warehouse(self, option_text):
        self.select_option("outbound-warehouse-select", option_text)
        return self

    def available_stock(self):
        return self.text("outbound-available-stock")

    def fill_quantity(self, qty):
        self.set_input("outbound-qty-input", qty)
        return self

    def fill_remark(self, remark):
        if remark:
            self.type_text("outbound-remark-input", remark)
        return self

    def submit_dialog(self):
        self.click("outbound-dialog-submit-btn")
        return self

    def add_outbound(self, goods, warehouse, qty, remark=""):
        self.click_add()
        if goods:
            self.select_goods(goods)
        if warehouse:
            self.select_warehouse(warehouse)
        if qty is not None:
            self.fill_quantity(qty)
        self.fill_remark(remark)
        self.submit_dialog()
        return self

    def search_by_keyword(self, keyword):
        self.type_text("outbound-keyword-search-input", keyword)
        self.click("outbound-search-btn")
        return self

    def reset_search(self):
        self.click("outbound-reset-btn")
        return self

    def filter_status(self, text):
        self.select_option("outbound-status-search-select", text)
        self.click("outbound-search-btn")
        return self

    def row_ids(self):
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="outbound-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def no_texts(self):
        return self.column_texts(2)

    def delete_outbound(self, oid):
        self.click(f"outbound-delete-btn-{oid}")
        self.confirm_dialog()
        return self

    def dialog_visible(self):
        return self.is_visible("outbound-dialog", timeout=3)

    def is_on_page(self):
        return self.is_visible("outbound-manage-page", timeout=5)


class InventoryPage(LayoutMixin, BasePage):
    """库存管理页。"""
    URL = "/admin/inventory"

    def open(self):
        self.go(self.URL)
        return self

    def search_by_goods(self, name):
        self.type_text("inventory-goods-search-input", name)
        self.click("inventory-search-btn")
        return self

    def filter_warehouse(self, option_text):
        self.select_option("inventory-warehouse-search-select", option_text)
        self.click("inventory-search-btn")
        return self

    def set_warning_only(self, checked=True):
        box = self.find("inventory-warning-checkbox")
        is_checked = "is-checked" in (box.get_attribute("class") or "")
        if checked != is_checked:
            box.click()
        return self

    def reset_search(self):
        self.click("inventory-reset-btn")
        return self

    def row_ids(self):
        ids = []
        for e in self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="inventory-status-tag-"]'):
            m = re.search(r"-(\d+)$", e.get_attribute("data-testid"))
            if m:
                ids.append(int(m.group(1)))
        return ids

    def goods_names(self):
        # 商品名称在第 2 列
        return self.column_texts(2)

    def qty_of(self, iid):
        return self.text(f"inventory-qty-{iid}")

    def status_of(self, iid):
        return self.text(f"inventory-status-tag-{iid}")

    def is_on_page(self):
        return self.is_visible("inventory-manage-page", timeout=5)


class ReportPage(LayoutMixin, BasePage):
    """报表分析页。"""
    URL = "/admin/report"

    def open(self):
        self.go(self.URL)
        return self

    def value_of(self, key):
        return self.text(f"report-value-{key}")

    def is_on_page(self):
        return self.is_visible("report-view-page", timeout=5)
