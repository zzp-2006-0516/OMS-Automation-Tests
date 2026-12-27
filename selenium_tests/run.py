"""测试启动器：支持单模块启动 / 一键全部启动 / 生成可视化报告。

用法：
  python run.py list              列出所有测试模块
  python run.py 1                 启动模块 1（登录），可多选：python run.py 1 3 5
  python run.py all               启动全部模块
  python run.py report            基于已有结果生成并打开 Allure 可视化报告
  python run.py all --report      跑完全部并生成报告
  python run.py serve             启动带「主动测试按钮」的可视化看板服务
"""
import sys
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "reports" / "allure-results"

MODULES = {
    "1": ("test_01_login.py", "登录模块"),
    "2": ("test_02_register.py", "注册模块"),
    "3": ("test_03_goods_browse.py", "商品浏览模块"),
    "4": ("test_04_cart_order.py", "购物车与下单模块"),
    "5": ("test_05_admin_goods.py", "后台商品管理模块"),
    "6": ("test_06_admin_orders.py", "后台订单管理模块"),
    "7": ("test_07_inbound.py", "仓储-入库管理模块"),
    "8": ("test_08_outbound.py", "仓储-出库管理模块"),
    "9": ("test_09_inventory.py", "仓储-库存/仓库/报表模块"),
}


def list_modules():
    print("\n可启动的测试模块：")
    print("-" * 46)
    for k, (f, name) in MODULES.items():
        print(f"  [{k}] {name:<16} ({f})")
    print("-" * 46)
    print("  用法: python run.py 1        # 单独启动登录模块")
    print("        python run.py 1 3 5    # 启动多个模块")
    print("        python run.py all      # 启动全部模块\n")


def run_tests(keys, want_report=False):
    files = [MODULES[k][0] for k in keys if k in MODULES]
    if not files:
        print("错误：无效的模块编号，请先执行 python run.py list")
        return
    if want_report and RESULTS.exists():
        # 归档旧结果（移动而非删除），避免批量删除触发安全策略
        archive_root = ROOT / "reports" / "_archive"
        archive_root.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        try:
            RESULTS.rename(archive_root / f"allure-results_{stamp}")
        except OSError:
            pass
    RESULTS.mkdir(parents=True, exist_ok=True)

    targets = [f"testcases/{f}" for f in files]
    print(f"\n>>> 启动测试：{', '.join(files)}")
    cmd = [sys.executable, "-m", "pytest", *targets,
           f"--alluredir={RESULTS}", "-v"]
    code = subprocess.call(cmd, cwd=str(ROOT))
    if want_report:
        generate_report()
    return code


def generate_report():
    """生成 Allure 可视化报告（HTML），并生成自包含看板。"""
    print("\n>>> 生成 Allure 可视化报告 ...")
    out = ROOT / "reports" / "allure-report"
    # npm 安装的 Allure CLI（国内镜像安装，见 tools/）
    allure_cmd = ROOT / "tools" / "node_modules" / ".bin" / "allure.cmd"
    if allure_cmd.exists():
        # 归档旧报告（Allure 不带 --clean 时拒绝覆盖已占用目录）
        if out.exists():
            archive_root = ROOT / "reports" / "_archive"
            archive_root.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            try:
                out.rename(archive_root / f"allure-report_{stamp}")
            except OSError:
                pass
        subprocess.call([str(allure_cmd), "generate", str(RESULTS),
                         "-o", str(out)])
        # 界面汉化：把 Allure 英文界面替换为中文
        try:
            import zh_allure
            zh_allure.main()
        except Exception as e:
            print(f"汉化失败: {e}")
        print(f"Allure 报告已生成（中文界面）: {out / 'index.html'}")
    else:
        print("[提示] 未找到 Allure CLI，仅生成自包含看板 dashboard.html")
    # 自包含可视化看板（不依赖 CLI）
    try:
        import report_viewer
        report_viewer.build()
    except Exception as e:
        print(f"看板生成失败: {e}")
    return out / "index.html" if (out / "index.html").exists() else ROOT / "reports" / "dashboard.html"


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "help", "list"):
        list_modules()
        return
    want_report = "--report" in args
    args = [a for a in args if a != "--report"]
    if args[0] == "all":
        run_tests(list(MODULES.keys()), want_report)
    elif args[0] == "report":
        generate_report()
    elif args[0] == "serve":
        import dashboard_server
        dashboard_server.main(open_browser=True)
    else:
        run_tests(args, want_report)


if __name__ == "__main__":
    main()
