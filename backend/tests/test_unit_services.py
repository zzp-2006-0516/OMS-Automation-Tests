"""后端单元测试：直接调用 Service / DAO 层，验证业务规则与校验逻辑。

覆盖：认证（登录/注册）、商品（校验/上下架/删除引用）、
购物车（数量/上下架/勾选日志）、订单（库存扣减/归还/状态流转/订单号唯一）。
"""
import pytest

from app.core.constants import Role, GoodsStatus, OrderStatus
from app.dao import order_dao
from app.services import auth_service, goods_service, cart_service, order_service
from app.schemas.goods import GoodsCreate, GoodsUpdate
from app.utils.exceptions import BizException, ErrorCode
from app.models import OperationLog


# ============================ 认证服务 ============================
class TestAuthService:
    def test_login_success_admin(self, db):
        result = auth_service.login(db, "admin", "admin123")
        assert result["user"]["role"] == Role.ADMIN
        assert result["token_type"] == "bearer"
        assert result["access_token"]

    def test_login_success_user(self, db):
        result = auth_service.login(db, "user1", "user123")
        assert result["user"]["username"] == "user1"
        assert result["user"]["role"] == Role.USER

    def test_login_trims_username(self, db):
        result = auth_service.login(db, "  admin  ", "admin123")
        assert result["user"]["username"] == "admin"

    def test_login_wrong_password(self, db):
        with pytest.raises(BizException) as e:
            auth_service.login(db, "admin", "wrongpass")
        assert e.value.code == ErrorCode.PASSWORD_ERROR

    def test_login_user_not_found(self, db):
        with pytest.raises(BizException) as e:
            auth_service.login(db, "nobody", "123456")
        assert e.value.code == ErrorCode.USER_NOT_FOUND

    def test_register_success_defaults_to_user(self, db):
        result = auth_service.register(db, "newuser", "secret123", "secret123")
        assert result["user"]["role"] == Role.USER
        assert result["access_token"]

    @pytest.mark.parametrize("username,password,confirm,expect_code", [
        ("ab", "secret123", "secret123", ErrorCode.BAD_REQUEST),          # 用户名过短
        ("a" * 21, "secret123", "secret123", ErrorCode.BAD_REQUEST),      # 用户名过长
        ("bad-name!", "secret123", "secret123", ErrorCode.BAD_REQUEST),   # 非法字符
        ("validname", "12345", "12345", ErrorCode.BAD_REQUEST),           # 密码过短
        ("validname", "a" * 33, "a" * 33, ErrorCode.BAD_REQUEST),         # 密码过长
        ("validname", "secret123", "different", ErrorCode.BAD_REQUEST),   # 两次不一致
        ("user1", "secret123", "secret123", ErrorCode.USERNAME_EXISTS),   # 重复用户名
    ])
    def test_register_invalid(self, db, username, password, confirm, expect_code):
        with pytest.raises(BizException) as e:
            auth_service.register(db, username, password, confirm)
        assert e.value.code == expect_code


# ============================ 商品服务 ============================
class TestGoodsService:
    def test_list_only_on_shelf_for_normal_user(self, db):
        items, total = goods_service.list_goods(db, only_on_shelf=True)
        assert total == 8          # 10 件中 2 件下架
        assert all(i.status == GoodsStatus.ON for i in items)

    def test_list_all_for_admin(self, db):
        items, total = goods_service.list_goods(db)
        assert total == 10

    def test_fuzzy_search_by_name(self, db):
        items, total = goods_service.list_goods(db, name="键盘")
        assert total == 1
        assert items[0].name == "机械键盘"

    def test_create_goods_negative_stock(self, db):
        payload = GoodsCreate(name="测试商品", category="测试", price=10.0, stock=-1)
        with pytest.raises(BizException) as e:
            goods_service.create_goods(db, payload, "admin")
        assert e.value.code == ErrorCode.GOODS_STOCK_NEGATIVE

    def test_create_goods_negative_price(self, db):
        payload = GoodsCreate(name="测试商品", category="测试", price=-1.0, stock=10)
        with pytest.raises(BizException) as e:
            goods_service.create_goods(db, payload, "admin")
        assert e.value.code == ErrorCode.GOODS_PRICE_NEGATIVE

    def test_create_goods_invalid_status(self, db):
        payload = GoodsCreate(name="测试商品", category="测试", price=10.0, stock=1, status="bad")
        with pytest.raises(BizException) as e:
            goods_service.create_goods(db, payload, "admin")
        assert e.value.code == ErrorCode.BAD_REQUEST

    def test_create_goods_success_and_logged(self, db):
        payload = GoodsCreate(name="新商品", category="数码", price=99.0, stock=5)
        goods = goods_service.create_goods(db, payload, "admin")
        assert goods.id is not None
        assert db.query(OperationLog).filter_by(action="create_goods").count() >= 1

    def test_update_goods_negative_price(self, db, seeded):
        gid = seeded["goods"]["机械键盘"].id
        with pytest.raises(BizException) as e:
            goods_service.update_goods(db, gid, GoodsUpdate(price=-5.0), "admin")
        assert e.value.code == ErrorCode.GOODS_PRICE_NEGATIVE

    def test_get_off_shelf_detail_denied_for_user(self, db, seeded):
        gid = seeded["goods"]["笔记本电脑"].id
        with pytest.raises(BizException) as e:
            goods_service.get_goods_detail(db, gid, is_admin=False)
        assert e.value.code == ErrorCode.GOODS_OFF_SHELF

    def test_delete_goods_referenced_by_cart(self, db, seeded):
        gid = seeded["goods"]["机械键盘"].id
        with pytest.raises(BizException) as e:
            goods_service.delete_goods(db, gid, "admin")
        assert e.value.code == ErrorCode.GOODS_REFERENCED_BY_CART

    def test_delete_goods_referenced_by_order(self, db, seeded):
        gid = seeded["goods"]["降噪耳机"].id   # 已被已付款订单引用，且不在购物车
        with pytest.raises(BizException) as e:
            goods_service.delete_goods(db, gid, "admin")
        assert e.value.code == ErrorCode.GOODS_REFERENCED_BY_ORDER

    def test_delete_goods_success(self, db, seeded):
        gid = seeded["goods"]["USB集线器"].id  # 缺货且无引用
        goods_service.delete_goods(db, gid, "admin")
        assert db.query(OperationLog).filter_by(action="delete_goods").count() == 1

    def test_toggle_status(self, db, seeded):
        goods = goods_service.toggle_status(db, seeded["goods"]["机械键盘"].id, GoodsStatus.OFF, "admin")
        assert goods.status == GoodsStatus.OFF
        assert db.query(OperationLog).filter_by(action="toggle_goods_status").count() == 1


# ============================ 购物车服务 ============================
class TestCartService:
    def test_add_off_shelf_goods_rejected(self, db, seeded):
        gid = seeded["goods"]["笔记本电脑"].id
        with pytest.raises(BizException) as e:
            cart_service.add_to_cart(db, seeded["user1"].id, gid, 1, "user1")
        assert e.value.code == ErrorCode.CART_GOODS_OFF_SHELF

    @pytest.mark.parametrize("quantity,expect_code", [
        (0, ErrorCode.CART_QTY_INVALID),
        (-1, ErrorCode.CART_QTY_INVALID),
        (2, ErrorCode.CART_QTY_OVER_STOCK),   # 无线鼠标库存=1
    ])
    def test_add_invalid_quantity(self, db, seeded, quantity, expect_code):
        gid = seeded["goods"]["无线鼠标"].id
        with pytest.raises(BizException) as e:
            cart_service.add_to_cart(db, seeded["user1"].id, gid, quantity, "user1")
        assert e.value.code == expect_code

    def test_add_to_cart_merges_quantity(self, db, seeded):
        gid = seeded["goods"]["27寸显示器"].id
        cart_service.add_to_cart(db, seeded["user1"].id, gid, 2, "user1")
        item = cart_service.add_to_cart(db, seeded["user1"].id, gid, 3, "user1")
        assert item["quantity"] == 6      # 原有 1 + 2 + 3

    def test_add_existing_over_stock_rejected(self, db, seeded):
        gid = seeded["goods"]["无线鼠标"].id  # 已有 1 件，库存 1
        with pytest.raises(BizException) as e:
            cart_service.add_to_cart(db, seeded["user1"].id, gid, 1, "user1")
        assert e.value.code == ErrorCode.CART_QTY_OVER_STOCK

    def test_update_quantity_of_others_denied(self, db, seeded):
        cart_id = seeded["cart_items"][0].id
        with pytest.raises(BizException) as e:
            cart_service.update_quantity(db, cart_id, seeded["user2"].id, 3, "user2")
        assert e.value.code == ErrorCode.CART_ITEM_NOT_FOUND

    def test_select_item_writes_operation_log(self, db, seeded):
        """回归测试：勾选/取消勾选必须写操作日志（已修复缺陷）。"""
        cart_id = seeded["cart_items"][0].id
        cart_service.select_item(db, cart_id, seeded["user1"].id, False, "user1")
        assert db.query(OperationLog).filter_by(action="unselect_cart_item").count() == 1
        cart_service.select_item(db, cart_id, seeded["user1"].id, True, "user1")
        assert db.query(OperationLog).filter_by(action="select_cart_item").count() == 1

    def test_batch_delete(self, db, seeded):
        ids = [c.id for c in seeded["cart_items"]]
        count = cart_service.batch_delete(db, ids, seeded["user1"].id, "user1")
        assert count == 3


# ============================ 订单服务 ============================
class TestOrderService:
    def test_create_order_empty_selection(self, db, seeded):
        with pytest.raises(BizException) as e:
            order_service.create_order(db, seeded["user1"].id, [], "user1")
        assert e.value.code == ErrorCode.ORDER_NO_SELECTED

    def test_create_order_deducts_stock_and_clears_cart(self, db, seeded):
        goods = seeded["goods"]["机械键盘"]
        cart_item = seeded["cart_items"][0]      # 机械键盘 x2
        stock_before = goods.stock
        result = order_service.create_order(db, seeded["user1"].id, [cart_item.id], "user1")
        db.refresh(goods)
        assert result["status"] == OrderStatus.PENDING_PAID
        assert result["total_amount"] == round(299.0 * 2, 2)
        assert goods.stock == stock_before - 2
        from app.dao import cart_dao
        assert cart_dao.get_by_id(db, cart_item.id) is None  # 购物车项被清空
        assert db.query(OperationLog).filter_by(action="create_order").count() == 1

    def test_create_order_insufficient_stock(self, db, seeded):
        goods = seeded["goods"]["无线鼠标"]
        cart_item = seeded["cart_items"][1]
        goods.stock = 0                          # 制造下单时库存不足
        db.commit()
        with pytest.raises(BizException) as e:
            order_service.create_order(db, seeded["user1"].id, [cart_item.id], "user1")
        assert e.value.code == ErrorCode.ORDER_STOCK_INSUFFICIENT

    def test_create_order_off_shelf_goods(self, db, seeded):
        goods = seeded["goods"]["机械键盘"]
        goods.status = GoodsStatus.OFF
        db.commit()
        cart_item = seeded["cart_items"][0]
        with pytest.raises(BizException) as e:
            order_service.create_order(db, seeded["user1"].id, [cart_item.id], "user1")
        assert e.value.code == ErrorCode.ORDER_STOCK_INSUFFICIENT
        assert "已下架" in e.value.message

    def test_cancel_order_returns_stock(self, db, seeded):
        goods = seeded["goods"]["人体工学办公椅"]
        order = seeded["orders"][0]              # 待付款，办公椅 x2
        stock_before = goods.stock
        result = order_service.cancel_order(db, order.id, seeded["user1"].id, False, "user1")
        db.refresh(goods)
        assert result["status"] == OrderStatus.CANCELLED
        assert goods.stock == stock_before + 2
        assert db.query(OperationLog).filter_by(action="cancel_order").count() == 1

    def test_cancel_non_pending_order_rejected(self, db, seeded):
        order = seeded["orders"][1]              # 已付款
        with pytest.raises(BizException) as e:
            order_service.cancel_order(db, order.id, seeded["user1"].id, False, "user1")
        assert e.value.code == ErrorCode.ORDER_CANNOT_CANCEL

    def test_cancel_others_order_denied(self, db, seeded):
        order = seeded["orders"][0]              # user1 的订单
        with pytest.raises(BizException) as e:
            order_service.cancel_order(db, order.id, seeded["user2"].id, False, "user2")
        assert e.value.code == ErrorCode.ORDER_FORBIDDEN

    def test_pay_and_complete_order(self, db, seeded):
        order = seeded["orders"][0]
        paid = order_service.pay_order(db, order.id, seeded["user1"].id, False, "user1")
        assert paid["status"] == OrderStatus.PAID
        done = order_service.mark_completed(db, order.id, "admin")
        assert done["status"] == OrderStatus.COMPLETED

    def test_complete_non_paid_order_rejected(self, db, seeded):
        order = seeded["orders"][0]              # 待付款，不能直接完成
        with pytest.raises(BizException) as e:
            order_service.mark_completed(db, order.id, "admin")
        assert e.value.code == ErrorCode.ORDER_CANNOT_COMPLETE

    def test_order_no_is_unique_under_burst(self, db, seeded):
        """回归测试：极速连续生成 30 个订单号不得重复（已修复隐患）。"""
        from app.dao import cart_dao
        goods = seeded["goods"]["DDR5 内存条"]   # 库存充足（100）
        nos = []
        for _ in range(30):
            item = cart_dao.create(db, seeded["user1"].id, goods.id, 1)
            result = order_service.create_order(db, seeded["user1"].id, [item.id], "user1")
            nos.append(result["order_no"])
        assert len(set(nos)) == 30
