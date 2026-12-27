"""测试模块 5：后台商品管理（数据驱动 + PO 模式）。
单独运行：python -m pytest testcases/test_05_admin_goods.py -s
"""
import allure

from pages import LoginPage, AdminGoodsPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

DATA = load_yaml("goods_data.yaml")["new_goods"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


@allure.feature("后台商品管理模块")
@allure.story("商品增删改查")
class TestAdminGoods:

    @allure.title("管理员登录进入商品管理页")
    def test_admin_login(self, driver):
        login_admin(driver)
        page = AdminGoodsPage(driver)
        page.wait_url_contains("/admin/goods")
        assert page.is_on_page()

    @allure.title("新增商品并搜索验证")
    def test_add_and_search_goods(self, driver):
        login_admin(driver)
        page = AdminGoodsPage(driver)
        page.open()
        with allure.step("新增商品（数据驱动）"):
            page.add_goods(DATA["name"], DATA["category"], DATA["price"], DATA["stock"], DATA["description"])
        with allure.step("按名称搜索该商品"):
            page.search_by_name(DATA["name"])
        with allure.step("断言：新增商品出现在结果中"):
            assert DATA["name"] in page.driver.page_source

    @allure.title("切换商品上下架状态")
    def test_toggle_goods_status(self, driver):
        login_admin(driver)
        page = AdminGoodsPage(driver)
        page.open()
        ids = page.row_ids()
        assert ids, "应有商品"
        gid = ids[0]
        before = page.status_of(gid)
        with allure.step(f"切换商品 {gid} 状态"):
            page.toggle_status(gid)
        import time
        time.sleep(0.5)   # 等待状态刷新
        after = page.status_of(gid)
        assert after != before, f"状态应变化: {before} -> {after}"
