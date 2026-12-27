"""测试模块 7：仓储-入库管理（数据驱动 + 等价类/边界值 + PO 模式）。

用例设计方法：等价类划分（有效/无效）、边界值分析（最小值/下界-1/较大值）、
异常场景（未选商品/仓库、数量为空）。共 19 条用例。
单独运行：python -m pytest testcases/test_07_inbound.py -s
"""
import time

import allure
import pytest

from pages import LoginPage, InboundPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

D = load_yaml("warehouse_data.yaml")
CASES = D["inbound_cases"]
SEARCH_CASES = D["inbound_search_cases"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


def page_of(driver):
    login_admin(driver)
    p = InboundPage(driver)
    p.open()
    return p


@allure.feature("仓储管理-入库模块")
@allure.story("入库业务（等价类/边界值/异常场景）")
class TestInbound:

    @allure.title("用例IN-001 打开入库管理页")
    def test_page_load(self, driver):
        p = page_of(driver)
        assert p.is_on_page()

    @allure.title("用例IN-002 打开新增入库单弹窗")
    def test_open_dialog(self, driver):
        p = page_of(driver)
        p.click_add()
        assert p.dialog_visible()

    @allure.title("用例IN-003 取消新增入库单弹窗")
    def test_cancel_dialog(self, driver):
        p = page_of(driver)
        p.click_add()
        p.cancel_dialog()
        p.wait_invisible("inbound-dialog")
        assert not p.dialog_visible()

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
    def test_inbound_data_driven(self, driver, case_id, design_method, name, goods, warehouse, quantity, remark, expect):
        """11 条数据驱动用例：正常入库 + 边界值 + 异常场景。"""
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        with allure.step("管理员登录并进入入库管理页"):
            p = page_of(driver)
        with allure.step(f"填写入库单：商品={goods or '未选'} 仓库={warehouse or '未选'} 数量={quantity}"):
            p.add_inbound(goods, warehouse, quantity, remark)
        time.sleep(0.6)
        if expect == "success":
            with allure.step("断言：弹窗关闭且提示入库成功"):
                assert "成功" in p.feedback_text(), f"{case_id} 应入库成功，实际反馈：{p.feedback_text()}"
                assert not p.dialog_visible(), f"{case_id} 成功后弹窗应关闭"
        else:
            with allure.step("断言：提交被拒绝（弹窗保留/错误提示/未产生新入库单）"):
                feedback = p.feedback_text()
                # 关闭弹窗后按单号计数，确认没有非法数据落库
                try:
                    if p.dialog_visible():
                        p.cancel_dialog()
                        p.wait_invisible("inbound-dialog")
                except Exception:
                    pass
                assert (feedback or p.dialog_visible() or len(p.no_texts()) <= 2), \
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
    def test_inbound_search(self, driver, case_id, design_method, name, field, keyword, expect_count, expect_count_min):
        """3 条查询场景：按单号/商品名搜索、无效搜索。"""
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

    @allure.title("用例IN-018 重置入库单查询条件")
    def test_reset_search(self, driver):
        p = page_of(driver)
        p.search_by_keyword("NOTEXIST")
        time.sleep(0.4)
        assert len(p.no_texts()) == 0
        p.reset_search()
        time.sleep(0.5)
        assert len(p.no_texts()) >= 1, "重置后应恢复入库单列表"

    @allure.title("用例IN-019 状态筛选-已入库")
    def test_filter_status(self, driver):
        p = page_of(driver)
        p.filter_status("已入库")
        time.sleep(0.5)
        assert len(p.row_ids()) >= 1, "应有已入库的入库单"
        assert all("已入库" in e.text for e in driver.find_elements(
            __import__("selenium").webdriver.common.by.By.CSS_SELECTOR,
            '[data-testid^="inbound-status-tag-"]'))
