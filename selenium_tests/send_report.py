"""发送持续集成测试报告邮件（命令行入口）。

用法：
  python send_report.py                     # 按环境变量/SMTP 配置发送
  python send_report.py --dry-run           # 只生成 HTML 预览，不连接邮箱
  python send_report.py --to a@qq.com,b@163.com
  python send_report.py --preview reports/mail-preview.html

配置见 common/report_mailer.py 顶部说明，或 README「14.5 持续集成邮件通知」。
典型环境变量（Windows PowerShell）：
  $env:SMTP_HOST="smtp.qq.com"; $env:SMTP_PORT="465"
  $env:SMTP_USER="你的QQ号@qq.com"; $env:SMTP_PASSWORD="邮箱授权码"
  $env:MAIL_TO="收件人@qq.com"; python send_report.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common.report_mailer import main  # noqa: E402

if __name__ == "__main__":
    main()
