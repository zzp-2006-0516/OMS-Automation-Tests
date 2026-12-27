"""UI 自动化测试：基于 data-testid 的端到端核心业务流程。

覆盖：登录（成功/失败）、注册、管理员商品管理（查询/新增/上下架）、
普通用户购物车加购、订单生成与取消、多标签页导航、退出登录。

运行方式：
    cd backend
    pytest tests_ui -q            # 自动拉起前后端服务
    pytest tests_ui -q --headed   # 有头模式（需本机图形环境）
"""
import pytest
from playwright.sync_api import expect

from conftest import login, fill


class TestLoginFlow:
    def test_page_elements_exist(self, page):
        page.goto("/login")
        expect(page.get_by_test_id("login-page")).to_be_visible()
        expect(page.get_by_test_id("username-input")).to_be_visible()
        expect(page.get_by_test_id("password-input")).to_be_visible()
        expect(page.get_by_test_id("login-submit-btn")).to_be_visible()
        expect(page.get_by_test_id("login-goto-register-btn")).to_be_visible()

    def test_wrong_password_shows_error(self, page):
        page.goto("/login")
        fill(page, "username-input", "admin")
        fill(page, "password-input", "wrongpass")
        page.get_by_test_id("login-submit-btn").click()
        err = page.get_by_test_id("login-error-msg")
        err.wait_for(state="visible", timeout=10000)
        assert "密码错误" in err.inner_text()

    def test_unknown_user_shows_error(self, page):
        page.goto("/login")
        fill(page, "username-input", "ghost")
        fill(page, "password-input", "123456")
        page.get_by_test_id("login-submit-btn").click()
        page.get_by_test_id("login-error-msg").wait_for(state="visible", timeout=10000)
        assert "用户不存在" in page.get_by_test_id("login-error-msg").inner_text()

    def test_admin_login_redirects_to_goods_manage(self, page):
        login(page, "admin", "admin123")
        page.wait_for_url("**/admin/goods", timeout=10000)
        expect(page.get_by_test_id("goods-manage-page")).to_be_visible()

    def test_user_login_redirects_to_goods_list(self, page):
        login(page, "user1", "user123")
        page.wait_for_url("**/goods", timeout=10000)
        expect(page.locator("[data-testid^='goods-card-']").first).to_be_visible()

    def test_remember_username(self, page):
        page.goto("/login")
        fill(page, "username-input", "admin")
        page.get_by_test_id("login-remember-checkbox").click()
        fill(page, "password-input", "admin123")
        page.get_by_test_id("login-submit-btn").click()
        page.wait_for_url("**/admin/goods", timeout=10000)
        # 退出登录后再回登录页，用户名应被自动回填
        page.get_by_test_id("logout-btn").click()
        page.locator(".el-message-box__btns .el-button--primary").click()
        page.wait_for_url("**/login", timeout=10000)
        expect(page.get_by_test_id("username-input")).to_have_value("admin")


class TestRegisterFlow:
    def test_goto_register_page(self, page):
        page.goto("/login")
        page.get_by_test_id("login-goto-register-btn").click()
        page.wait_for_url("**/register", timeout=10000)
        expect(page.get_by_test_id("register-page")).to_be_visible()
        expect(page.get_by_test_id("register-username-input")).to_be_visible()
        expect(page.get_by_test_id("register-password-input")).to_be_visible()
        expect(page.get_by_test_id("register-confirm-input")).to_be_visible()

    def test_password_mismatch_shows_error(self, page):
        page.goto("/register")
        fill(page, "register-username-input", "ui_newuser")
        fill(page, "register-password-input", "pass123456")
        fill(page, "register-confirm-input", "other12345")
        # confirmPassword 有 change 触发的前端校验：不一致时不提交，显示字段级错误
        page.get_by_test_id("register-confirm-input").blur()
        expect(page.get_by_text("两次输入的密码不一致")).to_be_visible()
        # 仍停留在注册页（未跳转）
        assert "/register" in page.url

    def test_duplicate_username_shows_error(self, page):
        page.goto("/register")
        fill(page, "register-username-input", "user1")
        fill(page, "register-password-input", "secret123")
        fill(page, "register-confirm-input", "secret123")
        page.get_by_test_id("register-submit-btn").click()
        err = page.get_by_test_id("register-error-msg")
        err.wait_for(state="visible", timeout=10000)
        assert "已被注册" in err.inner_text()

    def test_register_success_auto_login(self, page):
        import time
        name = "ui_" + str(int(time.time()))[-6:]
        page.goto("/register")
        fill(page, "register-username-input", name)
        fill(page, "register-password-input", "secret123")
        fill(page, "register-confirm-input", "secret123")
        page.get_by_test_id("register-submit-btn").click()
        page.wait_for_url("**/goods", timeout=10000)
        expect(page.locator("[data-testid^='goods-card-']").first).to_be_visible()


class TestAdminGoodsFlow:
    def test_search_goods(self, page):
        login(page, "admin", "admin123")
        page.wait_for_url("**/admin/goods", timeout=10000)
        fill(page, "goods-name-search-input", "键盘")
        page.get_by_test_id("goods-search-btn").click()
        page.wait_for_timeout(500)
        rows = page.locator("[data-testid^='goods-status-tag-']")
        assert rows.count() == 1
        assert "机械键盘" in page.get_by_test_id("goods-table").inner_text()

    def test_add_goods(self, page):
        import time
        login(page, "admin", "admin123")
        page.wait_for_url("**/admin/goods", timeout=10000)
        page.get_by_test_id("goods-add-btn").click()
        page.get_by_test_id("goods-dialog").wait_for(state="visible")
        name = "UI测试商品" + str(int(time.time()))[-4:]
        fill(page, "goods-name-input", name)
        fill(page, "goods-category-input", "测试分类")
        # el-input-number：直接填内部 input
        page.get_by_test_id("goods-price-input").locator("input").fill("19.9")
        page.get_by_test_id("goods-stock-input").locator("input").fill("7")
        page.get_by_test_id("goods-dialog-submit-btn").click()
        page.wait_for_timeout(800)
        assert name in page.get_by_test_id("goods-table").inner_text()

    def test_toggle_goods_status(self, page):
        login(page, "admin", "admin123")
        page.wait_for_url("**/admin/goods", timeout=10000)
        # 机械键盘 id=1，初始上架
        btn = page.get_by_test_id("goods-toggle-btn-1")
        btn.wait_for(state="visible", timeout=10000)
        assert "下架" in btn.inner_text()
        btn.click()
        page.wait_for_timeout(600)
        assert "上架" in page.get_by_test_id("goods-toggle-btn-1").inner_text()


class TestOrderFlow:
    def test_add_to_cart_then_create_order(self, page):
        login(page, "user1", "user123")
        page.wait_for_url("**/goods", timeout=10000)
        # 内存条 id=10，库存充足（100）
        page.get_by_test_id("goods-list-add-btn-10").click()
        page.wait_for_timeout(500)
        # 进入购物车
        page.goto("/cart")
        expect(page.get_by_test_id("cart-table")).to_be_visible()
        expect(page.get_by_test_id("cart-table")).to_contain_text("DDR5 内存条")
        # 生成订单（勾选默认已选）
        page.get_by_test_id("cart-submit-order-btn").click()
        page.wait_for_url("**/my-orders", timeout=10000)
        expect(page.get_by_test_id("my-orders-page")).to_be_visible()

    def test_cancel_pending_order(self, page):
        login(page, "user1", "user123")
        page.goto("/my-orders")
        page.wait_for_timeout(600)
        # 待付款订单有取消按钮（种子中 ORDTEST0001）
        cancel_btns = page.locator("[data-testid^='my-order-cancel-btn-']")
        assert cancel_btns.count() >= 1
        first_id = cancel_btns.first.get_attribute("data-testid").split("-")[-1]
        page.get_by_test_id(f"my-order-cancel-btn-{first_id}").click()
        # Element Plus confirm 弹窗
        page.locator(".el-message-box__btns .el-button--primary").click()
        page.wait_for_timeout(800)
        assert page.get_by_test_id(f"my-order-cancel-btn-{first_id}").count() == 0

    def test_order_detail_dialog(self, page):
        login(page, "user1", "user123")
        page.goto("/my-orders")
        page.wait_for_timeout(600)
        page.locator("[data-testid^='my-order-detail-btn-']").first.click()
        dialog = page.get_by_test_id("order-detail-dialog")
        dialog.wait_for(state="visible", timeout=10000)
        assert page.get_by_test_id("detail-order-no").inner_text().startswith("ORD")


class TestNavAndLogout:
    def test_tabs_navigation(self, page):
        login(page, "admin", "admin123")
        page.wait_for_url("**/admin/goods", timeout=10000)
        expect(page.get_by_test_id("tabs-bar")).to_be_visible()
        # 通过菜单进入全部订单，标签栏应新增
        page.goto("/admin/orders")
        expect(page.get_by_test_id("nav-tab-admin-orders")).to_be_visible()

    def test_logout(self, page):
        login(page, "user1", "user123")
        page.wait_for_url("**/goods", timeout=10000)
        page.get_by_test_id("logout-btn").click()
        page.wait_for_timeout(300)
        # 退出确认弹窗
        page.locator(".el-message-box__btns .el-button--primary").click()
        page.wait_for_url("**/login", timeout=10000)
        expect(page.get_by_test_id("login-page")).to_be_visible()
