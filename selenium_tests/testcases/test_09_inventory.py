"""测试模块 9：仓储-库存管理（数据驱动 + 等价类 + PO 模式）。

用例设计方法：等价类划分（有效/无效）、场景法（查询/筛选/预警）、业务联动（出入库影响库存）。
共 18 条用例。
单独运行：python -m pytest testcases/test_09_inventory.py -s
"""
import time

import allure
import pytest
from selenium.webdriver.common.by import By

from pages import LoginPage, InventoryPage, WarehousePage, ReportPage, InboundPage, OutboundPage
from common.data_loader import load_yaml
from config.config import ACCOUNTS

D = load_yaml("warehouse_data.yaml")
INV_SEARCH = D["inventory_search_cases"]
WH_CASES = D["warehouse_cases"]


def login_admin(driver):
    LoginPage(driver).open().login(ACCOUNTS["admin"]["username"], ACCOUNTS["admin"]["password"])


def inv_page(driver):
    login_admin(driver)
    p = InventoryPage(driver)
    p.open()
    return p


@allure.feature("仓储管理-库存模块")
@allure.story("库存台账查询/预警/业务联动")
class TestInventory:

    @allure.title("用例INV-001 打开库存管理页")
    def test_page_load(self, driver):
        p = inv_page(driver)
        assert p.is_on_page()

    @allure.title("用例INV-002 库存列表展示种子数据")
    def test_list_has_data(self, driver):
        p = inv_page(driver)
        assert len(p.row_ids()) >= 8, "种子数据应有8条库存台账"

    @allure.title("{case_id} {name}（{design_method}）")
    @pytest.mark.parametrize(
        "case_id,design_method,name,keyword,expect_all_contain,expect_count",
        [
            (c["case_id"], c["design_method"], c["name"], c["keyword"],
             c.get("expect_all_contain"), c.get("expect_count"))
            for c in INV_SEARCH
        ],
        ids=[c["case_id"] for c in INV_SEARCH],
    )
    def test_inventory_search(self, driver, case_id, design_method, name, keyword, expect_all_contain, expect_count):
        """3 条查询场景：精确/模糊/无效搜索。"""
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        p = inv_page(driver)
        with allure.step(f"按商品名搜索：{keyword}"):
            p.search_by_goods(keyword)
        time.sleep(0.5)
        names = p.goods_names()
        if expect_count is not None:
            assert len(names) == expect_count, f"期望 {expect_count} 条，实际 {len(names)}"
        if expect_all_contain:
            assert names and all(expect_all_contain in n for n in names), f"结果应都包含 {expect_all_contain}，实际 {names}"

    @allure.title("用例INV-006 仅看预警-只显示库存预警项")
    def test_warning_filter(self, driver):
        p = inv_page(driver)
        p.set_warning_only(True)
        p.click("inventory-search-btn")
        time.sleep(0.5)
        ids = p.row_ids()
        assert ids, "应存在预警项"
        assert all("预警" in p.status_of(i) for i in ids), "仅看预警时所有项都应为库存预警"

    @allure.title("用例INV-007 预警标识正确（无线鼠标 5<10）")
    def test_warning_flag(self, driver):
        p = inv_page(driver)
        p.search_by_goods("无线鼠标")
        time.sleep(0.5)
        ids = p.row_ids()
        assert ids, "应查到无线鼠标库存"
        assert "预警" in p.status_of(ids[0]), f"无线鼠标库存5<阈值10，应预警，实际：{p.status_of(ids[0])}"

    @allure.title("用例INV-008 正常库存标识（机械键盘 200>50）")
    def test_normal_flag(self, driver):
        p = inv_page(driver)
        p.search_by_goods("机械键盘")
        time.sleep(0.5)
        ids = p.row_ids()
        assert ids
        assert "正常" in p.status_of(ids[0]), "机械键盘库存充足，应显示正常"

    @allure.title("用例INV-009 按仓库筛选库存")
    def test_filter_warehouse(self, driver):
        p = inv_page(driver)
        p.filter_warehouse("华北分仓")
        time.sleep(0.5)
        assert len(p.row_ids()) >= 1, "华北分仓应有库存记录"

    @allure.title("用例INV-010 重置库存查询条件")
    def test_reset_search(self, driver):
        p = inv_page(driver)
        p.search_by_goods("NO_SUCH_GOODS")
        time.sleep(0.4)
        assert len(p.row_ids()) == 0
        p.reset_search()
        time.sleep(0.5)
        assert len(p.row_ids()) >= 8, "重置后应恢复全部库存"

    @allure.title("用例INV-011 入库业务联动-库存增加")
    def test_inbound_increases_stock(self, driver):
        p = InboundPage(driver)
        login_admin(driver)
        p.open()
        # 先在库存页查机械键盘库存（华东主仓200为最大值）
        inv = InventoryPage(driver)
        inv.open()
        inv.search_by_goods("机械键盘")
        time.sleep(0.5)
        ids = inv.row_ids()
        assert ids, "应查到机械键盘库存"
        before = max(int(inv.qty_of(i)) for i in ids)
        # 入库 10 件
        p.open()
        p.add_inbound("机械键盘", "华东主仓", 10)
        time.sleep(0.6)
        assert "成功" in p.feedback_text()
        # 再查库存
        inv.open()
        inv.search_by_goods("机械键盘")
        time.sleep(0.5)
        after = max(int(inv.qty_of(i)) for i in inv.row_ids())
        assert after >= before + 10, f"入库后库存应增加：{before} -> {after}"

    @allure.title("用例INV-012 出库业务联动-库存减少")
    def test_outbound_decreases_stock(self, driver):
        login_admin(driver)
        inv = InventoryPage(driver)
        inv.open()
        inv.search_by_goods("机械键盘")
        time.sleep(0.5)
        # 华东主仓机械键盘初始 200
        qty_before = max(int(inv.qty_of(i)) for i in inv.row_ids())
        out = OutboundPage(driver)
        out.open()
        out.add_outbound("机械键盘", "华东主仓", 7)
        time.sleep(0.6)
        assert "成功" in out.feedback_text()
        inv.open()
        inv.search_by_goods("机械键盘")
        time.sleep(0.5)
        qty_after = max(int(inv.qty_of(i)) for i in inv.row_ids())
        assert qty_after == qty_before - 7, f"出库后库存应减少7：{qty_before} -> {qty_after}"

    @allure.title("用例INV-013 打开报表分析页")
    def test_report_page_load(self, driver):
        login_admin(driver)
        r = ReportPage(driver)
        r.open()
        assert r.is_on_page()

    @allure.title("用例INV-014 报表统计数值正确")
    def test_report_values(self, driver):
        login_admin(driver)
        r = ReportPage(driver)
        r.open()
        time.sleep(0.5)
        inbound = r.value_of("total_inbound")
        stock = r.value_of("total_stock")
        assert inbound.isdigit() and int(inbound) >= 500, f"累计入库应>=500，实际 {inbound}"
        assert stock.isdigit() and int(stock) > 0, f"当前库存应>0，实际 {stock}"


@allure.feature("仓储管理-仓库模块")
@allure.story("仓库基础信息（等价类/异常场景）")
class TestWarehouse:

    @allure.title("用例WH-001 打开仓库管理页")
    def test_page_load(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        assert w.is_on_page()

    @allure.title("用例WH-002 仓库列表展示种子数据")
    def test_list_has_data(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        assert len(w.row_ids()) == 3, "种子数据应有3个仓库"

    @allure.title("{case_id} {name}（{design_method}）")
    @pytest.mark.parametrize(
        "case_id,design_method,name,code,name_value,location,capacity,expect",
        [
            (c["case_id"], c["design_method"], c["name"], c["code"], c["name_value"],
             c["location"], c["capacity"], c["expect"])
            for c in WH_CASES
        ],
        ids=[c["case_id"] for c in WH_CASES],
    )
    def test_warehouse_data_driven(self, driver, case_id, design_method, name, code, name_value, location, capacity, expect):
        """5 条数据驱动用例：正常新增/零容量边界/编码重复/名称为空/编码为空。"""
        allure.dynamic.title(f"{case_id} {name}（{design_method}）")
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        with allure.step(f"新增仓库：编码={code or '空'} 名称={name_value or '空'} 容量={capacity}"):
            w.add_warehouse(code, name_value, location, capacity)
        time.sleep(0.6)
        if expect == "success":
            assert "成功" in w.feedback_text(), f"{case_id} 应成功，实际：{w.feedback_text()}"
            w.search_by_code(code)
            time.sleep(0.5)
            assert code in w.codes_in_table(), f"{case_id} 新增的仓库应可查到"
        else:
            feedback = w.feedback_text()
            assert (feedback or w.dialog_visible()), f"{case_id} 应被拒绝"

    @allure.title("用例WH-008 按仓库名称搜索")
    def test_search_by_name(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        w.search_by_name("华东")
        time.sleep(0.5)
        assert w.row_ids() and len(w.row_ids()) == 1

    @allure.title("用例WH-009 停用与启用仓库")
    def test_toggle_warehouse(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        # 等待表格数据加载完成
        w.wait_visible("warehouse-table")
        time.sleep(0.5)
        # 种子数据中 WH003 为停用，定位其状态标签
        rows = driver.find_elements(By.CSS_SELECTOR, '[data-testid^="warehouse-status-tag-"]')
        target = None
        import re
        for r in rows:
            m = re.search(r"-(\d+)$", r.get_attribute("data-testid"))
            if m and r.text.strip() in ("停用", "启用"):
                target = int(m.group(1))
                break
        assert target is not None, "应有仓库状态标签"
        before = w.status_of(target)
        w.toggle_status(target)
        time.sleep(0.8)
        assert w.status_of(target) != before, f"仓库状态应切换：{before}"

    @allure.title("用例WH-010 重置仓库查询条件")
    def test_reset_search(self, driver):
        login_admin(driver)
        w = WarehousePage(driver)
        w.open()
        w.search_by_name("NOTEXIST")
        time.sleep(0.4)
        assert len(w.row_ids()) == 0
        w.reset_search()
        time.sleep(0.5)
        assert len(w.row_ids()) == 3
