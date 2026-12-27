# 商品订单管理系统 - Product Requirements Document

## Overview
- **Summary**: 构建一套前后端分离的商品订单管理系统（商品管理、购物车、订单管理三大模块），作为《软件工程综合实训I（测试开发方向）》自动化测试的被测系统（SUT），可通过浏览器访问，PyCharm 可直接打开后端编译运行。
- **Purpose**: 提供一个业务规则清晰、接口可测、UI 元素可定位、数据场景丰富的被测系统，支撑 UI 自动化、接口自动化与单元测试的等价类/边界值验证。
- **Target Users**: 管理员（admin）、普通用户（user1）、测试开发人员。

## Goals
- 前端 Vue3 + Vite + Element Plus + TS，访问 http://localhost:5173。
- 后端 FastAPI + SQLAlchemy + SQLite + Alembic，服务 http://localhost:8000，CORS 已配置。
- JWT 鉴权，管理员/普通用户角色权限隔离。
- 三大模块业务规则完整且可区分错误提示。
- 全交互元素带 `data-testid`，接口统一返回格式，提供测试专用日志接口。
- seed.py 种子脚本预置丰富测试场景，一键启动，PyCharm 直接打开运行。

## Non-Goals
- 不实现支付、物流、评价、推荐、消息通知等额外模块。
- 不实现注册功能（仅预置账号登录）。
- 不接入第三方外部服务。
- 不做生产级部署与高并发优化。

## Background & Context
- 参考历史经验：全栈购物网站需保证前端 baseURL/代理与后端端口一一对应，避免"登录失败"假象；API 函数与页面事件函数命名需用 `xxxApi` / `handleXxx` 区分避免重复声明；登录失败需单点定位（不可达/鉴权/密码/数据）。
- 被测系统定位为测试开发实训，**可测试性是一等公民**：UI 定位、接口契约、错误码、业务日志、种子场景均需为自动化断言服务。

## Functional Requirements

### 身份认证
- **FR-AUTH-1**: 管理员 admin/admin123、普通用户 user1/user123 可登录，返回 JWT Token。
- **FR-AUTH-2**: 前端根据 token 与角色渲染不同菜单/路由；普通用户不能访问管理员页面，管理员可访问全部。
- **FR-AUTH-3**: 未登录访问受保护页面重定向到登录页；token 失效后端返回 401。
- **FR-AUTH-4**: 登录接口失败时返回清晰中文 message（用户不存在 / 密码错误）。
- **FR-AUTH-5**: 支持用户自助注册，新用户固定为普通用户角色，注册成功直接返回 token 自动登录；用户名重复、密码长度不足、两次密码不一致分别返回独立中文提示。

### 页面导航
- **FR-NAV-1**: 登录后提供多标签页（Tab）导航：访问页面自动生成标签，点击标签切换页面，支持关闭标签（关闭当前标签自动跳到相邻标签），标签在刷新后保留，退出登录时清空。

### 商品管理模块（管理员）
- **FR-GOODS-1**: 管理员对商品增删改查，字段：商品编号、商品名称、商品分类、图片地址、单价、库存数量、商品描述、上下架状态。
- **FR-GOODS-2**: 列表支持商品名称、分类模糊查询，分页展示。
- **FR-GOODS-3**: 库存不能为负数（前端校验 + 后端校验），单价不能为负。
- **FR-GOODS-4**: 支持商品上下架；下架商品普通用户不能加入购物车。
- **FR-GOODS-5**: 删除商品校验：已被购物车或订单引用的商品禁止删除，返回明确中文提示。

### 购物车模块（登录普通用户）
- **FR-CART-1**: 登录用户可将**已上架**商品加入购物车；同一商品可修改购买数量。
- **FR-CART-2**: 加入/修改数量不能大于商品实际库存，不能小于 1；下架商品不允许新增至购物车。
- **FR-CART-3**: 购物车支持单条删除、批量删除。
- **FR-CART-4**: 支持勾选购物车商品，选中商品生成订单。
- **FR-CART-5**: 购物车列表分页展示。

### 订单管理模块（管理员 + 普通用户）
- **FR-ORDER-1**: 用户从购物车勾选商品生成订单，自动计算总金额；状态：待付款、已付款、已取消、已完成。
- **FR-ORDER-2**: 生成订单瞬间再次校验库存，库存不足无法创建订单；下单后锁定库存（扣减）。
- **FR-ORDER-3**: 取消订单归还库存（仅待付款可取消）。
- **FR-ORDER-4**: 普通用户：查看自己全部订单、取消待付款订单、查看订单详情。
- **FR-ORDER-5**: 管理员：查看全部用户订单、分页多条件筛选（订单号、状态、用户）、标记订单为已完成。

### 测试友好性
- **FR-TEST-UI**: 全部交互元素（输入框、按钮、下拉框、表格行、弹窗确认按钮）带 `data-testid`；表单校验提示、业务报错弹窗、成功提示带独立 `data-testid`。
- **FR-TEST-API**: RESTful 接口，统一返回 `{"code":200,"message":"success","data":{}}`；业务异常返回对应业务错误 code 与清晰中文 message，禁止笼统"操作失败"。
- **FR-TEST-SWAGGER**: 自动生成 Swagger OpenAPI 文档，记录正常/异常返回示例，访问 /docs。
- **FR-TEST-LOG**: 提供测试专用接口 `/api/test/get-operation-logs` 返回业务操作日志。
- **FR-TEST-SEED**: seed.py 预置：admin/admin123、user1/user123；多条上架/下架商品、部分购物车数据、多种状态订单；含库存充足与库存告急商品。
- **FR-TEST-ARCH**: 数据表设置外键/非空/字段约束；业务层拆分 Service/DAO 层，方便单元测试。

## Non-Functional Requirements
- **NFR-1**: 前端访问 http://localhost:5173，后端 http://localhost:8000，CORS 跨域配置正确。
- **NFR-2**: PyCharm 可直接打开 backend 文件夹识别 Python 环境并运行；提供一键启动脚本。
- **NFR-3**: SQLite 免安装，Alembic 管理迁移；数据库文件位于 backend 内。
- **NFR-4**: 业务错误提示独立可区分，便于等价类/边界值测试断言。
- **NFR-5**: 项目根目录 README.md 写明环境依赖、DB 初始化、seed 执行、前后端启动步骤、PyCharm 打开 backend 方法。
- **NFR-6**: 后端 requirements.txt、前端 package.json 完整。

## Constraints
- **Technical**: 前端 Vue3 + Vite + Element Plus + Composition API + TypeScript；后端 Python 3.10+ FastAPI；SQLite + SQLAlchemy + Alembic；JWT；同根目录 frontend/ 与 backend/。
- **Business**: 仅实现 3 个模块，不额外扩展；角色权限严格隔离。
- **Dependencies**: Node.js（前端构建）、Python 3.10+、pip。

## Assumptions
- 运行环境为 Windows，Node 与 Python 已安装或用户可按 README 安装。
- 浏览器为现代 Chromium 内核。
- 前端 dev server 代理 /api 到后端 8000，或前端 axios baseURL 直连 8000（两者择一并在 README 说明，推荐代理）。

## Acceptance Criteria

### AC-1: 前端可构建运行并访问
- **Type**: `rule`
- **Given**: 已按 README 安装前端依赖
- **When**: 执行前端启动命令
- **Then**: 浏览器访问 http://localhost:5173 可打开登录页，无编译报错
- **Pass Condition**: 页面正常渲染，控制台无阻断性错误
- **Evidence**: 浏览器访问截图 / 启动日志

### AC-2: 后端可启动并提供 Swagger
- **Type**: `rule`
- **Given**: 已安装后端依赖并初始化数据库
- **When**: 启动后端服务
- **Then**: http://localhost:8000/docs 可访问 Swagger 文档
- **Pass Condition**: Swagger 页面列出全部接口，含正常/异常示例
- **Evidence**: /docs 访问结果

### AC-3: 登录与角色鉴权
- **Type**: `rule`
- **Given**: admin/user1 种子账号存在
- **When**: 分别用 admin、user1 登录，并用错误密码登录
- **Then**: 正确账号返回 token；错误密码返回清晰中文提示；普通用户访问管理员接口被拒绝
- **Pass Condition**: 登录成功 200；错误密码返回业务 code+中文 message；越权访问 403
- **Evidence**: 接口调用返回体

### AC-4: 商品管理 CRUD 与校验
- **Type**: `rule`
- **Given**: 管理员已登录
- **When**: 执行商品增删改查、名称/分类模糊查询、分页、设置负库存、删除被引用商品
- **Then**: CRUD 正常；负库存被拦截并提示；被引用商品删除被拒绝并提示；模糊查询与分页正确
- **Pass Condition**: 各操作返回符合预期 code/message
- **Evidence**: 接口/UI 操作结果

### AC-5: 商品上下架与购物车约束
- **Type**: `rule`
- **Given**: 存在上架与下架商品
- **When**: 普通用户尝试将下架商品加入购物车、数量超过库存、数量小于 1
- **Then**: 下架商品禁止加入；超库存/小于 1 被拦截并返回独立可区分提示
- **Pass Condition**: 三种场景均返回不同且清晰的中文 message
- **Evidence**: 接口返回体对比

### AC-6: 购物车操作
- **Type**: `rule`
- **Given**: 普通用户购物车有商品
- **When**: 修改数量、单条删除、批量删除、勾选生成订单、分页
- **Then**: 操作均成功；生成订单跳转订单并扣减库存
- **Pass Condition**: 列表刷新正确，订单生成成功
- **Evidence**: UI 操作与接口结果

### AC-7: 订单生成库存校验与锁定
- **Type**: `rule`
- **Given**: 某商品库存告急（如库存 1），购物车勾选数量 2
- **When**: 生成订单
- **Then**: 库存不足无法创建订单，返回提示；库存充足时下单成功并扣减库存
- **Pass Condition**: 不足时订单未生成且 message 明确；充足时库存正确扣减
- **Evidence**: 下单前后库存对比 + 接口返回

### AC-8: 订单取消归还库存
- **Type**: `rule`
- **Given**: 存在待付款订单
- **When**: 取消该订单
- **Then**: 订单状态变为已取消，对应商品库存归还
- **Pass Condition**: 状态变更 + 库存数值恢复
- **Evidence**: 取消前后库存与状态对比

### AC-9: 管理员订单筛选与标记完成
- **Type**: `rule`
- **Given**: 管理员登录
- **When**: 多条件筛选订单、标记某订单为已完成
- **Then**: 筛选结果正确；订单状态变为已完成
- **Pass Condition**: 筛选匹配；状态更新成功
- **Evidence**: 接口/UI 结果

### AC-10: UI 自动化可定位性
- **Type**: `rule`
- **Given**: 系统已运行
- **When**: 检查主要交互元素（输入框、按钮、表格行、弹窗、提示消息）
- **Then**: 均带 `data-testid` 属性，命名清晰可断言
- **Pass Condition**: 抽样元素均存在 data-testid，错误/成功提示有独立 testid
- **Evidence**: 前端源码审查 + 浏览器 DOM 检查

### AC-11: 接口统一返回格式与错误码
- **Type**: `rule`
- **Given**: 任意接口调用
- **When**: 正常与异常场景
- **Then**: 返回体均为 `{"code","message","data"}`，异常 message 为清晰中文且非笼统"操作失败"
- **Pass Condition**: 抽样 5+ 异常场景 message 各不相同且具体
- **Evidence**: 接口返回体

### AC-12: 测试专用日志接口
- **Type**: `rule`
- **Given**: 执行业务操作后
- **When**: 调用 /api/test/get-operation-logs
- **Then**: 返回包含该次操作的业务日志（操作人、动作、对象、时间）
- **Pass Condition**: 日志条目存在且字段完整
- **Evidence**: 接口返回体

### AC-13: 种子数据丰富度
- **Type**: `rule`
- **Given**: 运行 seed.py 后
- **When**: 查询数据库
- **Then**: 存在 admin/user1 账号；多条上架+下架商品；购物车数据；待付款/已付款/已取消/已完成订单；含库存充足与告急商品
- **Pass Condition**: 各类数据均存在
- **Evidence**: 数据库查询 / 接口列表

### AC-14: 一键启动与 PyCharm 可运行
- **Type**: `rule`
- **Given**: 项目已生成
- **When**: 按 README 一键启动 / 用 PyCharm 打开 backend 运行 main
- **Then**: 前后端均启动成功，服务可访问
- **Pass Condition**: 启动脚本存在且可执行；PyCharm 识别环境无报错
- **Evidence**: 启动日志

### AC-15: 项目结构与文档完整
- **Type**: `rubric`
- **Dimension**: 项目结构清晰度、README 完整性、前后端分离规范
- **Scale**: 1-5
- **Anchors**: 1 = 结构混乱缺文档; 3 = 基本可用但步骤不全; 5 = 结构清晰，README 覆盖依赖/初始化/seed/启动/PyCharm 全部步骤
- **Pass Threshold**: >= 4
- **Evidence**: 目录树审查 + README 内容审查

### AC-16: 业务层可测试性架构
- **Type**: `rubric`
- **Dimension**: Service/DAO 分层清晰度、数据库约束完整性、单元测试可调用性
- **Scale**: 1-5
- **Anchors**: 1 = 逻辑全堆路由层无分层; 3 = 有分层但耦合; 5 = Service/DAO 清晰分离，表有外键非空约束，可直接 import 调用单测
- **Pass Threshold**: >= 4
- **Evidence**: 后端源码审查

### AC-17: 用户注册
- **Type**: `rule`
- **Given**: 注册页可访问
- **When**: 提交合法新账号 / 已存在用户名 / 密码过短 / 两次密码不一致
- **Then**: 合法注册成功并返回 token（role=user）；三种非法情况返回不同中文提示（4004 已被注册 / 密码长度不能少于 6 位 / 两次输入的密码不一致）
- **Pass Condition**: 四种场景 code 与 message 均符合预期，新账号可立即登录
- **Evidence**: 接口返回体 + 页面提示

### AC-18: 多标签页导航
- **Type**: `rule`
- **Given**: 已登录并访问多个菜单页面
- **When**: 打开 商品管理 → 全部订单，点击标签、关闭标签
- **Then**: 标签栏出现对应标签；点击可切换页面；关闭后标签移除，关闭当前标签自动跳转相邻标签
- **Pass Condition**: 标签数量、切换与关闭行为符合预期，刷新后保留
- **Evidence**: 浏览器操作结果

## Open Questions
- [x] 前端与后端通信方式：采用 Vite dev proxy 代理 /api -> http://localhost:8000，同时 axios baseURL 留空走相对路径，保证浏览器同源无跨域问题；生产/直连场景 README 说明。（已决定）
- [x] 错误 code 规范：HTTP 200 + 业务 code（200 成功，4xx 业务错误，如 4001 商品不存在等），与 HTTP 状态码配合。（已决定）
