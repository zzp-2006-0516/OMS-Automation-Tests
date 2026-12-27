"""测试模块 10：仓储-仓位/基础信息管理与报表分析（新增补强模块）。

在不改动原有 9 个模块的前提下，把「仓位管理/基础信息管理」与「报表分析」
独立成模块并补齐到 20 条用例，覆盖：
  - 等价类划分（有效/无效）、边界值（容量 0/1/999999、编码长度 1/30/31）、异常场景；
  - 场景法（状态筛选、删除约束）与业务联动（出入库影响报表指标）；
  - 复用既有 BasePage/BaseClass、PO、YAML 数据驱动、日志与 Allure，不重复造轮子。

单独运行：python -m pytest testcases/test_10_warehouse_basic.py -s
"""
import time

import allure
import pytest
from selenium.webdriver.common.by import By

from pages import (LoginPage, WarehousePage, ReportPage, InboundPage, OutboundPage)
from common.data_loader import load_yaml
from common.logger import log
from config.config import ACCOUNTS

D = load_yaml("warehouse_basic_data.yaml")
BASIC_CASES = D["warehouse_basic_cases"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


def wait_value(getter, expect, timeout=10):
    """轮询等待异步加载的报表数值达到期望值，返回最终数值字符串。"""
    end = time.time() + timeout
    val = ""
    while time.time() < end:
        try:
            val = getter()
            if str(val).strip() == str(expect):
                return str(val).strip()
        except Exception:
            pass
        time.sleep(0.3)
    return str(val).strip()


def wait_int(getter, timeout=10):
    """轮询等待异步渲染的数值稳定为整数后返回，避免读到空串。"""
    end = time.time() + timeout
    val = ""
    while time.time() < end:
        try:
            val = str(getter()).strip()
            if val.isdigit():
                return int(val)
        except Exception:
            pass
        time.sleep(0.3)
    raise AssertionError(f"等待数值渲染超时，最后读取：{val!r}")


def wait_feedback(page, timeout=10):
    """轮询等待 ElMessage / 表单校验提示出现后返回提示文案。"""
    end = time.time() + timeout
    text = ""
    while time.time() < end:
        text = page.feedback_text()
        if text:
            return text
        time.sleep(0.3)
    return text


@allure.feature("仓储管理-仓位与基础信息模块")
@allure.story("仓库档案（等价类/边界值/异常场景）")
class TestWarehouseBasic:
    """12 条数据驱动用例：仓位编码、名称、位置、容量的正常与异常输入。"""

    @allure.title("{case_id} {name}（{design_method}）")
    @pytest.mark.parametrize(
        "case_id,design_method,name,code,name_value,location,capacity,expect",
        [
            (c["case_id"], c["design_method"], c["name"], c["code"], c["name_value"],
             c["location"], c["capacity"], c["expect"])
            for c in BASIC_CASES
        ],
        ids=[c["case_id"] for c in BASIC_CASES],
    )
    def test_warehouse_basic_data_driven(self, driver, case_id, design_method, name,
                                        code, name_value, location, capacity, expect):
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()

        with allure.step(f"填写仓位表单：编码={code or '空'} 名称={name_value or '空'} 容量={capacity}"):
            if expect == "clamped":
                w.click_add()
                w.fill_form(code, name_value, location, capacity)
                val = w.number_value("warehouse-capacity-input")
                log.info(f"{case_id} 非法负数容量被约束为：{val}")
                assert val not in ("-1", "", None), \
                    f"{case_id} 非法负数容量应被组件 min=0 约束，实际：{val}"
                w.click("warehouse-dialog-cancel-btn")
                return
            w.add_warehouse(code, name_value, location, capacity)
        time.sleep(0.6)

        if expect == "success":
            feedback = w.feedback_text()
            assert "成功" in feedback, f"{case_id} 应新增成功，实际反馈：{feedback}"
            w.search_by_code(code)
            time.sleep(0.5)
            assert code in w.codes_in_table(), f"{case_id} 新增仓位编码应可查询到"
        else:
            feedback = w.feedback_text()
            assert feedback, f"{case_id} 应被前端表单校验或后端接口拦截并给出提示"
            log.info(f"{case_id} 拦截提示：{feedback[:120]}")

    @allure.title("用例BASIC-Q-01 按状态筛选仓位（场景法）")
    def test_filter_by_status(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        w.select_option("warehouse-status-search-select", "停用")
        w.click("warehouse-search-btn")
        time.sleep(0.6)
        ids = w.row_ids()
        assert ids, "应能筛选到停用状态的仓位"
        assert all(w.status_of(i) == "停用" for i in ids), "筛选结果应全部为停用仓位"

    @allure.title("用例BASIC-Q-02 删除有库存仓位被拒绝（异常场景/业务约束）")
    def test_delete_warehouse_with_stock_rejected(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        w.wait_visible("warehouse-table")
        time.sleep(0.5)
        ids = w.row_ids()
        codes = w.codes_in_table()
        assert ids and len(ids) == len(codes), "应有仓位数据"
        # 种子数据 WH001（华东主仓）下挂 6 条库存，属于「有库存禁止删除」的异常场景
        target = next((i for c, i in zip(codes, ids) if c == "WH001"), None)
        assert target is not None, f"应能定位到 WH001，实际编码列：{codes}"
        w.delete_warehouse(target)
        # ElMessage 提示 3 秒后自动消失，而确认框关闭耗时较长，故以业务结果为准：
        # 重新加载列表（重新请求后端）后 WH001 必须仍然存在
        feedback = wait_feedback(w, timeout=3)
        log.info(f"BASIC-Q-02 删除反馈：{feedback or '（提示已消失，以业务结果为准）'}")
        w.open()
        w.wait_visible("warehouse-table")
        time.sleep(0.6)
        assert "WH001" in w.codes_in_table(), \
            f"有库存的仓位应禁止删除，重新加载后应仍有 WH001，实际：{w.codes_in_table()}"


@allure.feature("仓储管理-报表分析模块")
@allure.story("报表指标/分布/出入库业务联动")
class TestReportAnalysis:
    """6 条用例：验证报表分析功能的正确性与业务联动。"""

    @staticmethod
    def _report(driver):
        login_admin(driver)
        r = ReportPage(driver)
        r.open()
        # 报表为 onMounted 异步加载，等待仓库数量为 3 后再读取指标，避免读到初始值 0
        assert wait_value(lambda: r.text("report-overview-warehouses"), 3) == "3", \
            "报表数据应加载完成（种子数据 3 个仓库）"
        return r

    @allure.title("用例RPT-001 打开报表分析页（正常场景）")
    def test_report_page_load(self, driver):
        r = self._report(driver)
        assert r.is_on_page()
        assert wait_value(lambda: r.text("report-overview-warehouses"), 3) == "3", \
            "报表加载后应显示 3 个仓库（种子数据）"

    @allure.title("用例RPT-002 四项核心指标为有效非负整数（等价类-有效）")
    def test_core_indicators_valid(self, driver):
        r = self._report(driver)
        for key in ("total_inbound", "total_outbound", "total_stock", "warning_count"):
            val = wait_int(lambda k=key: r.value_of(k))
            assert val >= 0, f"指标 {key} 应为非负整数，实际：{val}"
            log.info(f"报表指标 {key} = {val}")

    @allure.title("用例RPT-003 总览分项与基础数据一致（场景法）")
    def test_overview_items(self, driver):
        r = self._report(driver)
        assert wait_value(lambda: r.text("report-overview-warehouses"), 3) == "3"
        goods = int(r.text("report-overview-goods"))
        warning = int(r.text("report-overview-warning"))
        assert goods >= 1, f"商品种类应不少于 1，实际：{goods}"
        assert warning >= 1, f"种子数据应存在库存预警条目，实际：{warning}"
        assert int(r.text("report-overview-inbound")) >= 0
        assert int(r.text("report-overview-outbound")) >= 0
        assert int(r.text("report-overview-stock")) >= 0

    @allure.title("用例RPT-004 仓库库存分布完整展示（等价类-有效）")
    def test_warehouse_distribution(self, driver):
        r = self._report(driver)
        end = time.time() + 10
        rows = []
        while time.time() < end:
            rows = driver.find_elements(By.CSS_SELECTOR, '[data-testid^="report-dist-"]')
            if len(rows) >= 3:
                break
            time.sleep(0.3)
        assert len(rows) >= 3, f"应展示各仓库的库存分布，实际 {len(rows)} 项"

    @allure.title("用例RPT-005 入库业务联动-累计入库量增加（场景法）")
    def test_inbound_increases_report(self, driver):
        r = self._report(driver)
        before = wait_int(lambda: r.value_of("total_inbound"))
        i = InboundPage(driver)
        i.open()
        i.add_inbound("机械键盘", "华东主仓", 5)
        time.sleep(0.8)
        r.open()
        time.sleep(0.5)
        after = int(wait_value(lambda: r.value_of("total_inbound"), before + 5))
        assert after - before == 5, f"入库 5 件后累计入库量应增加 5，实际 {before} -> {after}"

    @allure.title("用例RPT-006 出库业务联动-累计出库量增加（场景法）")
    def test_outbound_increases_report(self, driver):
        r = self._report(driver)
        before = wait_int(lambda: r.value_of("total_outbound"))
        o = OutboundPage(driver)
        o.open()
        o.add_outbound("机械键盘", "华东主仓", 3)
        time.sleep(0.8)
        r.open()
        time.sleep(0.5)
        after = int(wait_value(lambda: r.value_of("total_outbound"), before + 3))
        assert after - before == 3, f"出库 3 件后累计出库量应增加 3，实际 {before} -> {after}"
