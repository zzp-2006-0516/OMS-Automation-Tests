"""持续集成测试报告邮件通知（纯标准库，无新增依赖）。

设计目标：
  1. 与 CI 解耦：环境变量优先，其次本机 mail_config.local.json（不进 git），
     本地 / GitHub Actions / Jenkins 三处复用同一份代码；
  2. Credentials 不进仓库：SMTP 授权码来自环境变量、CI Secrets 或被 .gitignore 排除的本机配置；
  3. 安全降级：未配置 SMTP 时打印提示并跳过，绝不阻断构建或测试主流程；
  4. 中文可读：正文为内联样式 HTML，汇总 + 模块分布 + 失败明细 + 报告入口，
     并附上自包含的中文可视化看板 dashboard.html 作为附件。

环境变量：
  MAIL_ENABLED        1/0，默认自动（配置齐全即启用）
  SMTP_HOST           smtp.qq.com / smtp.163.com / smtp.gmail.com ...
  SMTP_PORT           465(SSL) / 587(STARTTLS)，默认 465
  SMTP_USER           发件邮箱
  SMTP_PASSWORD       邮箱「授权码 / 应用专用密码」，不是登录密码
  SMTP_SSL            默认 1；置 0 且 SMTP_STARTTLS=1 时使用 STARTTLS
  SMTP_STARTTLS       默认 0
  MAIL_FROM           发件人，默认同 SMTP_USER
  MAIL_TO             收件人，逗号分隔
  MAIL_SUBJECT_PREFIX 主题前缀
  REPORT_URL          Allure 在线报告地址（CI 自动注入 GitHub Pages 地址）
  DASHBOARD_URL       看板地址
  MAIL_DRY_RUN        1 = 只生成 HTML 预览不发送
  MAIL_PREVIEW        预览文件路径，默认 reports/mail-preview.html

本机配置文件（可选，已被 .gitignore 排除）：
  selenium_tests/mail_config.local.json
  {"SMTP_HOST":"smtp.qq.com","SMTP_PORT":"465","SMTP_USER":"你的QQ号@qq.com",
   "SMTP_PASSWORD":"16位授权码","MAIL_TO":"收件人@qq.com"}
"""
import html
import json
import os
import smtplib
import sys
import zipfile
from datetime import datetime
from email.message import EmailMessage
from email.utils import formataddr
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
RESULTS = REPORTS / "allure-results"


# ---------------------------------------------------------------- 数据汇总
def collect():
    """统计 allure-results；与看板 report_viewer.collect_data() 口径一致。"""
    cases = []
    for f in sorted(RESULTS.glob("*-result.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
        except Exception:
            continue
        labels = {x.get("name"): x.get("value", "") for x in d.get("labels", [])}
        msg = ""
        if d.get("status") != "passed" and d.get("statusDetails"):
            msg = (d["statusDetails"].get("message", "") or "").strip()
        cases.append({
            "status": d.get("status", "unknown"),
            "module": labels.get("feature", "未分类"),
            "name": d.get("name", ""),
            "duration": max(0.0, (d.get("stop", 0) - d.get("start", 0)) / 1000),
            "error": msg[:300],
        })
    per = {}
    for c in cases:
        m = per.setdefault(c["module"], {"total": 0, "passed": 0})
        m["total"] += 1
        if c["status"] == "passed":
            m["passed"] += 1
    modules = [{"name": k, **v} for k, v in sorted(per.items())]
    total = len(cases)
    passed = sum(1 for c in cases if c["status"] == "passed")
    failed = sum(1 for c in cases if c["status"] in ("failed", "broken"))
    duration = sum(c["duration"] for c in cases)
    start = min([json.loads(f.read_text(encoding="utf-8")).get("start", 0)
                 for f in RESULTS.glob("*-result.json")] or [0])
    stop = max([json.loads(f.read_text(encoding="utf-8")).get("stop", 0)
                for f in RESULTS.glob("*-result.json")] or [0])
    return {
        "total": total, "passed": passed, "failed": failed,
        "rate": round(passed / total * 100, 1) if total else 0.0,
        "duration": duration, "span": max(0, (stop - start) / 1000),
        "modules": modules, "cases": cases,
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def ci_context():
    """识别运行环境，生成邮件中的「构建信息」区块。"""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        run_id = os.environ.get("GITHUB_RUN_ID", "")
        return {
            "platform": "GitHub Actions 持续集成",
            "rows": [
                ("触发方式", os.environ.get("GITHUB_EVENT_NAME", "push")),
                ("代码仓库", repo),
                ("分支", os.environ.get("GITHUB_REF_NAME", "-")),
                ("提交", (os.environ.get("GITHUB_SHA", "") or "")[:7] or "-"),
                ("构建编号", "#" + os.environ.get("GITHUB_RUN_NUMBER", "-")),
                ("触发人", os.environ.get("GITHUB_ACTOR", "-")),
            ],
            "log_url": (f"{server}/{repo}/actions/runs/{run_id}" if repo and run_id else ""),
        }
    if os.environ.get("JENKINS_URL"):
        return {
            "platform": "Jenkins 持续集成",
            "rows": [
                ("任务名称", os.environ.get("JOB_NAME", "-")),
                ("构建编号", "#" + os.environ.get("BUILD_NUMBER", "-")),
                ("分支", os.environ.get("GIT_BRANCH", "-") or "-"),
                ("提交", (os.environ.get("GIT_COMMIT", "") or "")[:7] or "-"),
                ("工作目录", os.environ.get("WORKSPACE", "-") or "-"),
            ],
            "log_url": os.environ.get("BUILD_URL", "") or "",
        }
    return {
        "platform": "本地看板 / 命令行执行",
        "rows": [
            ("执行方式", "python run.py all --report 或 python send_report.py"),
            ("操作系统", os.environ.get("OS", "Windows")),
            ("执行账户", os.environ.get("USERNAME", "-") or "-"),
        ],
        "log_url": "",
    }


def report_urls():
    """报告 / 看板入口：优先用 CI 注入的在线地址，否则回退到本地看板。"""
    report = os.environ.get("REPORT_URL", "").strip()
    dashboard = os.environ.get("DASHBOARD_URL", "").strip()
    if not report:
        try:
            ex = json.loads((RESULTS / "executor.json").read_text(encoding="utf-8"))
            report = ex.get("reportUrl", "")
        except Exception:
            report = ""
    if not report:
        report = "http://localhost:8900/allure-report/index.html"
    if not dashboard:
        dashboard = "http://localhost:8900/dashboard"
    return report, dashboard


# ---------------------------------------------------------------- HTML 正文
def build_html(stats, ctx):
    ok = stats["failed"] == 0 and stats["total"] > 0
    color = "#16a34a" if ok else "#dc2626"
    badge = "全部通过" if ok else "存在失败"
    report, dashboard = report_urls()
    esc = lambda s: html.escape(str(s))

    mod_rows = "".join(
        f'<tr><td style="padding:8px 12px;border-bottom:1px solid #eef1f5">{esc(m["name"])}</td>'
        f'<td align="center" style="padding:8px 12px;border-bottom:1px solid #eef1f5">{m["total"]}</td>'
        f'<td align="center" style="padding:8px 12px;border-bottom:1px solid #eef1f5;color:#16a34a">{m["passed"]}</td>'
        f'<td align="center" style="padding:8px 12px;border-bottom:1px solid #eef1f5;color:'
        f'{"#16a34a" if m["passed"] == m["total"] else "#dc2626"}">'
        f'{round(m["passed"] / m["total"] * 100, 1) if m["total"] else 0}%</td></tr>'
        for m in stats["modules"]
    )
    info_rows = "".join(
        f'<tr><td style="padding:6px 12px;color:#7b8794">{esc(k)}</td>'
        f'<td style="padding:6px 12px;word-break:break-all">{esc(v)}</td></tr>'
        for k, v in ctx["rows"]
    )
    failed_cases = [c for c in stats["cases"] if c["status"] != "passed"]
    fail_block = ""
    if failed_cases:
        items = "".join(
            f'<li style="margin-bottom:8px"><b>{esc(c["name"])}</b>'
            f' <span style="color:#7b8794">（{esc(c["module"])}）</span>'
            f'<div style="color:#dc2626;font-size:12px;margin-top:2px">{esc(c["error"] or c["status"])}</div></li>'
            for c in failed_cases[:10]
        )
        more = (f'<p style="color:#7b8794;font-size:12px">另有 {len(failed_cases) - 10} 条，详见报告</p>'
                if len(failed_cases) > 10 else "")
        fail_block = (
            '<div style="margin-top:22px"><h3 style="font-size:15px;color:#dc2626;margin-bottom:10px">'
            f'失败用例明细（{len(failed_cases)}）</h3><ul style="padding-left:20px;font-size:13px">{items}</ul>{more}</div>'
        )
    log_link = (f' · <a href="{esc(ctx["log_url"])}" style="color:#2563eb">查看构建日志</a>'
                if ctx["log_url"] else "")

    def btn(url, text, bg):
        return (f'<a href="{esc(url)}" style="display:inline-block;background:{bg};color:#fff;'
                f'padding:10px 20px;border-radius:6px;text-decoration:none;font-size:14px;'
                f'margin-right:10px">{esc(text)}</a>')

    return f"""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>自动化测试报告</title></head>
<body style="margin:0;padding:24px;background:#f4f6f9;font-family:'Microsoft YaHei',Arial,sans-serif;color:#1f2933">
<div style="max-width:720px;margin:0 auto;background:#fff;border-radius:10px;padding:28px;box-shadow:0 2px 10px rgba(0,0,0,.06)">
  <div style="border-bottom:2px solid #eef1f5;padding-bottom:16px;margin-bottom:20px">
    <h1 style="font-size:22px;margin:0 0 6px">商品订单管理系统 · 自动化测试报告</h1>
    <div style="font-size:13px;color:#7b8794">{esc(ctx['platform'])} 自动发送 · {stats['generated']}</div>
  </div>
  <div style="background:{'#f0fdf4' if ok else '#fef2f2'};border-left:4px solid {color};padding:14px 18px;border-radius:6px;margin-bottom:20px">
    <span style="font-size:18px;font-weight:bold;color:{color}">{badge}</span>
    <span style="font-size:13px;color:#52606d;margin-left:12px">共 {stats['total']} 条用例，通过 {stats['passed']}，失败 {stats['failed']}，通过率 {stats['rate']}%</span>
  </div>
  <table width="100%" style="border-collapse:collapse;margin-bottom:22px"><tr>
    <td align="center" style="background:#f8fafc;padding:14px;border-radius:6px"><div style="font-size:24px;font-weight:bold">{stats['total']}</div><div style="font-size:12px;color:#7b8794">用例总数</div></td>
    <td width="8"></td>
    <td align="center" style="background:#f8fafc;padding:14px;border-radius:6px"><div style="font-size:24px;font-weight:bold;color:#16a34a">{stats['passed']}</div><div style="font-size:12px;color:#7b8794">通过</div></td>
    <td width="8"></td>
    <td align="center" style="background:#f8fafc;padding:14px;border-radius:6px"><div style="font-size:24px;font-weight:bold;color:#dc2626">{stats['failed']}</div><div style="font-size:12px;color:#7b8794">失败</div></td>
    <td width="8"></td>
    <td align="center" style="background:#f8fafc;padding:14px;border-radius:6px"><div style="font-size:24px;font-weight:bold;color:{color}">{stats['rate']}%</div><div style="font-size:12px;color:#7b8794">通过率</div></td>
  </tr></table>
  <h3 style="font-size:15px;margin:0 0 10px">各模块执行情况</h3>
  <table width="100%" style="border-collapse:collapse;font-size:13px;background:#fafbfc;border-radius:6px">
    <tr style="background:#eef2f7;color:#52606d"><th align="left" style="padding:8px 12px">功能模块</th><th style="padding:8px 12px">用例</th><th style="padding:8px 12px">通过</th><th style="padding:8px 12px">通过率</th></tr>
    {mod_rows}
  </table>
  {fail_block}
  <h3 style="font-size:15px;margin:22px 0 10px">构建信息</h3>
  <table style="font-size:13px">{info_rows}
    <tr><td style="padding:6px 12px;color:#7b8794">执行耗时</td><td style="padding:6px 12px">{stats['span']:.0f} 秒（用例累计 {stats['duration']:.0f} 秒）</td></tr>
    <tr><td style="padding:6px 12px;color:#7b8794">测试框架</td><td style="padding:6px 12px">Selenium + pytest + PO 模式 + YAML 数据驱动 + Allure</td></tr>
  </table>
  <div style="margin:24px 0 8px">
    {btn(report, '查看 Allure 详细报告', '#2563eb')}
    {btn(dashboard, '打开可视化测试看板', '#0f766e')}
  </div>
  <div style="font-size:12px;color:#7b8794">如无法点击，请复制地址到浏览器：<br>{esc(report)}{log_link}</div>
  <div style="border-top:1px solid #eef1f5;margin-top:22px;padding-top:14px;font-size:12px;color:#9aa5b1">
    本邮件由持续集成流水线在测试结束后自动发送；附件为自包含的中文可视化看板，可直接用浏览器打开查看全部用例明细。
  </div>
</div></body></html>"""


def build_plain(stats, ctx):
    report, dashboard = report_urls()
    lines = [
        f"商品订单管理系统 · 自动化测试报告（{ctx['platform']}）",
        f"结果：{stats['total']} 条用例，通过 {stats['passed']}，失败 {stats['failed']}，通过率 {stats['rate']}%",
        f"生成时间：{stats['generated']}", "", "各模块执行情况：",
    ]
    lines += [f"  - {m['name']}: {m['passed']}/{m['total']}" for m in stats["modules"]]
    lines += ["", f"Allure 详细报告：{report}", f"可视化看板：{dashboard}"]
    return "\n".join(lines)


# ---------------------------------------------------------------- 发送
LOCAL_CONFIG = ROOT / "mail_config.local.json"


def _local_cfg():
    """读取本机邮件配置（不进 git）；任何异常都退化为未配置。"""
    try:
        if LOCAL_CONFIG.exists():
            d = json.loads(LOCAL_CONFIG.read_text(encoding="utf-8"))
            if isinstance(d, dict):
                return {str(k).upper(): str(v).strip() for k, v in d.items() if v is not None}
    except Exception:
        pass
    return {}


def _env(name, local, default=""):
    """环境变量优先，其次本机配置文件，最后默认值。"""
    v = os.environ.get(name)
    if v is None or not str(v).strip():
        v = local.get(name, default)
    return str(v).strip()


def _cfg():
    local = _local_cfg()
    return {
        "host": _env("SMTP_HOST", local),
        "port": int(_env("SMTP_PORT", local, "465") or 465),
        "user": _env("SMTP_USER", local),
        "password": _env("SMTP_PASSWORD", local),
        "ssl": _env("SMTP_SSL", local, "1") not in ("0", "false", "False"),
        "starttls": _env("SMTP_STARTTLS", local, "0") in ("1", "true", "True"),
        "mail_from": _env("MAIL_FROM", local),
        "recipients": [x.strip() for x in _env("MAIL_TO", local).split(",") if x.strip()],
        "prefix": _env("MAIL_SUBJECT_PREFIX", local, "商品订单管理系统 · 自动化测试报告"),
        "dry_run": os.environ.get("MAIL_DRY_RUN", "0") in ("1", "true", "True"),
    }


def mail_status():
    """供看板展示的配置诊断：只返回脱敏信息，绝不返回授权码。"""
    c = _cfg()
    miss = _missing(c)
    env_hit = any(os.environ.get(k) for k in
                  ("SMTP_HOST", "SMTP_USER", "SMTP_PASSWORD", "MAIL_TO"))
    return {
        "configured": not miss and os.environ.get("MAIL_ENABLED", "auto") != "0",
        "missing": miss,
        "host": c["host"],
        "user": c["user"],
        "to": c["recipients"],
        "source": "环境变量" if env_hit else ("本机配置文件" if _local_cfg() else "无"),
        "dry_run": c["dry_run"],
        "disabled": os.environ.get("MAIL_ENABLED", "auto") == "0",
    }


def _missing(c):
    miss = []
    for k, label in (("host", "SMTP_HOST"), ("user", "SMTP_USER"),
                     ("password", "SMTP_PASSWORD")):
        if not c[k]:
            miss.append(label)
    if not c["recipients"]:
        miss.append("MAIL_TO")
    return miss


def _zip_allure():
    """把中文 Allure 报告打包为 zip 附件；保持相对目录，解压后可直接打开 index.html。"""
    src = REPORTS / "allure-report"
    if not (src / "index.html").exists():
        return None
    out = REPORTS / "Allure中文详细报告.zip"
    try:
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for f in sorted(src.rglob("*")):
                if f.is_file():
                    z.write(f, f.relative_to(src.parent))
        # 超过 20MB 不作为附件，避免被邮箱拒收
        return out if out.stat().st_size <= 20 * 1024 * 1024 else None
    except Exception:
        return None


def _attachments(msg, body):
    """测试结束后随邮件自动送达的报告文件，返回附件名清单。"""
    names = []
    msg.add_attachment(body.encode("utf-8"), maintype="text", subtype="html",
                       filename="自动化测试报告.html")
    names.append("自动化测试报告.html")
    dash = REPORTS / "dashboard.html"
    if dash.exists():
        msg.add_attachment(dash.read_bytes(), maintype="text", subtype="html",
                           filename="自动化测试可视化看板.html")
        names.append("自动化测试可视化看板.html")
    z = _zip_allure()
    if z:
        msg.add_attachment(z.read_bytes(), maintype="application", subtype="zip",
                           filename=z.name)
        names.append(z.name)
    return names


def send(stats=None, ctx=None):
    """发送报告邮件。返回 (ok: bool, message: str)。任何异常都不向上抛出。"""
    try:
        c = _cfg()
        if os.environ.get("MAIL_ENABLED", "auto") == "0":
            return False, "MAIL_ENABLED=0，已禁用邮件通知"
        stats = stats or collect()
        ctx = ctx or ci_context()
        if stats["total"] == 0:
            return False, "没有测试结果（allure-results 为空），跳过邮件通知"

        preview = Path(os.environ.get("MAIL_PREVIEW", str(REPORTS / "mail-preview.html")))
        preview.parent.mkdir(parents=True, exist_ok=True)
        body = build_html(stats, ctx)
        preview.write_text(body, encoding="utf-8")
        print(f"[邮件] 已生成 HTML 预览：{preview}")

        if c["dry_run"]:
            return True, "MAIL_DRY_RUN=1，仅生成预览未发送"
        miss = _missing(c)
        if miss:
            return False, "未配置邮件参数（" + ", ".join(miss) + "），跳过邮件通知（不影响构建）"

        ok_all = stats["failed"] == 0
        subject = f"[{('通过' if ok_all else '失败')} {stats['passed']}/{stats['total']}] {c['prefix']}"
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = formataddr(("自动化测试 CI", c["mail_from"] or c["user"]))
        msg["To"] = ", ".join(c["recipients"])
        msg.set_content(build_plain(stats, ctx))
        msg.add_alternative(body, subtype="html")

        attached = _attachments(msg, body)
        print(f"[邮件] 自动附带报告文件 {len(attached)} 个：" + "、".join(attached))

        if c["ssl"]:
            server = smtplib.SMTP_SSL(c["host"], c["port"], timeout=30)
        else:
            server = smtplib.SMTP(c["host"], c["port"], timeout=30)
            if c["starttls"]:
                server.starttls()
        with server:
            server.login(c["user"], c["password"])
            server.send_message(msg)
        return True, (f"报告邮件已发送至 {', '.join(c['recipients'])}"
                     f"（主题：{subject}；自动附带 {len(attached)} 个文件：{'、'.join(attached)}）")
    except Exception as e:
        return False, f"邮件发送失败（不影响构建）：{type(e).__name__}: {e}"


def main():
    import argparse
    ap = argparse.ArgumentParser(description="发送自动化测试报告邮件")
    ap.add_argument("--dry-run", action="store_true", help="只生成 HTML 预览，不发送")
    ap.add_argument("--to", help="覆盖收件人（逗号分隔）")
    ap.add_argument("--preview", help="预览文件输出路径")
    a = ap.parse_args()
    if a.dry_run:
        os.environ["MAIL_DRY_RUN"] = "1"
    if a.to:
        os.environ["MAIL_TO"] = a.to
    if a.preview:
        os.environ["MAIL_PREVIEW"] = a.preview
    ok, info = send()
    print("[邮件] " + info)
    sys.exit(0 if ok else 0)   # 邮件失败不阻断 CI


if __name__ == "__main__":
    main()
