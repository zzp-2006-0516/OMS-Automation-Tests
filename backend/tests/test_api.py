"""接口自动化测试：基于 FastAPI TestClient，走完整 HTTP 请求链路。

无需启动 Uvicorn，直接验证路由 / 依赖注入 / 鉴权 / 统一响应格式 / 错误码。
所有用例共享测试库，与开发数据 oms.db 完全隔离。
"""
import pytest


def assert_ok(resp, message=None):
    """断言成功响应：HTTP 200 + code=200 + message。"""
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["code"] == 200, body
    if message is not None:
        assert body["message"] == message, body
    return body["data"]


def assert_biz_error(resp, code, message_part=None):
    """断言业务异常：code 为指定业务码，message 清晰可区分。"""
    body = resp.json()
    assert body["code"] == code, body
    assert body["data"] is None, body
    if message_part:
        assert message_part in body["message"], body
    return body


# ============================ 认证接口 ============================
class TestAuthAPI:
    def test_login_success(self, client):
        data = assert_ok(client.post("/api/auth/login", json={"username": "admin", "password": "admin123"}))
        assert data["user"]["role"] == "admin"
        assert data["access_token"]

    def test_login_wrong_password_distinct_message(self, client):
        resp = client.post("/api/auth/login", json={"username": "admin", "password": "bad"})
        assert_biz_error(resp, 4002, "密码错误")

    def test_login_unknown_user_distinct_message(self, client):
        resp = client.post("/api/auth/login", json={"username": "ghost", "password": "123456"})
        assert_biz_error(resp, 4001, "用户不存在")

    def test_me_requires_token(self, client):
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401
        assert_biz_error(resp, 401, "未登录")

    def test_me_bearer_token(self, client, admin_headers):
        data = assert_ok(client.get("/api/auth/me", headers=admin_headers))
        assert data["username"] == "admin"
        assert data["role"] == "admin"

    def test_invalid_token(self, client):
        resp = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid.token.here"})
        assert resp.status_code == 401
        assert_biz_error(resp, 4003, "登录已过期")

    def test_register_success_then_login(self, client, db):
        data = assert_ok(client.post("/api/auth/register", json={
            "username": "newbie", "password": "pass123456", "confirm_password": "pass123456",
        }, ))
        assert data["user"]["role"] == "user"
        assert_ok(client.post("/api/auth/login", json={"username": "newbie", "password": "pass123456"}))

    @pytest.mark.parametrize("payload,code,part", [
        ({"username": "user1", "password": "pass123456", "confirm_password": "pass123456"}, 4004, "已被注册"),
        ({"username": "ab", "password": "pass123456", "confirm_password": "pass123456"}, 400, "用户名长度"),
        ({"username": "validuser", "password": "12345", "confirm_password": "12345"}, 400, "密码长度"),
        ({"username": "validuser", "password": "pass123456", "confirm_password": "other12345"}, 400, "不一致"),
    ])
    def test_register_validation(self, client, payload, code, part):
        resp = client.post("/api/auth/register", json=payload)
        assert_biz_error(resp, code, part)

    def test_register_logged(self, client, db):
        from app.models import OperationLog
        client.post("/api/auth/register", json={
            "username": "loguser", "password": "pass123456", "confirm_password": "pass123456",
        })
        assert db.query(OperationLog).filter_by(action="register").count() == 1


# ============================ 商品接口 ============================
class TestGoodsAPI:
    def test_list_goods_pagination(self, client, admin_headers):
        data = assert_ok(client.get("/api/goods?page=1&page_size=5", headers=admin_headers))
        assert data["total"] == 10
        assert len(data["list"]) == 5
        assert data["page"] == 1 and data["page_size"] == 5

    def test_normal_user_sees_only_on_shelf(self, client, user_headers):
        data = assert_ok(client.get("/api/goods?page_size=100", headers=user_headers))
        assert data["total"] == 8
        assert all(i["status"] == "on" for i in data["list"])

    def test_fuzzy_search(self, client, admin_headers):
        data = assert_ok(client.get("/api/goods?name=键盘", headers=admin_headers))
        assert data["total"] == 1
        assert data["list"][0]["name"] == "机械键盘"

    def test_get_goods_detail(self, client, user_headers, seeded):
        gid = seeded["goods"]["机械键盘"].id
        data = assert_ok(client.get(f"/api/goods/{gid}", headers=user_headers))
        assert data["name"] == "机械键盘"

    def test_get_off_shelf_detail_denied_for_user(self, client, user_headers, seeded):
        gid = seeded["goods"]["笔记本电脑"].id
        resp = client.get(f"/api/goods/{gid}", headers=user_headers)
        assert_biz_error(resp, 4102, "已下架")

    def test_create_goods_admin(self, client, admin_headers):
        data = assert_ok(client.post("/api/goods", headers=admin_headers, json={
            "name": "接口新增商品", "category": "数码", "price": 12.5, "stock": 3,
        }), "商品新增成功")
        assert data["name"] == "接口新增商品"

    def test_create_goods_requires_admin(self, client, user_headers):
        resp = client.post("/api/goods", headers=user_headers, json={
            "name": "越权商品", "category": "数码", "price": 1, "stock": 1,
        })
        assert resp.status_code == 403
        assert_biz_error(resp, 403, "管理员权限")

    def test_create_goods_negative_stock(self, client, admin_headers):
        resp = client.post("/api/goods", headers=admin_headers, json={
            "name": "负库存", "category": "数码", "price": 1, "stock": -1,
        })
        assert_biz_error(resp, 4103, "库存不能为负数")

    def test_create_goods_negative_price(self, client, admin_headers):
        resp = client.post("/api/goods", headers=admin_headers, json={
            "name": "负价格", "category": "数码", "price": -1, "stock": 1,
        })
        assert_biz_error(resp, 4104, "单价不能为负数")

    def test_delete_referenced_goods(self, client, admin_headers, seeded):
        gid = seeded["goods"]["机械键盘"].id
        resp = client.delete(f"/api/goods/{gid}", headers=admin_headers)
        assert_biz_error(resp, 4105, "购物车引用")

    def test_toggle_status_and_verify(self, client, admin_headers, user_headers, seeded):
        gid = seeded["goods"]["27寸显示器"].id
        assert_ok(client.patch(f"/api/goods/{gid}/status", headers=admin_headers, json={"status": "off"}))
        resp = client.get(f"/api/goods/{gid}", headers=user_headers)
        assert_biz_error(resp, 4102, "已下架")


# ============================ 购物车接口 ============================
class TestCartAPI:
    def test_list_cart(self, client, user_headers):
        data = assert_ok(client.get("/api/cart", headers=user_headers))
        assert data["total"] == 3

    def test_add_off_shelf_rejected(self, client, user_headers, seeded):
        gid = seeded["goods"]["笔记本电脑"].id
        resp = client.post("/api/cart", headers=user_headers, json={"goods_id": gid, "quantity": 1})
        assert_biz_error(resp, 4202, "已下架")

    @pytest.mark.parametrize("quantity,code,part", [
        (0, 4204, "不能小于 1"),
        (2, 4203, "不能超过商品库存"),
    ])
    def test_add_quantity_validation(self, client, user_headers, seeded, quantity, code, part):
        gid = seeded["goods"]["无线鼠标"].id
        resp = client.post("/api/cart", headers=user_headers, json={"goods_id": gid, "quantity": quantity})
        assert_biz_error(resp, code, part)

    def test_add_to_cart_success(self, client, user_headers, seeded):
        gid = seeded["goods"]["降噪耳机"].id
        data = assert_ok(client.post("/api/cart", headers=user_headers,
                                     json={"goods_id": gid, "quantity": 2}), "已加入购物车")
        assert data["goods_id"] == gid and data["quantity"] == 2

    def test_update_quantity(self, client, user_headers, seeded):
        cart_id = seeded["cart_items"][0].id
        data = assert_ok(client.put(f"/api/cart/{cart_id}/quantity", headers=user_headers,
                                    json={"quantity": 3}))
        assert data["quantity"] == 3

    def test_select_item_logged(self, client, user_headers, db, seeded):
        """接口层验证勾选操作写入日志（已修复缺陷）。"""
        cart_id = seeded["cart_items"][0].id
        data = assert_ok(client.patch(f"/api/cart/{cart_id}/selected", headers=user_headers,
                                      json={"selected": False}))
        assert data["selected"] is False
        from app.models import OperationLog
        assert db.query(OperationLog).filter_by(action="unselect_cart_item").count() == 1

    def test_delete_cart_item(self, client, user_headers, seeded):
        cart_id = seeded["cart_items"][0].id
        assert_ok(client.delete(f"/api/cart/{cart_id}", headers=user_headers), "删除成功")
        data = assert_ok(client.get("/api/cart", headers=user_headers))
        assert data["total"] == 2

    def test_batch_delete(self, client, user_headers, seeded):
        ids = [c.id for c in seeded["cart_items"]]
        data = assert_ok(client.request("DELETE", "/api/cart", headers=user_headers, json={"ids": ids}))
        assert data["deleted"] == 3

    def test_cart_isolation_between_users(self, client, user2_headers):
        data = assert_ok(client.get("/api/cart", headers=user2_headers))
        assert data["total"] == 0   # user2 购物车为空


# ============================ 订单接口 ============================
class TestOrderAPI:
    def test_create_order_and_stock_deducted(self, client, user_headers, seeded, db):
        cart_item = seeded["cart_items"][0]      # 机械键盘 x2
        before = seeded["goods"]["机械键盘"].stock
        data = assert_ok(client.post("/api/orders", headers=user_headers,
                                     json={"cart_item_ids": [cart_item.id]}), "订单生成成功")
        assert data["status"] == "pending_paid"
        assert data["total_amount"] == 598.0
        db.refresh(seeded["goods"]["机械键盘"])
        assert seeded["goods"]["机械键盘"].stock == before - 2

    def test_create_order_empty_selection(self, client, user_headers):
        resp = client.post("/api/orders", headers=user_headers, json={"cart_item_ids": []})
        assert_biz_error(resp, 4302, "请先勾选")

    def test_create_order_insufficient_stock(self, client, user_headers, seeded, db):
        goods = seeded["goods"]["无线鼠标"]
        goods.stock = 0
        db.commit()
        resp = client.post("/api/orders", headers=user_headers,
                           json={"cart_item_ids": [seeded["cart_items"][1].id]})
        assert_biz_error(resp, 4303, "库存不足")

    def test_my_orders_and_status_filter(self, client, user_headers):
        data = assert_ok(client.get("/api/orders?status=pending_paid", headers=user_headers))
        assert data["total"] == 1

    def test_order_detail(self, client, user_headers, seeded):
        oid = seeded["orders"][0].id
        data = assert_ok(client.get(f"/api/orders/{oid}", headers=user_headers))
        assert len(data["items"]) >= 1

    def test_other_user_order_detail_denied(self, client, user2_headers, seeded):
        oid = seeded["orders"][0].id
        resp = client.get(f"/api/orders/{oid}", headers=user2_headers)
        assert_biz_error(resp, 4306, "无权查看")

    def test_cancel_order_returns_stock(self, client, user_headers, seeded, db):
        oid = seeded["orders"][0].id
        goods = seeded["goods"]["人体工学办公椅"]
        before = goods.stock
        data = assert_ok(client.post(f"/api/orders/{oid}/cancel", headers=user_headers), "订单已取消，库存已归还")
        assert data["status"] == "cancelled"
        db.refresh(goods)
        assert goods.stock == before + 2

    def test_cancel_non_pending_rejected(self, client, user_headers, seeded):
        oid = seeded["orders"][1].id
        resp = client.post(f"/api/orders/{oid}/cancel", headers=user_headers)
        assert_biz_error(resp, 4304, "仅待付款订单可以取消")

    def test_pay_order(self, client, user_headers, seeded):
        oid = seeded["orders"][0].id
        data = assert_ok(client.post(f"/api/orders/{oid}/pay", headers=user_headers), "支付成功")
        assert data["status"] == "paid"

    def test_admin_all_orders_filter(self, client, admin_headers):
        data = assert_ok(client.get("/api/orders/all?status=paid", headers=admin_headers))
        assert data["total"] == 1

    def test_all_orders_requires_admin(self, client, user_headers):
        resp = client.get("/api/orders/all", headers=user_headers)
        assert resp.status_code == 403
        assert_biz_error(resp, 403, "管理员权限")

    def test_admin_complete_order(self, client, admin_headers, seeded):
        oid = seeded["orders"][1].id   # 已付款
        data = assert_ok(client.patch(f"/api/orders/{oid}/complete", headers=admin_headers), "订单已标记为已完成")
        assert data["status"] == "completed"

    def test_complete_requires_admin(self, client, user_headers, seeded):
        resp = client.patch(f"/api/orders/{seeded['orders'][1].id}/complete", headers=user_headers)
        assert resp.status_code == 403


# ============================ 测试专用接口 ============================
class TestTestSupportAPI:
    def test_get_operation_logs_no_auth(self, client):
        data = assert_ok(client.get("/api/test/get-operation-logs"))
        assert data["total"] >= 2
        assert "username" in data["list"][0] and "action" in data["list"][0]

    def test_logs_filter_by_action(self, client, admin_headers):
        client.post("/api/goods", headers=admin_headers, json={
            "name": "日志验证商品", "category": "数码", "price": 1, "stock": 1,
        })
        data = assert_ok(client.get("/api/test/get-operation-logs?action=create_goods"))
        assert data["total"] >= 1
        assert all(log["action"] == "create_goods" for log in data["list"])

    def test_logs_filter_by_username(self, client, admin_headers):
        data = assert_ok(client.get("/api/test/get-operation-logs?username=admin"))
        assert all(log["username"] == "admin" for log in data["list"])

    def test_unified_response_format_on_validation_error(self, client, admin_headers):
        resp = client.get("/api/goods?page=0", headers=admin_headers)
        # FastAPI 参数校验失败经全局处理器转为统一格式 code=422
        assert resp.status_code == 200
        assert resp.json()["code"] == 422

    def test_health_check(self, client):
        data = assert_ok(client.get("/"))
        assert "docs" in data and "test_logs" in data
