// Jenkins 持续集成流水线：OMS 仓储自动化测试
// 前置条件：Jenkins 安装 Python 3.11+、Node.js 20+、Chrome/Chromedriver、Allure 插件
pipeline {
    agent any

    environment {
        PYTHON = 'python'
        UI_BROWSER = 'chrome'
        UI_HEADLESS = '1'
        UI_BASE_URL = 'http://localhost:5173'
    }

    options {
        timeout(time: 60, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '10'))
    }

    stages {
        stage('1. 检出代码') {
            steps {
                checkout scm
            }
        }

        stage('2. 安装依赖') {
            steps {
                bat """
                    call ${PYTHON} -m pip install --upgrade pip
                    call ${PYTHON} -m pip install -r backend\\requirements.txt
                    call ${PYTHON} -m pip install -r selenium_tests\\requirements.txt
                """
                dir('frontend') {
                    bat 'npm install'
                }
            }
        }

        stage('3. 初始化数据库') {
            steps {
                dir('backend') {
                    bat "${PYTHON} init_db.py"
                    bat "${PYTHON} seed.py"
                }
            }
        }

        stage('4. 启动前后端服务') {
            steps {
                dir('backend') {
                    bat "start /B ${PYTHON} main.py > ..\\selenium_tests\\logs\\jenkins_backend.log 2>&1"
                }
                dir('frontend') {
                    bat 'start /B npm run dev > ..\\selenium_tests\\logs\\jenkins_frontend.log 2>&1'
                }
                // 等待服务就绪
                bat """
                    powershell -Command "
                      for (\$i=0; \$i -lt 30; \$i++) {
                        try {
                          \$be = (Invoke-WebRequest http://localhost:8000/docs -UseBasicParsing -TimeoutSec 2).StatusCode
                          \$fe = (Invoke-WebRequest http://localhost:5173 -UseBasicParsing -TimeoutSec 2).StatusCode
                          if (\$be -eq 200 -and \$fe -eq 200) { Write-Host '服务就绪'; exit 0 }
                        } catch {}
                        Start-Sleep -Seconds 2
                      }
                      Write-Host '服务启动超时'; exit 1
                    "
                """
            }
        }

        stage('5. 运行自动化测试') {
            steps {
                dir('selenium_tests') {
                    bat "${PYTHON} -m pytest testcases/ -q --alluredir=reports/allure-results"
                }
            }
        }

        stage('6. 生成 Allure 报告') {
            steps {
                dir('selenium_tests') {
                    bat "${PYTHON} -c \"import zh_allure; zh_allure.main()\" || exit /b 0"
                    bat "${PYTHON} -c \"import report_viewer; report_viewer.build()\" || exit /b 0"
                }
                allure includeProperties: false,
                       jdk: '',
                       results: [[path: 'selenium_tests/reports/allure-results']]
            }
        }
    }

    post {
        always {
            // 持续集成邮件通知：测试结束后发送中文测试报告（含 Allure/看板入口 + 看板附件）
            // 在 Jenkins「系统管理 -> 系统配置 -> 全局属性 -> 环境变量」中按需配置：
            //   SMTP_HOST / SMTP_PORT / SMTP_USER / SMTP_PASSWORD(邮箱授权码) / MAIL_TO
            // 未配置时 send_report.py 会打印提示并跳过，不影响构建结果。
            // 如使用凭据管理，可改为 withCredentials([usernamePassword(...)]) { ... }。
            dir('selenium_tests') {
                bat "${PYTHON} send_report.py || exit /b 0"
            }
            // 归档报告与日志
            archiveArtifacts artifacts: 'selenium_tests/reports/**/*,selenium_tests/logs/*.log',
                             allowEmptyArchive: true
            // 清理后台服务进程
            bat """
                powershell -Command "Get-CimInstance Win32_Process | Where-Object { \$_.CommandLine -match 'main.py|uvicorn|vite' -and \$_.Name -like 'python*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force -ErrorAction SilentlyContinue }"
            """
            echo "构建完成：${currentBuild.currentResult}"
        }
        success {
            echo '✅ 自动化测试全部通过'
        }
        failure {
            echo '❌ 自动化测试存在失败，请查看 Allure 报告'
        }
    }
}
