"""登录页 PO。"""
from common.base_page import BasePage
from common.logger import log


class LoginPage(BasePage):
    URL = "/login"

    def open(self):
        self.go(self.URL)
        return self

    def input_username(self, username):
        self.type_text("username-input", username)
        return self

    def input_password(self, password):
        self.type_text("password-input", password)
        return self

    def check_remember(self):
        self.click("login-remember-checkbox")
        return self

    def click_login(self):
        self.click("login-submit-btn")
        return self

    def goto_register(self):
        self.click("login-goto-register-btn")
        return self

    def login(self, username, password):
        """业务动作：输入账号密码并登录，等待跳转完成。"""
        log.info(f"执行登录: {username}")
        self.input_username(username).input_password(password).click_login()
        self.wait_url_not(self.URL)
        return self

    def error_message(self):
        if self.is_visible("login-error-msg", timeout=3):
            return self.text("login-error-msg")
        return ""

    def is_on_page(self):
        return self.is_visible("login-page", timeout=5)

    def remembered_username(self):
        return self.input_value("username-input")
