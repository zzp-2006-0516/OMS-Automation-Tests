"""所有页面对象共享的布局能力：侧边菜单、标签页、顶部用户、退出。"""
from common.base_page import BasePage
from selenium.webdriver.common.by import By


class LayoutMixin:
    """主布局通用操作（需与 BasePage 多继承使用）。"""

    def open_menu(self, key):
        self.click(f"menu-{key}")
        return self

    def logout(self):
        self.click("logout-btn")
        self.confirm_dialog("确定退出")
        self.wait_url_contains("/login")
        return self

    def current_username(self):
        return self.text("current-username")

    def close_tabs(self):
        """关闭标签栏上所有可关闭标签。"""
        els = self.driver.find_elements(By.CSS_SELECTOR, '[data-testid^="nav-tab-close-"]')
        for el in reversed(els):
            try:
                el.click()
            except Exception:
                pass
        return self
