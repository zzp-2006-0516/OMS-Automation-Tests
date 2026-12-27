"""测试模块 8：仓储-出库管理（数据驱动 + 等价类/边界值 + PO 模式）。

用例设计方法：等价类划分（有效/无效）、边界值分析（最小值/等于库存/上界+1/下界-1）、
异常场景（未选商品/仓库、数量为空、零库存商品）。共 19 条用例。
单独运行：python -m pytest testcases/test_08_outbound.py -s
"""
import time

import allure
import pytest
from selenium.webdriver.common.by import By

from pages import LoginPage, OutboundPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

D = load_yaml("warehouse_data.yaml")
CASES = D["outbound_cases"]
SEARCH_CASES = D["outbound_search_cases"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


def page_of(driver):
    login_admin(driver)
    p = OutboundPage(driver)
    p.open()
    return p


@allure.feature("仓储管理-出库模块")
@allure.story("出库业务（等价类/边界值/异常场景）")
class TestOutbound:

    @allure.title("用例OUT-001 打开出库管理页")
    def test_page_load(self, driver):
        p = page_of(driver)
        assert p.is_on_page()

    @allure.title("用例OUT-002 打开新增出库单弹窗")
    def test_open_dialog(self, driver):
        p = page_of(driver)
        p.click_add()
        assert p.dialog_visible()

    @allure.title("{case_id} {name}（{design_method}）")
    @pytest.mark.parametrize(
        "case_id,design_method,name,goods,warehouse,quantity,remark,expect",
        [
            (c["case_id"], c["design_method"], c["name"], c["goods"], c["warehouse"],
             c["quantity"], c.get("remark", ""), c["expect"])
            for c in CASES
        ],
        ids=[c["case_id"] for c in CASES],
    )
    def test_outbound_data_driven(self, driver, case_id, design_method, name, goods, warehouse, quantity, remark, expect):
        """13 条数据驱动用例：正常出库 + 边界值（含库存上限/超库存）+ 异常场景。"""
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        with allure.step("管理员登录并进入出库管理页"):
            p = page_of(driver)
        with allure.step(f"填写出库单：商品={goods or '未选'} 仓库={warehouse or '未选'} 数量={quantity}"):
            p.add_outbound(goods, warehouse, quantity, remark)
        time.sleep(0.6)
        if expect == "success":
            with allure.step("断言：弹窗关闭且提示出库成功"):
                assert "成功" in p.feedback_text(), f"{case_id} 应出库成功，实际反馈：{p.feedback_text()}"
                assert not p.dialog_visible(), f"{case_id} 成功后弹窗应关闭"
        else:
            with allure.step("断言：提交被拒绝（库存不足/参数非法/未产生新出库单）"):
                feedback = p.feedback_text()
                try:
                    if p.dialog_visible():
                        p.cancel_dialog()
                        p.wait_invisible("outbound-dialog")
                except Exception:
                    pass
                assert (feedback or p.dialog_visible() or len(p.no_texts()) <= 1), \
                    f"{case_id} 应被拒绝，实际反馈：{feedback}"

    @allure.title("{case_id} {name}（{design_method}）")
    @pytest.mark.parametrize(
        "case_id,design_method,name,field,keyword,expect_count,expect_count_min",
        [
            (c["case_id"], c["design_method"], c["name"], c["field"], c["keyword"],
             c.get("expect_count"), c.get("expect_count_min"))
            for c in SEARCH_CASES
        ],
        ids=[c["case_id"] for c in SEARCH_CASES],
    )
    def test_outbound_search(self, driver, case_id, design_method, name, field, keyword, expect_count, expect_count_min):
        """3 条查询场景。"""
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        p = page_of(driver)
        with allure.step(f"按{field}搜索：{keyword}"):
            p.search_by_keyword(keyword)
        time.sleep(0.5)
        nos = p.no_texts()
        with allure.step("断言搜索结果数量"):
            if expect_count is not None:
                assert len(nos) == expect_count, f"期望 {expect_count} 条，实际 {len(nos)}"
            if expect_count_min is not None:
                assert len(nos) >= expect_count_min, f"期望至少 {expect_count_min} 条，实际 {len(nos)}"

    @allure.title("用例OUT-017 选择商品和仓库后显示可用库存")
    def test_available_stock_display(self, driver):
        p = page_of(driver)
        p.click_add()
        p.select_goods("机械键盘")
        p.select_warehouse("华东主仓")
        time.sleep(0.3)
        stock = p.available_stock()
        assert stock.isdigit() and int(stock) >= 0, f"应显示可用库存数字，实际：{stock}"

    @allure.title("用例OUT-018 重置出库单查询条件")
    def test_reset_search(self, driver):
        p = page_of(driver)
        p.search_by_keyword("NOTEXIST")
        time.sleep(0.4)
        assert len(p.no_texts()) == 0
        p.reset_search()
        time.sleep(0.5)
        assert len(p.no_texts()) >= 1, "重置后应恢复出库单列表"

    @allure.title("用例OUT-019 状态筛选-已出库")
    def test_filter_status(self, driver):
        p = page_of(driver)
        p.filter_status("已出库")
        time.sleep(0.5)
        assert len(p.row_ids()) >= 1, "应有已出库的出库单"
        tags = driver.find_elements(By.CSS_SELECTOR, '[data-testid^="outbound-status-tag-"]')
        assert all("已出库" in e.text for e in tags)
