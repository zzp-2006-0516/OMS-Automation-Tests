# 商品订单管理系统 - Implementation Plan

## 总体项目结构（目标）
```
自动化测试/
├── README.md
├── start.bat
├── frontend/   # Vue3 + Vite + Element Plus + TS
└── backend/    # FastAPI + SQLAlchemy + SQLite + Alembic
```

---

## Task 1: 项目根目录骨架与配置文件
- **Status**: `completed`
- **Priority**: high
- **Depends On**: None
- **Completion Evidence**: 根目录已生成 README.md、start.bat、frontend/、backend/；backend 含 requirements.txt 与 main.py 入口；frontend 含 package.json、vite.config.ts（代理 /api→8000，端口 5173）、tsconfig.json、index.html。PyCharm 可直接打开 backend 识别为 Python 项目。

## Task 2: 后端数据模型与数据库基础层
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 1
- **Completion Evidence**: 定义 6 张表模型（users/goods/cart_items/orders/order_items/operation_logs），含外键、非空、CheckConstraint（stock>=0、price>=0、quantity>=1）、唯一约束。`python -c "Base.metadata.create_all"` 验证生成全部 6 张表。

## Task 3: 后端核心基础设施
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 2
- **Completion Evidence**: response.py 统一 `{code,message,data}`；exceptions.py 定义 BizException + 业务错误码常量 + 全局异常/校验异常/未处理异常处理器；config.py、security.py(JWT+bcrypt)、deps.py(get_db/get_current_user/require_admin/require_user)、log_util.py 完成；main.py 聚合路由 + CORS(允许 5173)。启动后 / 与 /docs 均 200。

## Task 4: 后端认证模块
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 3
- **Completion Evidence**: 冒烟测试验证：admin 正确登录返回 token+role；错误密码返回 4002「密码错误，请重新输入」；不存在用户返回 4001「用户不存在」；/api/auth/me 带 token 返回当前用户，无 token 401。

## Task 5: 后端商品管理模块
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 4
- **Completion Evidence**: 冒烟测试验证：分页模糊查询正确（admin 看到 10 条含下架）；负库存新增返回 4103「商品库存不能为负数」；删除被购物车引用商品返回 4105「该商品已被购物车引用，禁止删除」；user1 列表仅见上架。上下架切换正常。各操作写操作日志。

## Task 6: 后端购物车模块
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 5
- **Completion Evidence**: 冒烟测试验证：下架商品(id=4)加购返回 4202；无线鼠标(stock=1)加 2 返回 4203；数量 0 返回 4204；三者 message 独立可区分。正常加购成功；列表分页、改数量、勾选接口均可用。

## Task 7: 后端订单模块
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 6
- **Completion Evidence**: 冒烟测试验证：勾选购物车商品生成订单成功并扣减库存（机械键盘 49→46）；取消订单归还库存（46→49）；重复取消已取消订单返回 4304「仅待付款订单可以取消」。管理员全部订单筛选正常，标记已付款订单为已完成成功（status=completed）。普通用户仅见自己订单。

## Task 8: 后端测试专用接口与操作日志
- **Status**: `completed`
- **Priority**: medium
- **Depends On**: Task 7
- **Completion Evidence**: GET /api/test/get-operation-logs 返回 200，含 total>=1，日志条目含 username/action/target/created_at；执行操作后可查到对应 action（如 create_order）。无需鉴权。

## Task 9: Alembic 迁移与 seed.py 种子数据
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 2, 5~7
- **Completion Evidence**: alembic 配置完成，`alembic revision --autogenerate -m init` 生成迁移文件 versions/3f64cd2647a9_init.py，`alembic upgrade head` 建表成功。seed.py 运行无报错，写入 admin/user1/user2、10 条商品（含上架/下架/缺货/库存告急）、购物车数据、4 种状态订单。oms.db 已含种子数据可直接运行。

## Task 10: 前端基础设施
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 1
- **Completion Evidence**: main.ts（Element Plus+Pinia+Router）、request.ts（baseURL 空走代理、token 拦截、统一解包、401 跳登录）、store/user.ts（持久化）、router（角色守卫）、Layout.vue（按角色菜单）、Login.vue（账号/密码/登录按钮/错误提示均带 data-testid）完成。`npm run build` 类型检查通过。

## Task 11: 前端商品管理页面（管理员）
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 10, 5
- **Completion Evidence**: GoodsManage.vue 含查询（名称/分类）、分页、新增/编辑弹窗（库存/单价非负校验）、删除确认、上下架切换；关键元素均带 data-testid。浏览器验证 admin 登录后表格渲染 10 行，搜索框与新增按钮 data-testid 存在。

## Task 12: 前端购物车页面（普通用户）
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 10, 6
- **Completion Evidence**: Cart.vue 含勾选、数量步进器（受库存上限约束）、单删/批删、生成订单、选中合计、分页；元素带 data-testid。浏览器验证 /cart 页面正常渲染无错误。

## Task 13: 前端订单页面
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 10, 7
- **Completion Evidence**: MyOrders.vue（状态筛选、详情、付款、取消待付款）与 admin/AllOrders.vue（订单号/用户/状态筛选、标记完成、详情）完成，状态中文映射，元素带 data-testid。浏览器验证 /my-orders 渲染 4 条不同状态订单，/admin/orders 可用。

## Task 14: 前端商品列表/加入购物车入口
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 11, 12
- **Completion Evidence**: GoodsList.vue 卡片式展示上架商品，含搜索、数量输入、加入购物车（下架/缺货按钮禁用 + 后端双重拦截），带 data-testid。浏览器验证 user1 登录后 /goods 展示商品卡片与加购按钮。

## Task 15: 联调验证、README 完善与一键启动
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 1~14
- **Completion Evidence**:
  - 后端启动 200、/docs 200、/api/test 200；前端 dev 5173 200；Vite 代理 /api/auth/login 经 5173 成功返回 token。
  - `npm run build`（vue-tsc --noEmit + vite build）成功无类型错误。
  - 浏览器端到端验证：登录页元素齐全；admin→商品管理（表格+data-testid 确认）；user1→商品列表/购物车/我的订单均渲染；全程控制台无 error/warning。
  - README.md 完整覆盖环境依赖、DB 初始化、seed、前后端启动、PyCharm 打开 backend 方法、默认账号、接口文档、测试接口、错误码、data-testid 说明。
  - start.bat 一键启动脚本就绪；oms.db 已含种子数据，开箱即用。

## Task 16: 用户注册（增量需求）
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 4
- **Description**: 后端新增 POST /api/auth/register（默认 user 角色，注册成功返回 token）；前端新增 /register 注册页并在登录页提供入口。
- **Acceptance Criteria Addressed**: AC-17, FR-AUTH-5
- **Completion Evidence**:
  - 接口实测 7 项全通过：正常注册 200（role=user）；重复用户名 4004「用户名【testuser】已被注册，请更换」；密码过短「密码长度不能少于 6 位」；两次不一致「两次输入的密码不一致」；用户名过短「用户名长度需为 3-20 个字符」；新用户可登录；register 动作写入操作日志。
  - 前端 `npm run build` 通过；浏览器验证登录页「立即注册」跳转注册页，用户名/密码/确认密码/注册按钮/返回登录均存在且可用。
  - 注册页 data-testid：register-username-input / register-password-input / register-confirm-input / register-submit-btn / register-error-msg / register-goto-login-btn / login-goto-register-btn。

## Task 17: 多标签页（Tab）导航（增量需求）
- **Status**: `completed`
- **Priority**: high
- **Depends On**: Task 10
- **Description**: 新增 tabs Pinia store（localStorage 持久化），Layout 顶部渲染标签栏，支持自动添加、点击切换、关闭跳转相邻标签，登录/退出时清空。
- **Acceptance Criteria Addressed**: AC-18, FR-NAV-1
- **Completion Evidence**:
  - 浏览器验证：admin 登录后依次打开 商品管理、全部订单，标签栏显示两个标签；点击「商品管理」标签切回对应页面；点击标签关闭图标后仅剩一个标签；控制台无 error/warning。
  - 前端 `npm run build` 类型检查通过；标签 data-testid：tabs-bar / nav-tab-{key} / nav-tab-close-{key}。
