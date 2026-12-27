"""注册页 PO。"""
from common.base_page import BasePage


class RegisterPage(BasePage):
    URL = "/register"

    def open(self):
        self.go(self.URL)
        return self

    def input_username(self, v):
        self.type_text("register-username-input", v); return self

    def input_password(self, v):
        self.type_text("register-password-input", v); return self

    def input_confirm(self, v):
        self.type_text("register-confirm-input", v); return self

    def click_register(self):
        self.click("register-submit-btn"); return self

    def goto_login(self):
        self.click("register-goto-login-btn"); return self

    def register(self, username, password, confirm=None):
        self.input_username(username).input_password(password)
        self.input_confirm(confirm if confirm is not None else password)
        self.click_register()
        return self

    def error_message(self):
        if self.is_visible("register-error-msg", timeout=3):
            return self.text("register-error-msg")
        return ""

    def is_on_page(self):
        return self.is_visible("register-page", timeout=5)
