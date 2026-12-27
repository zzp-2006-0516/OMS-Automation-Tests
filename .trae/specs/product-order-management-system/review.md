# 商品订单管理系统 - Independent Review

## Checkpoints

- [x] CP-R1: 前端可构建运行并访问
  - **Type**: `rule`
  - **Covers**: AC-1
  - **Evidence**: `npm run build` 成功（`✓ built in 7.29s`，vue-tsc 无类型错误）；`http://localhost:5173` 返回 200，title=商品订单管理系统；经 5173 代理 `/api/auth/login` 返回 admin token，代理生效。
- [x] CP-R2: 后端可启动并提供 Swagger
  - **Type**: `rule`
  - **Covers**: AC-2
  - **Evidence**: `/docs` 200；`/openapi.json` 列出 17 条路径，覆盖 auth/goods/cart/orders/test 全部接口。
- [x] CP-R3: 登录与角色鉴权（错误提示可区分、越权 403）
  - **Type**: `rule`
  - **Covers**: AC-3, FR-AUTH-1~4
  - **Evidence**: admin/user1 登录 200 返 token；错误密码 `4002 密码错误，请重新输入`；不存在用户 `4001 用户不存在`；无 token → HTTP 401「未登录或缺少认证令牌」；user1 调 POST /api/goods、GET /api/orders/all → 403「无权限访问，该操作需要管理员权限」。
- [x] CP-R4: 商品管理 CRUD 与校验（负库存拦截、被引用删除拒绝、模糊查询分页）
  - **Type**: `rule`
  - **Covers**: AC-4, FR-GOODS-1~5
  - **Evidence**: 负库存 `4103 商品库存不能为负数`、负价 `4104`；删除被购物车引用商品 `4105 该商品已被购物车引用，禁止删除`；name=键盘 total=1；user1 列表仅上架 total=8（admin 共 10）。
- [x] CP-R5: 上下架与购物车约束（下架/超库存/小于1 三类独立提示）
  - **Type**: `rule`
  - **Covers**: AC-5, FR-CART-1~2
  - **Evidence**: 下架 id4 加购 `4202 商品已下架，无法加入购物车`；stock=1 加 2 → `4203`；数量 0 → `4204 购买数量不能小于 1`；缺货 stock=0 → `4203`。三类 code/message 独立可区分。
- [x] CP-R6: 购物车操作（改数量/单删/批删/勾选/生成订单/分页）
  - **Type**: `rule`
  - **Covers**: AC-6, FR-CART-3~5
  - **Evidence**: 改数量(1→2→1)、勾选/取消、单删、批删(deleted=1)、分页(page2/size2 → list:[] total:1)、生成订单均成功。
- [x] CP-R7: 订单生成库存二次校验与扣减
  - **Type**: `rule`
  - **Covers**: AC-7, FR-ORDER-1~2
  - **Evidence**: 库存置 0 下单 → `4303 库存不足，无法下单：无线鼠标(需求1/库存0)`，订单未生成；恢复后下单成功，机械键盘 49→47、鼠标 1→0，对应购物车项已清空。
- [x] CP-R8: 订单取消归还库存
  - **Type**: `rule`
  - **Covers**: AC-8, FR-ORDER-3
  - **Evidence**: 取消后机械键盘 47→49、鼠标 0→1，状态变 cancelled；重复取消 → `4304 仅待付款订单可以取消`。
- [x] CP-R9: 管理员订单筛选与标记完成
  - **Type**: `rule`
  - **Covers**: AC-9, FR-ORDER-4~5
  - **Evidence**: `/api/orders/all?status=pending_paid` total=2；标记已付款订单完成 → 200「订单已标记为已完成」，status=completed；普通用户仅见自己订单。
- [x] CP-R10: UI 元素 data-testid 覆盖（输入框/按钮/表格/弹窗/提示）
  - **Type**: `rule`
  - **Covers**: AC-10, FR-TEST-UI
  - **Evidence**: Grep 统计 7 个 .vue 共 125 处 data-testid：Login（输入/按钮/login-error-msg/tips）、GoodsManage（搜索/表格列/行内 edit·toggle·delete 动态 id/弹窗/分页）、Cart（勾选/数量/批删/生成订单/分页）、MyOrders 与 AllOrders（筛选/表格/详情弹窗/完成·取消·付款动态 id）、GoodsList（16 处）、Layout（菜单/登出）。
- [x] CP-R11: 接口统一返回格式与错误 message 清晰可区分
  - **Type**: `rule`
  - **Covers**: AC-11, FR-TEST-API
  - **Evidence**: 全部接口返回 `{code,message,data}`；抽样 10+ 异常 message 各异且具体（4001/4002/4103/4104/4105/4202/4203/4204/4303/4304），无笼统「操作失败」。
- [x] CP-R12: 测试专用日志接口可用
  - **Type**: `rule`
  - **Covers**: AC-12, FR-TEST-LOG
  - **Evidence**: `/api/test/get-operation-logs` total=9，含 username/action/target/created_at；`?action=create_order` count=1；无需鉴权。
- [x] CP-R13: 种子数据丰富度（账号/上下架商品/购物车/4 种状态订单/库存告急）
  - **Type**: `rule`
  - **Covers**: AC-13, FR-TEST-SEED
  - **Evidence**: admin/user1/user2；10 商品（上架充足 / 下架×2 笔记本+摄像头 / stock=0 USB集线器 / stock=1 无线鼠标告急）；user1 购物车 3 条；4 种状态订单 + user2 待付款；库存与状态一致。
- [x] CP-R14: 一键启动与 PyCharm 可运行
  - **Type**: `rule`
  - **Covers**: AC-14, NFR-2
  - **Evidence**: start.bat 步骤完整（装依赖→建表→seed→启动前后端）；backend/main.py 入口、requirements.txt 齐全；README 第六节详述 PyCharm 打开 backend 流程。
- [x] CP-U1: 项目结构与文档完整性
  - **Type**: `rubric`
  - **Covers**: AC-15
  - **Scale**: 1-5
  - **Anchors**: 1 = 结构混乱缺文档; 3 = 基本可用但步骤不全; 5 = 结构清晰，README 覆盖依赖/初始化/seed/启动/PyCharm 全部步骤
  - **Pass Threshold**: >= 4
  - **Evidence**: 评分 5/5。前后端分离清晰；README 覆盖技术栈/目录/环境/一键启动/分步启动/PyCharm/账号/测试友好设计（data-testid 表 + 错误码表）/种子场景/业务规则/FAQ。
- [x] CP-U2: 业务层可测试性架构（Service/DAO 分层 + 约束 + 可单测调用）
  - **Type**: `rubric`
  - **Covers**: AC-16, FR-TEST-ARCH
  - **Scale**: 1-5
  - **Anchors**: 1 = 逻辑全堆路由层无分层; 3 = 有分层但耦合; 5 = Service/DAO 清晰分离，表有外键非空约束，可直接 import 调用单测
  - **Pass Threshold**: >= 4
  - **Evidence**: 评分 5/5。api→services→dao 三层清晰分离；模型含外键(ondelete CASCADE/RESTRICT)、非空、CheckConstraint(stock≥0/price≥0/quantity≥1)、UniqueConstraint、order_no 唯一；service 可直接 import 传 Session 单测。

- [x] CP-R15: 用户注册（正常 + 3 类非法场景可区分 + 可登录）
  - **Type**: `rule`
  - **Covers**: AC-17, FR-AUTH-5
  - **Evidence**: 实测：正常注册 200（role=user）；重复用户名 `4004 用户名【testuser】已被注册，请更换`；密码过短「密码长度不能少于 6 位」；两次不一致「两次输入的密码不一致」；用户名过短「用户名长度需为 3-20 个字符」；新用户可登录；register 写入操作日志。前端构建通过，浏览器验证注册页元素与返回登录链接可用。
- [x] CP-R16: 多标签页导航（自动添加/切换/关闭）
  - **Type**: `rule`
  - **Covers**: AC-18, FR-NAV-1
  - **Evidence**: 浏览器验证：admin 打开 商品管理、全部订单后标签栏出现两个标签；点击标签正确切换页面；点击关闭图标后标签移除；控制台无 error/warning。tabs 状态 localStorage 持久化，登录/退出清空。

## Review History

### Review R7（后端未启动时的友好提示）
- **Result**: `pass`
- **Evidence**: 仅启动前端、后端关闭时：登录页显示黄色横幅「未检测到后端服务…」；提交登录显示中文「后端服务异常或未启动，请确认已在 backend 目录运行 python main.py（http://localhost:8000）」，控制台无未处理异常；启动后端后横幅消失，admin/admin123 登录成功进入商品管理。`vue-tsc + vite build` 通过。
- **Findings**:
  - 已修复：Vite 代理在后端未启动时返回 HTTP 500，此前显示英文 `Request failed with status code 500`；现统一映射为中文明确指引，并对 404/超时分别提示。
  - 已加固：5 个列表页的请求增加 catch，消除后端不可用时的 Unhandled Promise Rejection。

### Review R6（预置账号登录兼容）
- **Result**: `pass`
- **Evidence**: 数据库确认存在 admin/user1/user2；接口实测 admin/admin123、user1/user123 均 200；增加用户名 trim 后，`'  admin  '`、`' user1 '` 也能登录（原返回 4001）。浏览器实测两个预置账号经 UI 均登录成功并进入对应角色首页，控制台无错误。
- **Findings**:
  - 已修复：登录未去除用户名首尾空格，复制粘贴易导致「用户不存在」；后端与前端登录均改为 trim 用户名（密码保持原样）。

### Review R5（注册跳转与提示体验完善）
- **Result**: `pass`
- **Evidence**: 浏览器实测：登录页点击「注册新账号」平滑跳转注册页（含返回登录按钮、品牌区、表单、密码强度条）；点击「返回登录」回到登录页；登录错误仅展示一条页面提示（无重复弹窗）；控制台无错误。`vue-tsc + vite build` 通过。
- **Findings**:
  - 已完善：新增全局页面切换过渡（App.vue）；请求层支持 `silent`，登录/注册错误仅由页面展示一次；注册页新增顶部「返回登录」（testid `register-back-btn`）并优化跳转。

### Review R4（注册功能完善）
- **Result**: `pass`
- **Evidence**: 后端 7 项实测通过：合法注册（含下划线）200、非法字符「用户名只能包含字母、数字和下划线」、首尾空格自动去除、重复 4004、密码过短、两次不一致、新用户可登录。前端 `vue-tsc + vite build` 通过；浏览器实测注册页新布局（左品牌区 + 右表单 + 密码强度条）、注册成功自动登录并显示新用户名、重复注册被拒、退出后登录页用户名自动填充。
- **Findings**:
  - 已增强：后端增加用户名字符集校验与 trim；前端注册页与登录页视觉统一，新增密码强度提示（testid `register-strength`）与实时确认密码校验；注册成功后写入 `oms_remember_username`，与登录页「记住用户名」联动。

### Review R3（登录界面改版 + 退出登录修复）
- **Result**: `pass`
- **Evidence**: 浏览器实测：登录页呈现「左品牌区 + 右表单」新布局，含记住用户名复选框与测试账号提示；user1 登录成功跳转 /goods；点击退出登录→取消，保持登录；再次退出→确定退出，跳转 /login 且 localStorage 清空，控制台无错误。`vue-tsc + vite build` 通过。
- **Findings**:
  - 已修复：原 `handleLogout` 中 `.catch(() => {})` 会吞掉「取消」分支，导致点取消也退出；改为显式 try/catch 并在取消时 return，确认后才登出。
  - 已加固：退出改用 `router.replace`；`oms_user`/`oms_tabs` 的 localStorage 解析增加容错，脏数据自动丢弃，避免登录态卡死。

### Review R2（增量需求：注册 + 多标签页）
- **Result**: `pass`
- **Evidence**: 后端注册接口 7 项场景全部通过（独立脚本实测）；前端 `vue-tsc + vite build` 无类型错误；浏览器端到端验证注册页跳转、Tab 自动生成/切换/关闭均正常，控制台无错误。
- **Findings**: 无 actionable；无 advisory。

### Review R1
- **Result**: `pass`
- **Evidence**: 独立审查员（只读，未改代码）实测后端全部接口与前端构建、代理、DOM testid 源码，16/16 检查点通过；CP-U1、CP-U2 均 5 分（阈值 ≥4）。
  - 后端：启动后 /docs 200、/openapi.json 17 路径；实测登录/鉴权/商品/购物车/订单/日志接口返回体均符合预期。
  - 前端：PATH 前缀加 node v20 后 `npm run dev` 5173 返回 200；经 5173 代理登录成功；`npm run build` → `✓ built in 7.29s`。
- **Findings**:
  - Advisory（低，已在审查后清理）: `backend/app/services/order_service.py` cancel_order 中 `goods = it.goods ...` 为死代码，已被 `goods_dao.get_by_id` 覆盖 → 已移除该行并将 goods_dao 提升至模块顶部导入。
  - Advisory（低，不影响运行）: `npm run build` index chunk 1.28MB（gzip 417kB）体积告警，可按需 manualChunks 分包。
  - 无 actionable 问题。
