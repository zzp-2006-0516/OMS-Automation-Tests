"""测试模块 2：注册功能（数据驱动 + PO 模式）。
单独运行：python -m pytest testcases/test_02_register.py -s
"""
import pytest
import allure

from pages import RegisterPage, GoodsListPage
from common.data_loader import load_yaml

CASES = load_yaml("register_data.yaml")["cases"]
PARAMS = [(c["name"], c["username"], c["password"], c["confirm"], c["expect"]) for c in CASES]


@allure.feature("注册模块")
@allure.story("用户注册")
class TestRegister:

    @allure.title("注册场景：{name}")
    @pytest.mark.parametrize("name,username,password,confirm,expect", PARAMS,
                             ids=[c["name"] for c in CASES])
    def test_register_scenarios(self, driver, name, username, password, confirm, expect):
        page = RegisterPage(driver)
        with allure.step("打开注册页填写信息"):
            page.open().input_username(username).input_password(password).input_confirm(confirm)
        with allure.step("点击注册按钮"):
            page.click_register()
        if expect == "success":
            with allure.step("断言：注册成功跳转到商品页"):
                page.wait_url_contains("/goods")
                assert GoodsListPage(driver).is_on_page()
        else:
            with allure.step("断言：停留在注册页且表单校验生效"):
                assert page.is_on_page()
                assert "/register" in driver.current_url

    @allure.title("注册页跳转到登录页")
    def test_goto_login(self, driver):
        page = RegisterPage(driver)
        page.open().goto_login()
        page.wait_url_contains("/login")
        assert "/login" in driver.current_url
