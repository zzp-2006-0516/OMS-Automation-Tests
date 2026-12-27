"""测试模块 3：商品浏览（普通用户业务流程）。
单独运行：python -m pytest testcases/test_03_goods_browse.py -s
"""
import allure

from pages import LoginPage, GoodsListPage
from config.config import ACCOUNTS
from common.wait_utils import wait_until


@allure.feature("商品模块")
@allure.story("商品浏览与搜索")
class TestGoodsBrowse:

    def setup_method_login(self, driver):
        LoginPage(driver).open().login(ACCOUNTS["user1"]["username"], ACCOUNTS["user1"]["password"])

    @allure.title("登录后进入商品列表，展示商品卡片")
    def test_goods_list_display(self, driver):
        self.setup_method_login(driver)
        page = GoodsListPage(driver)
        with allure.step("断言：商品列表页可见且有商品"):
            assert page.is_on_page()
            assert page.goods_count() > 0, "应至少展示一个商品"
        with allure.step("断言：包含种子商品 DDR5 内存条"):
            assert any("DDR5" in n for n in page.card_names()), page.card_names()

    @allure.title("按商品名称搜索")
    def test_search_goods(self, driver):
        self.setup_method_login(driver)
        page = GoodsListPage(driver)
        with allure.step("搜索 DDR5"):
            page.search_by_name("DDR5")
        with allure.step("断言：搜索结果仅含匹配商品"):
            # 轮询等待搜索结果渲染完成，避免云端 CI 上读到刷新前的旧列表
            def matched_names():
                ns = [n for n in page.card_names() if n]   # 过滤空文本节点
                return ns if ns and all("DDR5" in n for n in ns) else None

            names = wait_until(matched_names, timeout=15)
            names = names or [n for n in page.card_names() if n]
            assert len(names) >= 1, names
            assert all("DDR5" in n for n in names), names

    @allure.title("搜索不存在的商品显示空状态")
    def test_search_no_result(self, driver):
        self.setup_method_login(driver)
        page = GoodsListPage(driver)
        page.search_by_name("不存在的商品XYZ")
        # 轮询等待空状态出现（原断言不变）
        wait_until(lambda: page.goods_count() == 0, timeout=15)
        assert page.is_empty()
