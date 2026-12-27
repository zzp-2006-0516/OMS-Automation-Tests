# 商品订单管理系统（自动化测试被测系统）

一套前后端分离的 Web 项目，作为《软件工程综合实训I（测试开发方向）》自动化测试的**被测系统（SUT）**。
覆盖 **商品管理、购物车、订单管理** 三大核心模块，具备良好的可测试性：UI 元素全部带 `data-testid`、接口统一返回格式、业务错误提示独立可区分、提供测试专用操作日志接口、种子数据预置丰富测试场景。

---

## 一、技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + Vite + Element Plus + Composition API + TypeScript + Pinia + Vue Router |
| 后端 | Python 3.10+ / FastAPI + Uvicorn |
| 数据库 | SQLite（免安装）+ SQLAlchemy ORM + Alembic 迁移 |
| 认证 | JWT Token，区分【管理员 / 普通用户】两种角色，权限隔离 |
| 跨域 | 前端 Vite 代理 `/api` → 后端 `http://localhost:8000`，浏览器同源无跨域 |

---

## 二、目录结构

```
自动化测试/
├── README.md                  # 本文档
├── start.bat                  # Windows 一键启动脚本（安装依赖→建表→种子→启动前后端）
├── backend/                   # 后端 Python 项目（PyCharm 直接打开此文件夹）
│   ├── main.py                # 后端启动入口（PyCharm 右键运行即可）
│   ├── requirements.txt       # 后端依赖
│   ├── init_db.py             # 建表脚本（幂等）
│   ├── seed.py                # 种子数据初始化脚本
│   ├── alembic.ini            # Alembic 配置
│   ├── alembic/               # 数据库迁移
│   ├── oms.db                 # SQLite 数据库文件（已含种子数据，可直接运行）
│   └── app/
│       ├── main.py            # FastAPI 应用入口（路由聚合 / CORS / 异常处理）
│       ├── core/              # config、security(JWT)、deps(依赖注入)、constants
│       ├── db/                # base(DeclarativeBase)、session(引擎与会话)
│       ├── models/            # ORM 模型（User/Goods/CartItem/Order/OrderItem/OperationLog）
│       ├── schemas/           # Pydantic 请求/响应模型
│       ├── dao/               # 数据访问层（DAO）
│       ├── services/          # 业务逻辑层（Service）
│       ├── api/               # 路由层（auth/goods/cart/order/test）
│       └── utils/             # 统一响应、业务异常、操作日志工具
│   ├── tests/                 # 单元 + 接口自动化测试（pytest）
│   │   ├── conftest.py        # 测试库隔离、种子数据、TestClient fixtures
│   │   ├── test_unit_services.py  # 单元测试（Service/DAO）
│   │   └── test_api.py        # 接口测试（HTTP 全链路）
│   ├── tests_ui/              # UI 自动化测试（Playwright）
│   │   ├── conftest.py        # 自动拉起前后端服务、浏览器上下文
│   │   └── test_ui_flows.py   # 端到端业务流程
│   ├── pytest.ini             # pytest 配置
│   ├── requirements-test.txt  # 测试依赖
│   └── run_tests.bat          # 一键测试入口
└── frontend/                  # 前端 Vue3 项目
    ├── package.json
    ├── vite.config.ts         # 含 /api 代理到 8000
    ├── tsconfig.json
    ├── index.html
    └── src/
        ├── main.ts / App.vue
        ├── api/               # axios 封装与接口
        ├── router/            # 路由与守卫（含 /register）
        ├── store/             # Pinia 用户状态 + 标签页状态(tabs.ts)
        ├── layout/            # 布局（菜单按角色显示 + 多标签页导航）
        ├── views/             # 页面（Login/Register/GoodsList/Cart/MyOrders/admin/*）
        ├── types/             # 全局 TS 类型
        └── utils/             # 状态中文映射常量
```

---

## 三、环境要求

- **Python** ≥ 3.10（已验证 3.10.7）
- **Node.js** ≥ 18（推荐 20+；Vite 6 要求 Node 18+）
- 包管理：pip、npm
- 浏览器：现代 Chromium 内核

> 确保 `python`、`node`、`npm` 已加入系统 PATH。

---

## 四、快速开始（一键启动）

Windows 下**双击**根目录的 `start.bat`，脚本会自动完成：

1. 安装后端 `requirements.txt` 依赖
2. 建表 + 执行种子数据
3. 启动后端 `http://localhost:8000`
4. 检查并安装前端依赖、启动前端 `http://localhost:5173`

启动完成后访问：

- 前端页面：<http://localhost:5173>
- 后端接口文档（Swagger）：<http://localhost:8000/docs>
- 测试专用日志接口：<http://localhost:8000/api/test/get-operation-logs>

---

## 五、分步手动启动

### 5.1 启动后端

```bash
cd backend
pip install -r requirements.txt
python init_db.py      # 建表（幂等，可重复执行）
python seed.py         # 写入种子数据（会先清空旧数据）
python main.py         # 启动服务：http://localhost:8000
```

启动后访问 <http://localhost:8000/docs> 查看 Swagger 接口文档。

> **使用 Alembic 迁移建表（可选）**：
> ```bash
> cd backend
> alembic upgrade head     # 应用迁移建表
> python seed.py           # 再写入种子数据
> ```

### 5.2 启动前端

```bash
cd frontend
npm install
npm run dev          # 启动开发服务器：http://localhost:5173
```

前端通过 Vite 代理把 `/api` 请求转发到后端 `http://localhost:8000`，浏览器侧无跨域问题。

### 5.3 前端生产构建

```bash
cd frontend
npm run build        # 类型检查 + 打包，产物在 dist/
```

### 5.4 在另一台电脑上访问系统（局域网）

`localhost` 只能本机访问。若要在同一局域网的另一台电脑（同学/老师的电脑）上打开系统：

1. 两台电脑连**同一个路由器 / WiFi**；
2. 在本机双击 **`在另一台电脑访问系统.bat`**，它会自动检测本机局域网 IP、确保前后端已启动，并显示访问地址；
3. 在另一台电脑浏览器输入显示的地址，例如：

```
系统主页：http://10.32.121.252:5173
后端文档：http://10.32.121.252:8000/docs
```

> 说明：前端已配置 `host: '0.0.0.0'`，API 通过 Vite 同源代理转发到后端，因此**只需访问 5173 前端地址**即可正常使用全部功能，无需改代码。若打不开，请检查本机 Windows 防火墙是否放行 5173 / 8000 端口，且本机不要关机/休眠。IP 可能随网络变化，每次以脚本自动检测的地址为准。

### 5.5 发布到公网（异地电脑访问）

若另一台电脑不在同一局域网，使用 `publish_oms/` 发布目录（前后端合并为单端口服务）：

- `server.py`：单进程同时托管前端构建产物与 FastAPI 后端，监听 `PORT`、绑定 `0.0.0.0`，含 Vue history 模式的 SPA fallback。
- `static/`：前端 `npm run build` 产物；`app/`：后端代码副本；`oms.db`：含种子数据的 SQLite 库。
- 线上链接：https://oms-order-system-96359.app.workbuddy.host/?sharecode=MAEZ3IJ6OF

> 发布环境适配要点（本地开发不受影响）：
> 1. 网关会**覆盖** `Authorization` 头为站点会话令牌，故前端额外用自定义头 `X-OMS-Token` 传业务 JWT，`publish_oms/app/core/deps.py` 优先读取该头。
> 2. 沙箱中 `python-jose` 解码不稳定，发布副本改用标准库实现 HS256（格式与原来完全兼容），并在 `server.py` 启动时注入各调用点。
> 3. Windows 下 `.js` 的 MIME 可能被识别为 `text/plain`，`server.py` 强制注册 `application/javascript`。
> 4. 后端原有的 `/` 健康检查会抢占前端首页，发布版移除该路由并改为返回 `index.html`。
>
> 更新线上内容：修改后重新构建前端 → 同步 `static/` → 重新发布该目录。

### 5.6 测试报告网页发布到公网

测试看板同样已发布为在线网页，与被测系统配套使用：

- 在线看板：https://auto-test-dashboard-94353.app.workbuddy.host/?sharecode=3US3II2SN6
- 生成脚本：`selenium_tests/build_web_site.py`，产物目录 `selenium_tests/web_site/`（`index.html` 内嵌 24 条用例数据 + 中文 Allure 报告 + 访问统计）。
- 点击任一模块按钮会**打开被测系统对应界面**并筛选该模块用例；「被测系统在线入口」提供系统首页与 6 个模块界面链接；红色「启动本地自动化测试」按钮打开本地看板 `http://127.0.0.1:8900/`。
- 链接统一用 JS `openUrl()` 打开：在预览面板 iframe 内直接跳转（避免 `target="_blank"` 被拦截），独立浏览器则开新标签。
- 在线版为展示用途，无法真正启动本机浏览器执行测试；需要真实自动化测试请双击 `selenium_tests/启动看板服务.bat`，再访问 `http://127.0.0.1:8900/` 点击模块按钮。
- 更新线上内容：测试后在 `selenium_tests/` 执行 `python build_web_site.py`，再重新发布 `web_site/` 目录即可。

> 常见问题：点本地看板按钮后 1~2 秒就结束、退出码 1，说明当前 Python 缺少测试依赖（pytest / selenium / allure-pytest）。在 `selenium_tests/` 执行 `python -m pip install -i https://pypi.org/simple -r requirements.txt`，然后重启 `启动看板服务.bat`。服务已内置依赖自检，缺包时会在日志区直接给出原因和修复命令。
>
> 注意：两个链接中的 `sharecode` 都是访问凭证，分享时请发送**完整链接**；只发域名会提示"链接不完整"。

---

## 六、用 PyCharm 打开后端项目

1. 打开 PyCharm → `File` → `Open` → 选择 **`backend` 文件夹**（不要选外层根目录，以便 PyCharm 直接识别 Python 环境）。
2. 配置解释器：`File` → `Settings` → `Project: backend` → `Python Interpreter` → 选择 Python 3.10+（建议新建 Virtualenv 或使用系统解释器）。
3. 安装依赖：在 PyCharm 底部 Terminal 执行 `pip install -r requirements.txt`。
4. 初始化数据：右键 `init_db.py` → `Run`；再右键 `seed.py` → `Run`。
5. 启动服务：右键 `main.py` → `Run 'main'`，控制台显示 `Uvicorn running on http://0.0.0.0:8000` 即成功。

> 单元测试友好：业务逻辑位于 `app/services/` 与 `app/dao/`，可直接 `from app.services import goods_service` 导入调用，传入 `SessionLocal()` 会话即可进行单元测试，无需启动 HTTP 服务。

---

## 七、默认账号

| 角色 | 用户名 | 密码 |
|---|---|---|
| 管理员 | `admin` | `admin123` |
| 普通用户 | `user1` | `user123` |
| 普通用户 | `user2` | `user123` |

> 也可在登录页点击「注册新账号」自行注册（注册用户固定为**普通用户**角色，注册成功后**自动登录**，并自动记住用户名供下次登录填充）。
> 注册校验（均返回独立中文提示）：用户名 3-20 位且仅含字母/数字/下划线（自动去除首尾空格）、密码 6-32 位、两次密码一致、用户名不可重复。注册页提供实时密码强度提示（弱/中/强）。

---

## 八、自动化测试友好设计

### 8.1 UI 层 `data-testid`

全部交互元素（输入框、按钮、下拉框、表格行、弹窗、提示消息）均添加 `data-testid`，命名清晰稳定。示例：

| 元素 | data-testid |
|---|---|
| 登录用户名输入框 | `username-input` |
| 登录按钮 | `login-submit-btn` |
| 登录错误提示 | `login-error-msg` |
| 记住用户名复选框 | `login-remember-checkbox` |
| 登录页「注册新账号」入口 | `login-goto-register-btn` |
| 注册用户名/密码/确认密码输入框 | `register-username-input` / `register-password-input` / `register-confirm-input` |
| 注册密码强度提示 | `register-strength` |
| 注册提交按钮 | `register-submit-btn` |
| 注册错误提示 | `register-error-msg` |
| 注册页顶部返回登录 | `register-back-btn` |
| 注册页返回登录 | `register-goto-login-btn` |
| 多标签页容器 | `tabs-bar` |
| 单个标签 | `nav-tab-{key}`（如 `nav-tab-admin-goods`） |
| 标签关闭图标 | `nav-tab-close-{key}` |
| 商品名称搜索框 | `goods-name-search-input` |
| 新增商品按钮 | `goods-add-btn` |
| 提交商品按钮 | `goods-dialog-submit-btn` |
| 商品删除按钮（行内） | `goods-delete-btn-{id}` |
| 加入购物车按钮（卡片） | `goods-list-add-btn-{id}` |
| 生成订单按钮 | `cart-submit-order-btn` |
| 取消订单按钮 | `my-order-cancel-btn-{id}` |
| 标记完成按钮 | `all-order-complete-btn-{id}` |

### 8.2 接口统一返回格式

所有接口返回：

```json
{ "code": 200, "message": "success", "data": {} }
```

- `code = 200` 表示成功；业务异常返回对应业务 code（见下表），`message` 为清晰中文提示，**禁止笼统“操作失败”**。
- 分页接口 `data` 为 `{ "list": [], "total": 0, "page": 1, "page_size": 10 }`。

主要业务错误码：

| code | 含义 | 典型 message |
|---|---|---|
| 4001 | 用户不存在 | 用户不存在 |
| 4002 | 密码错误 | 密码错误，请重新输入 |
| 4004 | 用户名已被注册 | 用户名【xxx】已被注册，请更换 |
| 4101 | 商品不存在 | 商品不存在，编号：X |
| 4103 | 库存为负 | 商品库存不能为负数 |
| 4104 | 单价为负 | 商品单价不能为负数 |
| 4105 | 商品被购物车引用 | 该商品已被购物车引用，禁止删除 |
| 4106 | 商品被订单引用 | 该商品已被订单引用，禁止删除 |
| 4202 | 下架商品加购 | 商品已下架，无法加入购物车 |
| 4203 | 超库存 | 购买数量不能超过商品库存（当前库存：X） |
| 4204 | 数量小于 1 | 购买数量不能小于 1 |
| 4303 | 下单库存不足 | 库存不足，无法下单：… |
| 4304 | 订单不可取消 | 仅待付款订单可以取消 |
| 422 | 参数校验失败 | 参数校验失败：…（便于边界值断言） |

### 8.3 Swagger 接口文档

访问 <http://localhost:8000/docs>，自动生成 OpenAPI 文档，含正常/异常返回示例。

### 8.4 测试专用操作日志接口

```
GET /api/test/get-operation-logs?action=&username=&page=1&page_size=20
```

返回业务操作日志（操作人、动作、对象、详情、时间），**无需鉴权**，便于自动化脚本校验后端行为。例如执行“新增商品”后调用此接口，可断言存在 `action=create_goods` 的日志条目。

---

## 九、种子数据预置场景

`seed.py` 会清空旧数据并写入：

- **账号**：admin / user1 / user2
- **商品 10 条**：覆盖
  - 上架商品（库存充足：机械键盘 50、内存条 100 等）
  - 下架商品（笔记本电脑、高清摄像头，用于“下架禁止加购”测试）
  - 缺货商品（USB 集线器 stock=0）
  - 库存告急商品（无线鼠标 stock=1，用于边界值测试）
- **购物车**：user1 预置 3 条（含已勾选/未勾选）
- **订单 4 种状态**：待付款 / 已付款 / 已完成 / 已取消，含订单明细；库存与订单状态保持一致（已扣减 / 已归还）

可随时重新运行 `python seed.py` 重置为初始测试场景。

---

## 十、核心业务规则

1. **商品管理（管理员）**：增删改查；名称/分类模糊查询 + 分页；库存、单价不能为负；支持上下架；已被购物车或订单引用的商品禁止删除（独立提示）。
2. **购物车（登录用户）**：仅上架商品可加入；数量须满足 `1 ≤ 数量 ≤ 库存`；下架商品、超库存、数量<1 均返回独立可区分提示；支持单条/批量删除、勾选、分页。
3. **订单（管理员 + 普通用户）**：
   - 从购物车勾选生成订单，**生成瞬间再次校验库存**，不足则拒绝并提示；下单成功扣减（锁定）库存并清空对应购物车项。
   - 取消订单仅待付款可操作，取消后**归还库存**。
   - 普通用户：查看自己的订单、取消待付款订单、查看详情。
   - 管理员：查看全部订单、多条件（订单号/状态/用户）筛选分页、将已付款订单标记为已完成。
4. **权限隔离**：管理员接口普通用户访问返回 403；前端路由按角色控制菜单与访问。

---

## 十一、常见问题

- **提示「用户不存在 / 密码错误」**：确认使用下方账号，且**后端已启动**（`http://localhost:8000/docs` 能打开）。用户名会自动忽略首尾空格，密码不会，请确认密码无多余空格、未开启大写锁定。
  | 角色 | 账号 | 密码 |
  |---|---|---|
  | 管理员 | `admin` | `admin123` |
  | 普通用户 | `user1` | `user123` |
- **提示「网络错误」/「后端服务异常或未启动」/ 登录页出现黄色「未检测到后端服务」横幅**：后端未运行或端口不是 8000。先启动 `backend/main.py`（或在 PyCharm 运行 `main.py`），确认 `http://localhost:8000/docs` 可打开，再刷新登录页即可。
- **前端请求失败 / 登录没反应**：确认后端已在 `http://localhost:8000` 启动，且前端通过 `npm run dev`（5173）访问——前端依赖 Vite 代理转发 `/api`。若直接打开 `index.html` 或用其他端口，代理不会生效。
- **端口被占用**：后端 8000 / 前端 5173 被占用时，结束占用进程或修改 `backend/main.py` 端口与 `frontend/vite.config.ts` 的代理目标保持一致。
- **`pip install` 慢**：可加国内镜像，如 `pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple`。
- **数据想重置**：停掉后端，重新执行 `cd backend && python seed.py` 即可恢复初始场景。

---

## 十二、自动化测试套件

项目内置三层自动化测试，测试使用**独立测试库**（`backend/tests/.test_oms.db`），与开发数据 `oms.db` 完全隔离，可放心运行。

| 层级 | 目录 | 覆盖内容 | 是否需启动服务 |
|---|---|---|---|
| 单元测试 | `backend/tests/test_unit_services.py` | Service / DAO 业务规则、校验、库存扣减/归还、订单号唯一性（45 项） | 否 |
| 接口测试 | `backend/tests/test_api.py` | HTTP 全链路：鉴权、越权 403、统一响应、业务错误码、操作日志（51 项） | 否（TestClient 内置） |
| UI 自动化 | `backend/tests_ui/test_ui_flows.py` | 基于 `data-testid` 的端到端流程：登录/注册/商品/购物车/订单/标签页（20+ 项） | 是（脚本自动拉起） |

### 12.1 安装测试依赖

```bash
cd backend
pip install -r requirements-test.txt
```

### 12.2 运行单元 / 接口测试

```bash
cd backend
pytest tests -v                       # 全部单元 + 接口测试
pytest tests/test_unit_services.py -v # 仅单元测试
pytest tests/test_api.py -v           # 仅接口测试
```

### 12.3 运行 UI 自动化测试

首次运行需安装浏览器内核（仅需一次）：

```bash
playwright install chromium
```

然后运行（脚本会自动重置种子数据、拉起前后端服务，结束后自动关闭）：

```bash
cd backend
pytest tests_ui -v
```

若前后端已在运行，测试会直接复用现有服务。设置 `UI_BASE_URL` 环境变量可指向其他地址。

> **使用系统浏览器（可选）**：若 Chromium 下载缓慢，可改用系统已安装的 Edge / Chrome，无需下载：
> ```bash
> set UI_CHANNEL=msedge        & rem Windows（CMD），Chrome 用 chrome
> pytest tests_ui -v
> ```
> 前提是对应浏览器已安装。PowerShell 用 `$env:UI_CHANNEL="msedge"`。

### 12.4 一键运行与报告

Windows 下双击 `backend/run_tests.bat`，按菜单选择运行对应测试。选择 `[4]` 会在 `backend/reports/test-report.html` 生成可视化 HTML 测试报告（自包含，可直接浏览器打开）。

也可命令行直接生成报告：

```bash
cd backend
pytest tests --html=reports/test-report.html --self-contained-html
```

### 12.5 测试设计说明

- **隔离性**：测试通过环境变量在导入应用前切换 `DATABASE_URL` 到独立测试库；每个用例函数级重建表并写入固定种子数据，用例之间互不影响。
- **可断言性**：所有业务写操作（含购物车勾选/取消勾选）均写入操作日志，可通过 `/api/test/get-operation-logs` 校验后端行为。
- **业务码驱动**：每个异常场景返回独立中文 `message` 与业务 `code`，便于精确断言（如 4202 下架、4203 超库存、4304 订单不可取消）。

### 12.6 本次完善的功能修复

在补全测试过程中，审查并修复了两处影响可测试性 / 稳定性的缺陷：

1. **购物车勾选未记录操作日志**：`select_item` 是全系统唯一不写日志的写操作，导致无法断言勾选行为；已补齐 `select_cart_item` / `unselect_cart_item` 日志。
2. **订单号唯一键冲突隐患**：原订单号为「秒级时间戳 + 4 位随机数」，极速连续下单存在碰撞风险；改为「秒+微秒时间戳 + 6 位随机数」并增加数据库唯一性校验重试，彻底消除冲突。对应回归测试：`test_select_item_writes_operation_log`、`test_order_no_is_unique_under_burst`。

---

## 十三、Selenium + PO 分模块可视化测试工程

按课程设计测试要求，另建一套 **Selenium + PO（Page Object）模式** 的 Web 自动化测试工程，位于 `selenium_tests/`。特点：**多模块拆分、每个模块可单独启动、数据驱动、日志配置、Allure 可视化报告**。

### 13.1 工程结构

```
selenium_tests/
├── config/config.py          # 全局配置（地址、浏览器、账号、路径）
├── common/                   # 工具类 & 基类
│   ├── driver.py             # 浏览器驱动工厂（Edge/Chrome）
│   ├── base_page.py          # 页面基类：定位/交互/显式等待/截图/弹窗
│   ├── logger.py             # 日志配置（控制台 + 滚动文件）
│   ├── data_loader.py        # 数据驱动加载器（YAML/JSON/Excel）
│   └── server_manager.py     # 服务自动拉起 / 种子数据重置
├── pages/                    # PO 页面对象（每个页面一个类）
│   ├── login_page.py  register_page.py  goods_list_page.py
│   ├── cart_page.py   my_orders_page.py  admin_pages.py
│   └── base.py               # 布局 Mixin（菜单/标签/退出）
├── data/                     # 数据驱动测试数据集（YAML）
├── testcases/                # 6 个独立测试模块
│   ├── conftest.py           # 服务fixture + 每用例种子重置 + 失败截图
│   ├── test_01_login.py      # [1] 登录
│   ├── test_02_register.py   # [2] 注册
│   ├── test_03_goods_browse.py   # [3] 商品浏览与搜索
│   ├── test_04_cart_order.py     # [4] 购物车与下单
│   ├── test_05_admin_goods.py    # [5] 后台商品管理
│   └── test_06_admin_orders.py   # [6] 后台订单管理
├── reports/                  # Allure 结果 / 报告 / 截图
├── run.py                    # 启动器（单模块 / 多模块 / 全部 / 报告 / 看板服务）
├── report_viewer.py          # 自包含可视化看板生成器（含主动测试按钮）
├── dashboard_server.py       # 看板交互服务：按钮触发测试 + 实时日志 + 结果刷新
├── 启动测试.bat              # Windows 图形菜单启动器
├── 启动看板服务.bat          # 双击打开带主动测试按钮的可视化看板
├── pytest.ini
└── requirements.txt
```

### 13.2 安装依赖（一次性）

```bash
cd selenium_tests
pip install -r requirements.txt
```

Allure CLI 已随工程放在 `tools/`（npm 国内镜像安装），无需额外下载。浏览器使用系统 Edge（Selenium Manager 自动匹配驱动）。

### 13.3 单独启动某个模块（核心）

```bash
cd selenium_tests
python run.py list          # 查看模块列表
python run.py 1             # 只跑模块 1（登录）
python run.py 1 3 5         # 同时跑模块 1、3、5
python run.py all           # 跑全部 6 个模块
```

Windows 用户可直接双击 **`启动测试.bat`**，输入数字菜单选择模块，输入 `A` 跑全部，`R` 生成报告，输入 `V` 打开带按钮的看板。

### 13.3.1 在看板上点击按钮启动测试（主动测试）

```bash
python run.py serve           # 或双击 启动看板服务.bat
```

浏览器自动打开 `http://127.0.0.1:8900/`（也可用 `http://127.0.0.1:8900/dashboard` 打开纯净地址），页面顶部有 9 个模块按钮和「全部模块」按钮：

- 点击任一按钮即启动对应模块的自动化测试，无需输入命令；
- **自动打开可见浏览器**并进入该模块对应界面（登录→`/login`、注册→`/register`、商品→首页、购物车→`/cart`、后台商品→`/admin/goods`、后台订单→`/admin/orders`、入库→`/admin/inbound`、出库→`/admin/outbound`、库存/报表→`/admin/inventory`），测试全过程可在浏览器窗口中直接看到；
- 顶部「演示节奏」下拉框可选 **极速（比原速更快）/ 原速 / 慢速（默认，每步 0.8 秒）/ 更慢（1.6 秒）/ 超慢（2.5 秒）**；原速及慢速由 `UI_STEP_DELAY` 控制每步停顿，极速档由 `UI_TURBO=1` 缩短显式/隐式等待并把脚本内置等待压缩至 50%，兼顾速度与稳定性；
- **「■ 中途停止」按钮**：测试运行中随时点击，服务端用 `taskkill /F /T /PID` 终止 pytest 与浏览器进程树（退出码 -2），并基于已完成部分生成报告；
- **「完成后自动打开详细报告」开关**（默认勾选）：测试结束或中途停止后约 1 秒自动在看板内弹出全屏中文 Allure 详细报告窗口；也可点击蓝色 **ALLURE** 按钮随时打开，报告右上角「← 返回测试看板」关闭弹窗，另提供「新标签打开 ↗」；
- 运行期间实时打印 pytest 日志（黑底日志区），状态栏显示进度；服务短暂中断时自动重连，刷新页面亦可恢复正在运行任务的日志与停止按钮；
- 测试结束后自动生成中文 Allure + 看板报告，页面统计和用例明细自动刷新；
- 同一时间只允许一个任务运行；服务只监听本机，不会对外网开放。

> 若不启动服务直接双击 `reports/dashboard.html`，看板仍可查看历史结果，但测试按钮会置灰并提示先启动看板服务。

每个模块也可直接用 pytest 启动：
```bash
python -m pytest testcases/test_01_login.py -v
```

> 每个模块完全独立：自动确保前后端服务、每个用例重置种子数据、独立浏览器实例，互不干扰。

### 13.4 可视化报告

```bash
python run.py all --report   # 跑完全部并生成报告
python run.py report         # 仅根据已有结果生成报告
```

生成两份可视化产物：
- `reports/allure-report/index.html`：**Allure 报告**（特性/场景分组、步骤、耗时、失败截图、附件）。
- `reports/dashboard.html`：**自包含看板**（不依赖 Allure CLI，双击即可看总通过率、各模块通过率条形图、用例明细、失败截图链接）。

> **中文界面与完整元数据**：Allure 原生界面为英文，`zh_allure.py` 会在每次生成报告后自动把 112 处界面文案（总览/类别/通过/失败/耗时等）和报告标题汉化为中文，移除 Google Analytics 外链并加入「返回测试看板」入口；`run.py` 生成报告前写入 `environment.properties`（系统平台、Python/pytest/selenium 版本、浏览器、被测系统、测试框架、测试人员、用例总数）、`categories.json`（产品缺陷/元素异常/超时/脚本异常四类）与 `executor.json`（本地看板或 GitHub Actions 执行器信息），使 Allure 的「运行环境 / 分类 / 执行器」页有完整内容；`report_viewer.py` 生成的看板本身即为中文。

Allure 报告也可直接启动本地服务查看：
```bash
python run.py report
# 或：tools/node_modules/.bin/allure open reports/allure-results
```

### 13.5 测试设计要点（对应评分要求）

- **PO 模式**：页面元素封装在 `pages/`，测试用例只调用业务语义方法（如 `login()`、`add_goods()`），元素变更只需改 PO 层。
- **工具类 & 基类**：`common/base_page.py` 统一封装显式等待、Element Plus 特殊组件（input-number / select / MessageBox）、失败截图。
- **数据驱动**：登录、注册、商品、订单筛选的测试数据放在 `data/*.yaml`，通过 `pytest.mark.parametrize` 驱动，改数据不改代码。
- **日志配置**：`common/logger.py` 输出到控制台与 `logs/automation.log`（滚动），每个关键操作留痕。
- **Allure**：`@allure.feature/story/title/step` 分层标注，失败自动附截图与页面源码。
- **业务流程**：用例按真实业务流程编写（加购→下单→取消、新增商品→搜索→上下架），非孤立元素检查。

---

## 14. 仓储管理扩展模块与持续集成（CI）

### 14.1 系统体量扩展：仓储管理

为满足「Web 系统体量达到仓库管理系统级别」的要求，本系统在原有商品订单管理（OMS）基础上扩展了完整的仓储管理子系统，前后端分层实现：

| 模块 | 后端 | 前端 | 说明 |
|---|---|---|---|
| 仓库管理 | `/api/warehouse/warehouses` | `/admin/warehouses` | 仓库编码/名称/位置/容量/启停，编码唯一、有库存禁止删除 |
| 入库管理 | `/api/warehouse/inbounds` | `/admin/inbound` | 入库单确认后增加库存台账，含数量/仓库/商品校验 |
| 出库管理 | `/api/warehouse/outbounds` | `/admin/outbound` | 出库单校验库存充足后减少库存台账 |
| 库存管理 | `/api/warehouse/inventory` | `/admin/inventory` | 库存台账分页、按商品/仓库筛选、低库存预警 |
| 报表分析 | `/api/warehouse/report` | `/admin/report` | 累计出入库、当前库存、预警数、各仓库库存分布 |

后端采用与既有 OMS 一致的 `models / schemas / dao / services / api` 五层架构（`app/models/warehouse.py` 等），业务校验集中在 service 层并返回中文错误，便于异常场景断言。

### 14.2 自动化测试覆盖三大模块（每模块 ≥15 用例）

新增测试模块，采用**等价类划分、边界值分析、异常场景**设计方法，共 64 条用例：

| 模块 | 文件 | 用例数 | 设计方法示例 |
|---|---|---|---|
| 仓储-入库 | `testcases/test_07_inbound.py` | 19 | 有效等价类；边界值（数量=1/0/-1/100）；异常（未选商品/仓库、数量为空） |
| 仓储-出库 | `testcases/test_08_outbound.py` | 21 | 有效等价类；边界值（数量=1/等于库存/超库存/0/-1）；异常（零库存商品） |
| 仓储-库存 | `testcases/test_09_inventory.py` | 24 | 场景法（精确/模糊/无效查询、预警筛选）；业务联动（出入库影响库存）；仓库与报表 |

测试数据全部外置到 `data/warehouse_data.yaml`，每条用例带 `case_id` 与 `design_method`，在 Allure 报告标题中展示，便于追溯设计方法。页面对象集中封装在 `pages/warehouse_pages.py`（PO 模式），元素均带稳定 `data-testid`。

运行方式：
```bash
python run.py list          # 可见到新增的 [7][8][9] 三个模块
python run.py 7              # 单独跑入库模块
python run.py 7 8 9 --report # 跑三个仓储模块并生成报告
python run.py all --report   # 跑全部 88 条用例并生成报告
```

### 14.3 持续集成（CI）

提供两套 CI 配置，均实现「代码提交 → 装依赖 → 建库 → 起服务 → 跑全量测试 → 生成并归档 Allure 报告」的完整流水线：

1. **GitHub Actions**：`.github/workflows/automated-tests.yml`
   - 触发：push / PR 到 main、master 分支，或手动 Run workflow；
   - Ubuntu 环境，Python 3.11 + Node 20 + Chrome（headless，Selenium Manager 自动匹配驱动）；
   - 前后端服务由 `conftest.py → server_manager.py` 自动拉起，与本地 `run.py all` 执行路径一致；
   - 测试结束后无论成败均生成中文 Allure 报告与可视化测试看板 `dashboard.html`，上传 `test-dashboard`、`allure-report`、`allure-results` 为构建产物（保留 30 天）；
   - 主分支运行成功后自动通过 `deploy-dashboard` 任务将看板与报告发布到 **GitHub Pages**，可直接在线查看测试网页。

2. **Jenkins**：`Jenkinsfile`
   - 声明式流水线，需 Jenkins 安装 Python 3.11+、Node 20+、Chrome、Allure 插件；
   - 六个阶段：检出 → 装依赖 → 初始化数据库 → 启动服务 → 运行测试 → 生成 Allure 报告；
   - `post` 块归档报告与日志、清理服务进程，并根据结果输出成功/失败提示。

> 两套配置中服务启动、依赖安装、报告生成等步骤均与本地 `run.py` 保持一致，CI 与本地运行结果可相互印证。

### 14.4 仓位/基础信息与报表分析补强模块（模块 10）

对照课题要求中「基础信息管理、仓位管理、报表分析」三项功能，原模块 9 虽已涉及，但仅 10 条仓库用例与 2 条报表用例、未独立成模块。为**不改动既有 9 个模块**，新增独立模块 `testcases/test_10_warehouse_basic.py`（20 条）与数据文件 `data/warehouse_basic_data.yaml`，并在 `run.py` / `report_viewer.py` 的模块清单中追加 `[10]`：

| 分组 | 条数 | 设计方法 |
|---|---|---|
| 仓位/基础信息（数据驱动） | 12 | 等价类（有效/无效）、边界值（容量 0/1/999999、编码长度 1/30/31）、异常场景（编码重复/为空、名称为空、负数容量） |
| 仓位业务场景 | 2 | 场景法（按状态筛选）、异常场景（删除有库存仓位被拒绝） |
| 报表分析 | 6 | 等价类-有效（四项指标/分布）、场景法（总览分项）、业务联动（出入库影响报表指标） |

全部复用既有 `BasePage`、`WarehousePage/ReportPage/InboundPage/OutboundPage`、YAML 数据驱动、日志与 Allure，异步渲染统一用轮询等待而非固定睡眠，避免极速档偶发失败。运行 `python run.py 10` 可单独执行；全量用例由 88 条增至 108 条。

### 14.5 持续集成邮件通知（测试结束自动发测试报告）

CI 流水线在测试结束后（无论成功或失败）自动发送一封**中文测试报告邮件**，实现「代码提交 → 自动测试 → 结果主动送达」的持续集成闭环。邮件内容包括：通过/失败结论、用例总数/通过/失败/通过率四张汇总卡、10 个模块的执行情况表、失败用例明细、构建信息（仓库、分支、提交、构建号、触发人、耗时）、Allure 详细报告与可视化看板入口，并附上自包含的 `自动化测试可视化看板.html` 附件（收件人无需部署环境，浏览器直接打开即可看全部用例明细）。

实现为纯标准库模块 `selenium_tests/common/report_mailer.py` + 入口 `selenium_tests/send_report.py`，本地、GitHub Actions、Jenkins 三处复用同一份代码，无需新增 pip 依赖；凭据全部走环境变量 / CI Secrets，不写入仓库。

**1) 准备发件邮箱（以 QQ 邮箱为例，约 2 分钟）**

1. 登录 QQ 邮箱网页版 →「设置 → 账号」→ 找到「POP3/IMAP/SMTP…服务」，开启「IMAP/SMTP服务」；
2. 按提示用手机发短信验证，得到一串 **16 位授权码**（不是 QQ 登录密码）；
3. 常用 SMTP 参数：`smtp.qq.com` / `465` / SSL；163 邮箱为 `smtp.163.com` / `465`；Gmail 为 `smtp.gmail.com` / `587` + `SMTP_STARTTLS=1`（需应用专用密码）。

**2) GitHub Actions（推荐，与已完成的两套 CI 配置一致）**

进入仓库 **Settings → Secrets and variables → Actions → New repository secret**，添加 5 个 Secrets：

| Secret | 示例值 | 说明 |
|---|---|---|
| `SMTP_HOST` | `smtp.qq.com` | SMTP 服务器 |
| `SMTP_PORT` | `465` | 端口 |
| `SMTP_USER` | `123456789@qq.com` | 发件邮箱 |
| `SMTP_PASSWORD` | `abcdefghijklmnop` | 16 位**授权码** |
| `MAIL_TO` | `teacher@xx.edu.cn,me@qq.com` | 收件人，多个用逗号分隔 |

之后每次 push / PR / 手动 Run workflow，`.github/workflows/automated-tests.yml` 的「发送中文测试报告邮件」步骤（`if: always()`）都会发信，主题形如 `[通过 108/108] 商品订单管理系统 · 自动化测试 CI 报告`，正文报告链接自动指向 GitHub Pages 上的 Allure 报告与看板。**未配置 Secrets 时只打印提示并跳过，不会让构建变红。**

**3) Jenkins**

在「系统管理 → 系统配置 → 全局属性 → 环境变量」添加同名变量，`Jenkinsfile` 的 `post { always { … } }` 已加入 `python send_report.py`；也可用 `withCredentials` 绑定凭据后注入。邮件中的构建信息会自动识别为 Jenkins 并带上任务名、构建号、分支与构建日志链接。

**4) 本地调试与答辩演示（不真的发信）**

```bash
cd selenium_tests
python send_report.py --dry-run      # 只生成 reports/mail-preview.html 预览
python send_report.py --to me@qq.com # 显式指定收件人后真实发送
python run.py mail                   # 等价入口
```

真实发送前设置环境变量（PowerShell 示例）：

```powershell
$env:SMTP_HOST="smtp.qq.com"; $env:SMTP_PORT="465"
$env:SMTP_USER="123456789@qq.com"; $env:SMTP_PASSWORD="16位授权码"
$env:MAIL_TO="teacher@xx.edu.cn"; python send_report.py
```

> 答辩演示路径：`--dry-run` 生成的 HTML 预览即邮件正文效果；GitHub Actions 的 Actions 页面可展示「发送中文测试报告邮件」步骤日志；配合已发布的 GitHub Pages 报告地址，即可完整呈现「持续集成 + 结果通知」闭环。
