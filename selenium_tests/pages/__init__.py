"""PO 页面对象包"""
from pages.login_page import LoginPage
from pages.register_page import RegisterPage
from pages.goods_list_page import GoodsListPage
from pages.cart_page import CartPage
from pages.my_orders_page import MyOrdersPage
from pages.admin_pages import AdminGoodsPage, AdminOrdersPage
from pages.warehouse_pages import WarehousePage, InboundPage, OutboundPage, InventoryPage, ReportPage

__all__ = [
    "LoginPage", "RegisterPage", "GoodsListPage", "CartPage",
    "MyOrdersPage", "AdminGoodsPage", "AdminOrdersPage",
    "WarehousePage", "InboundPage", "OutboundPage", "InventoryPage", "ReportPage",
]
