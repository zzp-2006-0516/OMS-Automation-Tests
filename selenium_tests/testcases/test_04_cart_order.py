"""测试模块 4：购物车与下单（核心业务流程）。
单独运行：python -m pytest testcases/test_04_cart_order.py -s
"""
import time
import allure

from pages import LoginPage, GoodsListPage, CartPage, MyOrdersPage
from config.config import ACCOUNTS


def login_user(driver):
    LoginPage(driver).open().login(ACCOUNTS["user1"]["username"], ACCOUNTS["user1"]["password"])


@allure.feature("购物车与订单模块")
@allure.story("加购下单流程")
class TestCartOrder:

    @allure.title("加购商品 → 进入购物车 → 修改数量")
    def test_add_to_cart_and_change_qty(self, driver):
        login_user(driver)
        goods = GoodsListPage(driver)
        with allure.step("在商品列表加购第一个商品"):
            goods.add_to_cart_by_id(10)  # id=10 DDR5 内存条，库存充足
            goods.goto_cart()
        cart = CartPage(driver)
        with allure.step("断言：购物车含该商品"):
            assert cart.is_on_page()
            names = cart.goods_names()
            assert any("DDR5" in n for n in names), names
        with allure.step("修改数量为 2"):
            ids = cart.item_ids()
            cid = ids[0]
            cart.set_quantity(cid, 2)
            assert cart.quantity(cid) == "2"

    @allure.title("勾选商品提交订单 → 跳转到我的订单")
    def test_create_order(self, driver):
        login_user(driver)
        cart = CartPage(driver)
        with allure.step("打开购物车并勾选一行"):
            cart.open().select_row(0)
        with allure.step("提交订单"):
            cart.submit_order()
        orders = MyOrdersPage(driver)
        with allure.step("断言：进入我的订单页且订单数增加"):
            orders.wait_url_contains("/my-orders")
            assert orders.is_on_page()
            assert len(orders.order_ids()) > 0

    @allure.title("取消待付款订单 → 订单状态变更")
    def test_cancel_order(self, driver):
        login_user(driver)
        orders = MyOrdersPage(driver)
        with allure.step("打开我的订单，找到待付款订单"):
            orders.open()
            ids = orders.pending_order_ids()
            assert ids, "应存在待付款订单"
        oid = ids[0]
        with allure.step(f"取消订单 {oid}"):
            orders.cancel(oid)
        with allure.step("断言：订单状态显示为已取消"):
            time.sleep(0.5)
            status = orders.status_of(oid)
            assert "取消" in status, status
