"""把 Allure 报告的英文界面汉化为中文。

原理：Allure 的界面文案以 i18next JSON 打包在 app.js 中，英文段以
{"chart":{"duration":{"empty":"There is nothing to show" ... 开头。
本脚本定位该段，将英文 value 替换为对应中文，并把 index.html 的标题/语言改为中文。

用法：python zh_allure.py
（run.py 生成报告后会自动调用本脚本。）
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPORT = ROOT / "reports" / "allure-report"
APP_JS = REPORT / "app.js"
INDEX = REPORT / "index.html"

# 英文 value -> 中文（保留 {{xxx}} 占位符）
TRANS = {
    "There is nothing to show": "暂无数据",
    "Duration": "耗时",
    "Severity": "严重级别",
    "Status": "状态",
    "Hide {{mark}} test results": "隐藏 {{mark}} 测试结果",
    "Show {{mark}} test results": "显示 {{mark}} 测试结果",
    "Hide test results with {{status}} status": "隐藏状态为 {{status}} 的测试结果",
    "Show test results with {{status}} status": "显示状态为 {{status}} 的测试结果",
    "Download CSV": "下载 CSV",
    "There are no items": "暂无内容",
    "Marks": "标记",
    "{{count}} shown": "显示 {{count}} 项",
    "{{count}} test result": "{{count}} 个测试结果",
    "{{count}} test results": "{{count}} 个测试结果",
    "Toggle groups info": "展开/折叠分组信息",
    "Max": "最大",
    "Longest test duration": "最长用例耗时",
    "Sum": "总和",
    "Sum of all tests durations": "所有用例耗时之和",
    "Total": "总计",
    "Duration from first test started to last test finished": "从第一个用例开始到最后一个用例结束的总时长",
    "<Empty>": "<空>",
    "Show all": "显示全部",
    "{{count}} item total": "共 {{count}} 项",
    "{{count}} items total": "共 {{count}} 项",
    "Back to": "返回",
    "Copy to clipboard": "复制到剪贴板",
    "Can not copy value to clipboard. Seems like this feature is not supported for your browser": "无法复制到剪贴板，当前浏览器可能不支持该功能",
    "Successfully copied": "复制成功",
    "Collapse": "折叠",
    "Expand": "展开",
    "Full screen": "全屏",
    "Change language": "切换语言",
    "Attachment not found": "附件未找到",
    "Not found": "未找到",
    "Flaky": "不稳定",
    "New broken": "新损坏",
    "New failed": "新失败",
    "New passed": "新通过",
    "Status changed after retry": "重试后状态发生变化",
    "duration": "耗时",
    "name": "名称",
    "order": "顺序",
    "status": "状态",
    "Broken": "异常",
    "Failed": "失败",
    "Passed": "通过",
    "Skipped": "跳过",
    "Unknown": "未知",
    "Categories": "分类",
    "Graphs": "图表",
    "Overview": "总览",
    "Suites": "测试套件",
    "Timeline": "时间线",
    "Selected {{count}} test ({{percent}}%) with duration above {{duration}}": "已选 {{count}} 个用例（{{percent}}%），耗时超过 {{duration}}",
    "Selected {{count}} tests ({{percent}}%) with duration above {{duration}}": "已选 {{count}} 个用例（{{percent}}%），耗时超过 {{duration}}",
    "Description": "描述",
    "Test body": "测试主体",
    "Open attachment in new tab": "在新标签页打开附件",
    "Execution": "执行过程",
    "Set up": "前置准备",
    "Tear down": "后置清理",
    "No history information available.": "暂无历史记录",
    "History": "历史记录",
    "{{passed}} of {{total}}": "{{passed}} / {{total}}",
    "Success rate": "通过率",
    "{{date}} at {{time}}": "{{date}} {{time}}",
    "Links": "链接",
    "Owner": "负责人",
    "Parameters": "参数",
    "There is no information available about test retries": "暂无重试信息",
    "Retries": "重试次数",
    "blocker": "阻塞",
    "critical": "严重",
    "normal": "一般",
    "minor": "次要",
    "trivial": "轻微",
    "{{count}} attachment": "{{count}} 个附件",
    "{{count}} attachments": "{{count}} 个附件",
    "{{count}} parameter": "{{count}} 个参数",
    "{{count}} parameters": "{{count}} 个参数",
    "{{count}} sub-step": "{{count}} 个子步骤",
    "{{count}} sub-steps": "{{count}} 个子步骤",
    "Empty status details": "无状态详情",
    "Show trace": "查看堆栈",
    "Tags": "标签",
    "Categories trend": "分类趋势",
    "Duration trend": "耗时趋势",
    "There are no environment variables": "暂无环境变量",
    "Environment": "运行环境",
    "There is no information about tests executors": "暂无测试执行器信息",
    "Executors": "执行器",
    "There is no information about launches": "暂无运行记录信息",
    "Launches": "运行记录",
    "Retries trend": "重试趋势",
    "Aggregated report": "汇总报告",
    "launch": "运行",
    "launches": "运行",
    "test case": "测试用例",
    "test cases": "测试用例",
    "Trend": "趋势",
}

START_MARK = '{"chart":{"duration":{"empty":"There is nothing to show"'


def translate_segment(seg):
    data = json.loads(seg)
    changed = [0]

    def walk(o):
        for k, v in o.items():
            if isinstance(v, dict):
                walk(v)
            elif isinstance(v, str) and v in TRANS:
                o[k] = TRANS[v]
                changed[0] += 1
    walk(data)
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")), changed[0]


def main():
    if not APP_JS.exists():
        print("未找到报告 app.js，请先运行 python run.py report")
        return
    s = APP_JS.read_text(encoding="utf-8")
    i = s.find(START_MARK)
    if i >= 0:
        # JSON.parse(' ... ') 包裹，找到结束符
        end = s.find("')", i)
        seg = s[i:end]
        new_seg, n = translate_segment(seg)
        s = s[:i] + new_seg + s[end:]
        APP_JS.write_text(s, encoding="utf-8")
        print(f"已汉化 {n} 处界面文案 -> {APP_JS}")
    elif '"chart":{"duration":{"empty":"暂无数据"' in s:
        print("界面文案已是中文，跳过")
    else:
        print("未定位到 i18n 段（Allure 版本可能不同）")

    if INDEX.exists():
        import re
        h = INDEX.read_text(encoding="utf-8")
        h = h.replace('lang="en"', 'lang="zh-CN"')
        h = h.replace("<title>Allure Report</title>",
                      "<title>商品订单管理系统 · 自动化测试详细报告（Allure）</title>")
        h = h.replace("<title>自动化测试报告（Allure）</title>",
                      "<title>商品订单管理系统 · 自动化测试详细报告（Allure）</title>")
        # 移除 Google Analytics 外链，避免内网/离线环境下报告加载卡顿
        h = re.sub(r'\s*<script async src="https://www\.googletagmanager\.com/[^"]*"></script>', "", h)
        h = re.sub(r'\s*<script>\s*window\.dataLayer[\s\S]*?</script>', "", h)
        # 右上角增加「返回测试看板」快捷入口
        if 'id="back-dashboard"' not in h:
            back = ('<a id="back-dashboard" href="../dashboard.html" '
                    'onclick="if(window.parent!==window){window.parent.postMessage({type:\'closeAllure\'},\'*\');return false;}" '
                    'style="position:fixed;right:16px;top:12px;z-index:9999;'
                    'padding:6px 12px;border-radius:7px;background:#1565c0;color:#fff;'
                    'font:600 12px/1.4 sans-serif;text-decoration:none;box-shadow:0 2px 8px rgba(0,0,0,.15)">'
                    '← 返回测试看板</a>')
            h = h.replace("</body>", back + "\n</body>")
        INDEX.write_text(h, encoding="utf-8")
        print("已汉化页面标题与语言标记，移除外网统计脚本并添加返回看板入口")

    # 报告大标题：来自 widgets/summary.json 的 reportName
    summary = REPORT / "widgets" / "summary.json"
    if summary.exists():
        import json as _json
        d = _json.loads(summary.read_text(encoding="utf-8"))
        d["reportName"] = "商品订单管理系统 · 自动化测试详细报告"
        summary.write_text(_json.dumps(d, ensure_ascii=False), encoding="utf-8")
        print("已设置中文报告大标题")


if __name__ == "__main__":
    main()
