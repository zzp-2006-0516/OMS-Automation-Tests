"""测试模块 6：后台全部订单管理（数据驱动 + PO 模式）。
单独运行：python -m pytest testcases/test_06_admin_orders.py -s
"""
import pytest
import allure

from pages import LoginPage, AdminOrdersPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

STATUS_FILTERS = load_yaml("order_search_data.yaml")["status_filters"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


@allure.feature("后台订单管理模块")
@allure.story("订单查询与处理")
class TestAdminOrders:

    @allure.title("管理员登录后查看全部订单")
    def test_view_all_orders(self, driver):
        login_admin(driver)
        page = AdminOrdersPage(driver)
        page.open()
        assert page.is_on_page()
        assert len(page.order_ids()) > 0, "应存在订单"

    @allure.title("按状态筛选订单：{status}")
    @pytest.mark.parametrize("status", STATUS_FILTERS)
    def test_filter_by_status(self, driver, status):
        login_admin(driver)
        page = AdminOrdersPage(driver)
        page.open()
        page.filter_status(status)
        assert page.is_on_page()

    @allure.title("按用户名搜索订单")
    def test_search_by_user(self, driver):
        login_admin(driver)
        page = AdminOrdersPage(driver)
        page.open().search_by_user("user1")
        assert page.is_on_page()
        assert "user1" in page.driver.page_source

    @allure.title("查看订单详情")
    def test_order_detail(self, driver):
        login_admin(driver)
        page = AdminOrdersPage(driver)
        page.open()
        ids = page.order_ids()
        assert ids
        page.open_detail(ids[0])
        assert page.detail_order_no().startswith("ORD")
