"""页面基类（PO 基类）：封装常用 Selenium 操作、显式等待、截图、断言辅助。"""
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException,
    ElementClickInterceptedException,
    ElementNotInteractableException,
)

from config.config import EXPLICIT_WAIT, SCREENSHOT_DIR, STEP_DELAY
from common.logger import log


class BasePage:
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, EXPLICIT_WAIT)

    def _pause(self):
        """演示节奏：关键操作后短暂停顿，便于在看板上观察浏览器动作。"""
        if STEP_DELAY > 0:
            import time
            time.sleep(STEP_DELAY)

    # ---------- 定位 ----------
    def by_testid(self, testid):
        return (By.CSS_SELECTOR, f'[data-testid="{testid}"]')

    def find(self, testid, timeout=None):
        return self.find_el(*self.by_testid(testid), timeout=timeout)

    def find_el(self, by, value, timeout=None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.presence_of_element_located((by, value)))

    def finds(self, testid):
        return self.driver.find_elements(*self.by_testid(testid))

    # ---------- 交互 ----------
    def click(self, testid, timeout=None):
        el = self.find_el(*self.by_testid(testid), timeout=timeout) if timeout else self.find(testid)
        self._clickable(el)
        try:
            el.click()
        except (ElementClickInterceptedException, ElementNotInteractableException) as e:
            # 云端 CI 的 headless Chrome 下，遮罩/滚动会让原生点击被拦截；
            # 改用 JS 点击派发真实 click 事件，保证 Element Plus 的 @click 生效。
            log.warning(f"原生点击被拦截，改用 JS 点击: {testid} ({type(e).__name__})")
            self.driver.execute_script("arguments[0].click()", el)
        log.info(f"点击元素: {testid}")
        self._pause()
        return el

    def js_click(self, testid):
        """直接用 JS 点击（用于原生点击后交互未生效的兜底重试）。"""
        el = self.find(testid)
        self.driver.execute_script("arguments[0].click()", el)
        log.info(f"JS点击元素: {testid}")
        self._pause()
        return el

    def _clickable(self, el):
        WebDriverWait(self.driver, EXPLICIT_WAIT).until(lambda d: el.is_enabled() and el.is_displayed())

    def type_text(self, testid, text, clear=True):
        el = self.find(testid)
        if clear:
            el.clear()
        el.send_keys(str(text))
        log.info(f"输入文本: {testid} <- {text}")
        self._pause()
        return el

    def input_value(self, testid):
        return self.find(testid).get_attribute("value")

    def set_input(self, testid, value):
        """用 JS 直接设置 input 的 value 并触发 input/change 事件。

        对 v-model.number 等受控输入框比 clear()+send_keys 更可靠：
        clear() 后 Vue 可能把空串重置为默认值，导致 send_keys('0') 变成 '10'。
        """
        # 先等待元素出现，避免页面/路由未渲染完成时 JS 直接返回 false 静默失败
        self.find(testid)
        js = """
        var el = document.querySelector('[data-testid="%s"]');
        if (!el) return false;
        el.value = %s;
        el.dispatchEvent(new Event('input', {bubbles: true}));
        el.dispatchEvent(new Event('change', {bubbles: true}));
        el.dispatchEvent(new Event('blur', {bubbles: true}));
        return true;
        """ % (testid, __import__("json").dumps(str(value)))
        ok = self.driver.execute_script(js)
        log.info(f"JS设置输入: {testid} <- {value}")
        self._pause()
        return ok

    # ---------- Element Plus 特殊组件 ----------
    def number_input(self, testid, value, clear=True):
        """el-input-number：data-testid 落在 .el-input-number 根 div，需操作内部 input。"""
        from selenium.webdriver.common.keys import Keys
        root = self.find(testid)
        inp = root.find_element(By.CSS_SELECTOR, "input")
        if clear:
            inp.click()
            inp.send_keys(Keys.CONTROL, "a")
            inp.send_keys(Keys.BACKSPACE)
        inp.send_keys(str(value))
        inp.send_keys("\t")       # 失焦触发 change
        import time
        time.sleep(0.2)
        self._pause()
        log.info(f"数字输入: {testid} <- {value}")
        return inp

    def number_value(self, testid):
        root = self.find(testid)
        return root.find_element(By.CSS_SELECTOR, "input").get_attribute("value")

    def check_row_checkbox(self, row_index=0):
        """勾选 el-table 指定行的 selection 复选框。"""
        boxes = self.driver.find_elements(By.CSS_SELECTOR, ".el-table__body .el-checkbox")
        if row_index < len(boxes):
            boxes[row_index].click()
            log.info(f"勾选表格行复选框 index={row_index}")
            self._pause()
        return self

    def select_option(self, testid, option_text):
        """el-select：点击下拉，按可见文案选择选项。"""
        self.click(testid)
        opt = WebDriverWait(self.driver, EXPLICIT_WAIT).until(
            lambda d: next((e for e in d.find_elements(By.CSS_SELECTOR, ".el-select-dropdown__item")
                            if e.is_displayed() and option_text in e.text), None)
        )
        opt.click()
        log.info(f"下拉选择: {testid} -> {option_text}")
        self._pause()
        return self

    def confirm_dialog(self, button_text=None):
        """Element Plus MessageBox 确认弹窗：点确定按钮。
        button_text 为空则点第一个 .el-message-box 主按钮。"""
        dlg = WebDriverWait(self.driver, EXPLICIT_WAIT).until(
            EC.visibility_of_element_located((By.CSS_SELECTOR, ".el-message-box"))
        )
        if button_text:
            btn = WebDriverWait(self.driver, EXPLICIT_WAIT).until(
                lambda d: next((e for e in dlg.find_elements(By.CSS_SELECTOR, "button")
                                if e.is_displayed() and button_text in e.text), None)
            )
        else:
            btn = dlg.find_element(By.CSS_SELECTOR, ".el-button--primary")
        btn.click()
        WebDriverWait(self.driver, EXPLICIT_WAIT).until(
            EC.invisibility_of_element_located((By.CSS_SELECTOR, ".el-message-box")))
        log.info(f"确认弹窗: {button_text or '默认主按钮'}")
        self._pause()
        return self

    def toast_text(self):
        """获取最近的 ElMessage 提示文案（成功/失败提示）。"""
        els = self.driver.find_elements(By.CSS_SELECTOR, ".el-message__content")
        return els[-1].text.strip() if els else ""

    def all_toast_texts(self):
        """获取所有当前可见的 ElMessage 提示文案，拼接为一行便于断言。"""
        els = self.driver.find_elements(By.CSS_SELECTOR, ".el-message__content")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def form_error_texts(self):
        """获取 el-form 表单校验错误文案（前端必填/边界校验），拼接为一行。"""
        els = self.driver.find_elements(By.CSS_SELECTOR, ".el-form-item__error")
        return " | ".join(e.text.strip() for e in els if e.text.strip())

    def feedback_text(self):
        """综合反馈文案：后端 toast + 前端表单校验错误，便于异常场景统一断言。"""
        return (self.all_toast_texts() + " | " + self.form_error_texts()).strip(" |")

    def text(self, testid):
        return self.find(testid).text.strip()

    def is_visible(self, testid, timeout=None):
        try:
            self.wait_visible(testid, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def wait_visible(self, testid, timeout=None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.visibility_of_element_located(self.by_testid(testid)))

    def wait_invisible(self, testid, timeout=None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(EC.invisibility_of_element_located(self.by_testid(testid)))

    def wait_url_contains(self, fragment, timeout=None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(lambda d: fragment in d.current_url)

    def wait_url_not(self, fragment, timeout=None):
        wait = self.wait if timeout is None else WebDriverWait(self.driver, timeout)
        return wait.until(lambda d: fragment not in d.current_url)

    def count(self, testid):
        return len(self.finds(testid))

    def column_texts(self, col_index, table_testid=None):
        """读取表格指定列（1-based）所有行的单元格文本。

        用于 el-table-column 的 data-testid 不渲染到 DOM 的场景，按列序号读取。
        """
        sel = ".el-table__body tbody tr"
        if table_testid:
            sel = f'[data-testid="{table_testid}"] ' + sel
        rows = self.driver.find_elements(By.CSS_SELECTOR, sel)
        result = []
        for r in rows:
            cells = r.find_elements(By.CSS_SELECTOR, "td")
            if len(cells) >= col_index:
                result.append(cells[col_index - 1].text.strip())
        return result

    def go(self, path="/"):
        url = path if path.startswith("http") else self.base_url + path
        self.driver.get(url)
        log.info(f"打开页面: {url}")
        self._pause()

    # ---------- 截图 ----------
    def screenshot(self, name):
        path = SCREENSHOT_DIR / f"{name}.png"
        self.driver.save_screenshot(str(path))
        log.info(f"截图保存: {path}")
        return str(path)

    @property
    def base_url(self):
        from config.config import BASE_URL
        return BASE_URL
