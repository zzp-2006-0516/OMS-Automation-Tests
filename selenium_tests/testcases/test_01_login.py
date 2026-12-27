"""测试模块 1：登录功能（数据驱动 + PO 模式）。
单独运行：python -m pytest testcases/test_01_login.py -s
"""
import pytest
import allure

from pages import LoginPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

CASES = load_yaml("login_data.yaml")["cases"]
PARAMS = [(c["name"], c["username"], c["password"], c["expect"],
           c.get("expect_url", ""), c.get("expect_msg_contains", "")) for c in CASES]


@allure.feature("登录模块")
@allure.story("账号密码登录")
class TestLogin:

    @allure.title("登录场景：{name}")
    @pytest.mark.parametrize("name,username,password,expect,expect_url,expect_msg", PARAMS,
                             ids=[c["name"] for c in CASES])
    def test_login_scenarios(self, driver, name, username, password, expect, expect_url, expect_msg):
        page = LoginPage(driver)
        with allure.step("打开登录页并输入账号密码"):
            page.open().input_username(username).input_password(password)
        with allure.step("点击登录按钮"):
            page.click_login()

        if expect == "jump":
            with allure.step("断言：成功跳转到目标页面"):
                page.wait_url_contains(expect_url)
                assert expect_url in driver.current_url
        elif expect == "error":
            with allure.step("断言：显示错误提示"):
                msg = page.error_message()
                assert msg, "应显示登录错误提示"
                if expect_msg:
                    assert expect_msg in msg
        else:
            with allure.step("断言：停留登录页"):
                assert page.is_on_page()
                assert "/login" in driver.current_url

    @allure.title("记住用户名功能")
    def test_remember_username(self, driver):
        acc = ACCOUNTS["admin"]
        page = LoginPage(driver)
        with allure.step("勾选记住用户名并登录"):
            page.open().input_username(acc["username"]).input_password(acc["password"])
            page.check_remember().click_login()
            page.wait_url_not("/login")
        with allure.step("退出登录后重新打开登录页"):
            from pages import AdminGoodsPage
            AdminGoodsPage(driver).logout()
            page.open()
        with allure.step("断言：用户名自动回填"):
            assert page.remembered_username() == acc["username"]
