@echo off
REM ============================================================
REM  持续集成邮件通知 - 本地配置样例（请勿填写真实授权码后提交到仓库）
REM  用法：复制本文件为 mail_config.bat，填入自己的授权码后双击运行，
REM        或在命令行先执行本文件再运行 python send_report.py
REM  参数含义见 README 14.5 与 common/report_mailer.py
REM ============================================================
set "SMTP_HOST=smtp.qq.com"
set "SMTP_PORT=465"
set "SMTP_USER=你的QQ号@qq.com"
set "SMTP_PASSWORD=16位邮箱授权码"
set "MAIL_TO=收件人@qq.com"
set "SMTP_SSL=1"
set "REPORT_URL=http://localhost:8900/allure-report/index.html"
set "DASHBOARD_URL=http://localhost:8900/dashboard"

echo 邮件配置已加载，正在发送测试报告 ...
python send_report.py
pause
