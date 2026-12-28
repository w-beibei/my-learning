# 5 天冲刺：边做前后端通的后台管理系统，边把基础语法过一遍

> **插在阶段 1 与阶段 2 之间，只用 5 个工作日。** 第 6 个工作日作缓冲，不排新内容。
> **调整（2026-12-25）：** 基础语法只做**一次系统通览**（`reference/python-syntax-from-app.html`，约 15–20 分钟读完，之后遇到不熟的随手查）；**5 天的主线是项目实操**：每天在 RepoPal 上往前推一层、当天跑通并验收。**项目代码由你借助 AI 自己完成，我不直接给成品代码**；我给需求清单 + 验收命令 + 关键坑/自检点，写完发我 review，卡住我按链路帮你定位到哪一站、哪一行。
> **5 天结束时要拿到的东西（范围已锁定）：** 一个能登录、能分页搜索、能增删改查的后台管理系统——后端 FastAPI + MySQL（`projects/repopal`），前端 Vue 3 + Vite + Element Plus + axios + vue-router（`projects/repopal/admin`），浏览器里真实可用。纯学习后端练手，不部署上线。

## 一、为什么插这 5 天

- 阶段 1 已经做完：FastAPI + MySQL 的增删查通、前端页面联调通、索引看过 EXPLAIN。但代码是"跑通了"，不是"每行都懂"——你自述 Python 语法很多不熟。
- 接下来是 6 个工作日 → 5 天冲刺 + 1 天缓冲，然后休产假。**冲刺的产物要能扛过产假**：一个真能点得动的后台 + 一张全链路图 + 一张语法速查卡，回来能直接捡起来。
- 你已会前端，Vue 3 + Element Plus 是主场；这 5 天真正要练的是**后端**：鉴权、分页、更新、分层，以及把前后端接起来。语法在用的过程中遇到再查，比单独刷语法题高效。

**这 5 天不做的事（范围锁死，超出的一律进加餐/以后）**：不做注册、多角色/RBAC、头像/文件上传、复杂 UI 美化、部署上线、Redis/大模型/流式输出、花哨动画。业务表只做 `items` 一张。

## 二、最终 MVP 范围（5 天只围绕这张清单干活）

### 数据库（3 张表）

| 表 | 字段 | 说明 |
| --- | --- | --- |
| `users` | `id`、`username`（唯一）、`password_hash`、`created_at` | 密码存 hash，不存明文；初始化时 seed 一个 `admin / admin123` |
| `tokens` | `token`（主键）、`user_id`、`created_at` | 登录成功发一个随机 token 存这里；生产常用 JWT，这里先用表存，原理一样（服务端能认出你是谁） |
| `items` | `id`、`name`、`done`（0/1，默认 0）、`created_at` | 已加 `done` 列（Day 2 完成） |

### 后端接口（6 个）

| 方法 | 路径 | 作用 | 要带 token？ |
| --- | --- | --- | --- |
| POST | `/login` | 校验用户名密码，成功返回 `{token, username}`，失败 401 | 否 |
| GET | `/me` | 返回当前登录用户 | 是 |
| GET | `/items?page=1&page_size=10&keyword=` | 分页 + 按名称搜索，返回 `{items, total}` | 是 |
| POST | `/items` | 新建一条（name 必填、1–50 字；done 默认 false） | 是 |
| PUT | `/items/{id}` | 修改 name / done，id 不存在 404 | 是 |
| DELETE | `/items/{id}` | 删除，id 不存在 404 | 是 |

鉴权方式：`HTTPBearer` + `Depends(get_current_user)`，token 无效/缺失返回 401；`/docs` 右上角出现 Authorize 按钮，贴 token 就能测。不新增 Python 依赖（hash 用标准库 `hashlib`，token 用 `secrets`）。

### 前端（`projects/repopal/admin/`，Vue 3 + Vite + Element Plus + axios + vue-router）

- `/login` 登录页：`el-form` 账号密码 → `POST /login` → 成功存 token、跳 `/items`；失败显示后端错误。
- `/items` 列表页（`el-container` 布局 + 顶栏显示当前用户 / 退出）：
  - 搜索框 + `el-table`（id、名称、完成状态、创建时间、操作列：编辑/删除）；
  - `el-pagination` 分页（`total` 来自后端）；
  - 新增/编辑共用一个 `el-dialog` + `el-form`（name 必填且 ≤ 50，`done` 用 `el-switch`）；
  - 删除前 `ElMessageBox.confirm`；成败用 `ElMessage` 提示。
- `src/api/http.js`：axios 实例，请求拦截器自动带 `Authorization: Bearer <token>`；响应拦截器 401 清 token 跳登录，并把后端 `detail`（数组/字符串两种形态）统一转成可读文字。
- Vite `server.proxy`：`/api` → `http://127.0.0.1:8000`（开发期由 Vite 代理转发，浏览器不发跨域请求，不用管 CORS；真实项目开发也这么做）。
- 路由守卫：没 token 访问 `/items` 跳 `/login`。

### 验收标准（Day 5 当天在浏览器里逐条过）

1. 输入 `admin / admin123` 能进列表；输错密码有清晰错误提示。
2. 列表能搜索、能翻页；新增/编辑/删除后表格立刻更新。
3. 刷新页面仍是登录态；点「退出」回登录页；手删 localStorage 里的 token 再访问 `/items` 会被踢回 `/login`。
4. 重启 uvicorn 后数据还在；不带 token 直接 `curl /items` 返回 401。
5. 能指着 Network 面板说出：一次登录/一次列表请求分别经过了哪几站。

## 三、调整后的节奏（以项目为主）

- **语法：一次通览 + 随手查。** 集中读一遍 `reference/python-syntax-from-app.html`（15–20 分钟，按项目代码组织的 1–13 节），之后项目里遇到新语法只花 3–5 句话讲"它解决什么、长什么样、在这行代码哪"，不再单独出题、不再每天留语法块。
- **项目：每天一层，你借助 AI 自己写、当天跑通。** 每天开门先看「今天要加的功能 + 验收命令 + 关键坑」；你按自己的方式（含 AI 助手）完成，写完先用验收命令自查，再把代码/报错发我 review（先找真 bug → 改代码加注释 → 讲后果）。**我不直接给成品代码**；卡住时告诉我报错或现象，我按链路说清断在哪一站、该查哪一行、常用写法长什么样。
- **自检点。** 每天会给 3–5 个必查点（如 Day 3：「无 token 必须 401、库里密码是 hash、`/docs` 能 Authorize」），验收命令输出与预期对上就算过。
- **代码 review 只针对你写的部分。** 你写的代码按「先找真 bug → 改代码加注释 → 讲后果」过；卡住时我给定位和关键写法，不贴整套成品。
- **启动环境**（每天第一件事，约 1 分钟）：Docker Desktop 不会开机自启 → 手动打开 Docker Desktop → `cd projects/repopal && docker compose up -d` → `uv run uvicorn app:app --port 8000`。所有 `uv run` 都必须在 `projects/repopal` 目录下执行。
- **时间很紧时砍什么**：先砍加餐，再砍 UI 美化（表格能用就行），最后才砍 Day 5 的「编辑」功能（保留登录 + 列表 + 新增 + 删除）。
- **每天打卡**：在下面「打卡记录」里更新；Day 5 结束时把语法要点与全链路图定稿成 reference。

## 四、五天总览（Day 1–3 已完成；Day 4–5 待做）

| 天 | 主题 | 项目产出 | 状态 |
| --- | --- | --- | --- |
| Day 1 | 语法一次通览 + 一次请求的一生 | `drill.py` 复查；`create_item` 逐站标注；全链路 7 站 + 回程；MVP 范围表 | ✅ 已完成 |
| Day 2 | MySQL 这一站 + 分页搜索与更新接口 | `db_syntax_drill.py`；`items` 加 `done`；`GET /items` 改 `page/page_size/keyword` → `{items,total}`；新增 `PUT /items/{id}` | ✅ 已完成（用户借助 AI 完成，已 review） |
| Day 3 | 登录 + token + 401 鉴权 | `users`/`tokens` 表 + `admin/admin123`；`POST /login`、`GET /me`；`HTTPBearer` + `Depends(get_current_user)` 挂到 items 4 个接口；`/docs` Authorize 实测 | ✅ 已完成 |
| Day 4 | 后端分层 + 日志 + Vue3 脚手架与登录页 | 后端拆成 `app.py`+`db.py`+`deps.py`+`routers/auth.py`+`routers/items.py` + 请求日志；`projects/repopal/admin/`（Vite + Vue3 + Element Plus + axios + router）；`/login` 跑通并跳占位页 | 🔄 进行中（`lessons/0014`、`0015`） |
| Day 5 | 列表页 CRUD 端到端 + 排障 + 总复盘 | `Items.vue`（搜索/表格/分页/新增/编辑/删除/退出）；对照验收 5 条逐条过；重画全链路图；写 3 个待补问题 | 待做 |
| Day 6 | 缓冲日 | 补齐未做项、问清 3 个问题、`README.md` 5 行启动说明、打卡收尾 | 待做 |

## 五、每天详情（Day 3–5 为重点）

### ✅ Day 1（已完成）· 语法通览 + 一次请求的一生

- 语法：`0009` 覆盖类型、f-string、list/dict/tuple、if/for、`is None`、def/默认参数/返回、类型注解；`drill.py` review 完（`list` 改名 `items`、`page_offset` 补默认值）。
- 流程：`0010` 七站 + 回程（浏览器 → uvicorn → 路由 → CORS → Pydantic → 函数+PyMySQL → MySQL → JSON 回程）；422 是站 5，`/nope` 404 是站 3，`/items/99` 404 是站 6，停 MySQL 的 500 是站 6 调站 7 失败，跨域是站 4。
- 动手：`create_item` 逐站标注已 review（修了冒号被注释掉的语法错误、`commit` 标错、漏标 `try/with/finally/close`）；MVP 范围表已确认。

### ✅ Day 2（已完成，2026-12-25）· MySQL 这一站 + 分页搜索与更新接口

**完成记录**：用户借助 AI 自己完成了 `app.py` 的 Day 2 改动（`ItemIn.done`、`create_item` 写入并返回 `done`、`GET /items` 分页搜索返回 `{items,total}`、`PUT /items/{id}`、`GET /items/{id}` 与 `/items/search` 带上 `done`、`init_db()` 建表含 `done`）并按验收命令自查。review 时修了 4 处：① 去掉编辑器自动导入的 `from turtle import done`；② `list_items` 里两句单独执行的 `cur.execute("WHERE name LIKE %s")`（非法 SQL，导致 500）改成先拼 `where/params` 再查；③ 数据查询 SELECT 补上 `done`、返回 `{items,total}`；④ 去掉 `search_items`/`get_item` 上默认 `done=False` 的过滤（会让已完成记录查不到）。清理遗留测试行后库回到 100003 行；实测通过：两页数据不重叠 `total=100003`、`keyword=item-99999` → `total=1`、`page=0`/`page_size=200` → 422、POST/PUT/相同值 PUT 200/不存在 PUT 404/DELETE 均正常。

**当日任务清单（已完成，供回看）**

1. `db_syntax_drill.py`：插入 → 按 name 查询（确认行是 dict）→ 按 id 删除并打印 `rowcount`；另做一次"故意不 commit 就 `conn.close()`"实验，用 MySQL 客户端确认库里查不到。测试数据删干净。
2. 加 `done` 列：`ALTER TABLE items ADD COLUMN done TINYINT(1) NOT NULL DEFAULT 0;`，并同步写进 `init_db()` 的 `CREATE TABLE`。
3. `ItemIn` 加 `done: bool = False`；`POST /items` 写入 `done` 并在返回里带上（不传时为 `false`）。
4. 重写 `GET /items`：`page: int = 1, page_size: int = 10, keyword: str = ""`；非法参数 422；`keyword` 非空用 `WHERE name LIKE %s` 传 `f"%{keyword}%"`；返回 `{"items": [...], "total": n}`，每行带 `done`。
5. 新增 `PUT /items/{id}`：更新 `name`、`done`，不存在 404，成功返回更新后的行。

**这次踩过的坑（保留作自检点）**

- 编辑器自动导入：`from turtle import done`（写 `done` 字段时编辑器乱补的 import）——删掉，别留无关导入。
- 单独 `cur.execute("WHERE name LIKE %s")` 不是完整 SQL → MySQL 报 1064 → 接口 500；`where`/`params` 只拼字符串和参数，不能当成语句执行。
- **`PUT` 别用 `cur.rowcount == 0` 判 404**：MySQL 的 `UPDATE` 统计"真正被改动的行数"，提交的值和库里一样时也是 0（实测），会误判 404；正确做法 `UPDATE → commit → SELECT`，`row is None` 才 404。
- 忘了 `commit()`：同连接 SELECT 看得到未提交修改，别的连接看不到、连接关闭回滚——`PUT` 的 commit 必须在。
- MySQL 没有真布尔：`done` 从库里读回来是 `1/0`；`POST` 返回的是 `false/true`（Day 5 前端统一处理）。

### Day 3（项目实操 1）· 登录 + token + 401 鉴权

**今天要加的功能**：给后台加"登录"，让 items 的 4 个接口都要认 token。

- **做法（你借助 AI 写，按下面验收命令自查；写完发我 review）**
  1. `init_db()` 补建 `users`、`tokens` 两张表；seed `admin / admin123`（`hashlib.pbkdf2_hmac` + 随机盐存 `password_hash`，明文不入库）。
  2. `POST /login`：请求体 `{username, password}`，校验失败 `401`；成功 `secrets.token_urlsafe(32)` 生成 token 写入 `tokens` 表（记 user_id），返回 `{token, username}`。
  3. `GET /me` 返回当前用户；写 `get_current_user` 依赖：`HTTPBearer()` 读 `Authorization: Bearer <token>` → 查 `tokens` 表 → 查不到 `raise HTTPException(401)`。
  4. 给 `GET /items`、`POST /items`、`PUT /items/{id}`、`DELETE /items/{id}` 挂上依赖（参数里加 `_: str = Depends(get_current_user)`；`/login` 不挂）。
- **验收命令 / 现象**
  ```bash
  # 无 token 调列表 → 401；假 token → 401
  curl -s -o /dev/null -w "%{http_code}\n" "http://127.0.0.1:8000/items"
  curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer fake" "http://127.0.0.1:8000/items"
  # 登录成功拿 token → 带 token 调列表 → 200
  curl -s -X POST http://127.0.0.1:8000/login -H "Content-Type: application/json" -d '{"username":"admin","password":"admin123"}'
  # 错密码 → 401
  curl -s -o /dev/null -w "%{http_code}\n" -X POST http://127.0.0.1:8000/login -H "Content-Type: application/json" -d '{"username":"admin","password":"wrong"}'
  ```
  `/docs` 里点右上角 **Authorize** 贴 token → 调受保护接口成功；再删除 token 调 → 401。
- **实现时的 3 个关键点**：① 装饰器 `@app.post` 是登记路由（不是调用函数），`Depends(get_current_user)` 是"请求进来先执行这个函数，结果注入参数，抛 401 就不进你的函数"；② 密码只存 `盐+hash`，登录时用同样算法算一遍比对；③ token 存表 = 服务端能查"你是谁"，删掉这行等于登出。
- **自检**：把登录接口返回的 `username` 改成你自定义的展示名，或给 `/login` 的 401 detail 改成中文提示；改完在 `/docs` 或 curl 验证。
- **过关**：能说清 401/404/422 分别是谁在什么条件下抛的、`Depends` 做了什么、为什么密码不能明文存。

### Day 4（项目实操 2）· 后端分层 + 日志 + Vue3 脚手架与登录页

> 课程：上半场 <a href="lessons/0014-day4-backend-layers-logging.html">0014 · 后端分层 + 请求日志</a>；下半场 <a href="lessons/0015-day4-vue3-scaffold-login.html">0015 · Vue3 脚手架 + 登录页</a>。

**今天要加的功能**：后端拆文件、加请求日志；前端项目建起来，登录页连上后端跑通。

- **后端（你借助 AI 写；目标结构如下，写完按验收点自查）**：拆成 `app.py`（入口：建 app、CORS、include_router、日志中间件）+ `db.py`（`DB_CONFIG`、`get_conn`、`init_db` + seed，含 `done`/`users`/`tokens`）+ `deps.py`（`HTTPBearer` + `get_current_user`）+ `routers/auth.py` + `routers/items.py`；启动命令仍 `uv run uvicorn app:app --port 8000` 不变；每个请求终端多一行 `方法 路径 状态 耗时`。验收：6 个接口（登录/无 token 401/带 token 200/分页/PUT/DELETE）全部照旧。
- **前端（你借助 AI 搭脚手架和登录页）**：`projects/repopal/admin/` 用 Vite 建 Vue3 项目，装 `element-plus`、`axios`、`vue-router`；`vite.config.js` 配 `server.proxy: { '/api': { target: 'http://127.0.0.1:8000', rewrite: p => p.replace(/^\/api/, '') } }`；`src/api/http.js`：axios 实例 + 请求拦截器带 `Authorization: Bearer <token>` + 响应拦截器 401 清 token 跳 `/login`、把 `detail`（数组/字符串）统一转成可读文字；`/login` 页（`el-form`）→ `POST /api/login` → 存 `token`/`username` 到 localStorage → 跳 `/items`（先占位）；路由守卫：没 token 跳 `/login`。
- **验收**：`pnpm dev` 起 5173；浏览器 `admin / admin123` 登录成功跳到占位页；错密码显示后端错误文案；刷新仍在登录态；手删 localStorage 的 token 后刷新被踢回登录；Network 里看到 `/api/login` 是 200 且同源（没有 CORS 预检）。
- **实现时的 3 个关键点**：① 一次请求在后端经过 `app.py → 路由文件 → deps.py → db.py` 的顺序；② `APIRouter()` + `include_router` 把路由从入口拆出去；③ Vite proxy 让浏览器只请求 5173 同源地址，所以开发期不需要 CORS。
- **自检**：把 `/login` 页的标题/按钮文字改成你自己的后台名字，或加一条"用户名不能为空"的简单表单校验；改完在浏览器验证。
- **过关**：能按顺序说出请求经过哪几个文件；能说清 token 存哪、每次请求谁带上它、401 在哪被拦截。

### Day 5（项目实操 3）· 列表页 CRUD 端到端 + 排障 + 总复盘

**今天要加的功能**：把后台唯一的业务页 `/items` 做完整，对照“验收标准 5 条”在浏览器里逐条过。

- **做法（你借助 AI 写 `Items.vue` + 布局，写完逐条验收并发我 review）**：`el-container` 布局（顶栏显示用户名 + 退出）；搜索框（回车/按钮触发，把 `keyword` 传给后端并回到第 1 页）；`el-table`（id、name、done 用 `el-tag`/`el-switch` 显示并处理 0/1、created_at、操作：编辑/删除）；`el-pagination`（`current-page`、`page-size`、`total`、`page-sizes`，翻页重新请求）；新增/编辑共用一个 `el-dialog` + `el-form`（name 必填 ≤ 50、done 用 `el-switch`；保存调 `POST /items` 或 `PUT /items/{id}`，成功 `ElMessage.success` + 关弹窗 + 刷新）；删除 `ElMessageBox.confirm` → `DELETE /items/{id}` → 刷新；退出清 token 跳 `/login`。
- **逐条验收（必做）**：① `admin/admin123` 登录进列表，错密码有提示；② 搜索/翻页/新增/编辑/删除后表格立刻更新；③ 刷新保持登录、退出回登录、删 localStorage token 被踢回；④ 重启 uvicorn 数据还在、无 token `curl /items` 返回 401；⑤ 指着 Network 说出登录和列表请求各经过哪几站（浏览器 → Vite proxy → uvicorn → 路由 → 鉴权 → 校验 → 函数 → MySQL → JSON → 表格）。
- **排障演练（10 分钟）**：手改错 localStorage 的 token 或停掉 uvicorn，按「Network/Console → Vite 终端 → uvicorn 日志 → 状态码属于哪一站 → 查库」定位一次并恢复。
- **总复盘（10 分钟）**：空白纸重画全链路图，把 5 天用到的语法标到对应站；写下 3 个"还说不清的点"（产假回来后第一批补课）。
- **加餐**：`uv add --dev pytest httpx`，用 `TestClient` 写 2 个测试（无 token `POST /items` 401、带 token 新建 200）。
- **过关**：验收 5 条全过；能不看代码讲 10 分钟「我这个后台的一次请求是怎么走的」。

### Day 6 · 缓冲日（不排新课）

- 补齐 Day 1–5 没做完的项或加餐；把「编辑」等被砍的功能补上。
- 把 3 个「说不清的点」发我问透（只回答，不展开新内容）。
- 在 `projects/repopal/README.md` 写 5 行启动说明：后端 `docker compose up -d` + `uv run uvicorn app:app --port 8000`；前端 `cd admin && pnpm install && pnpm dev`；测试账号 `admin / admin123`。
- 更新本文件底部「打卡记录」，然后安心休产假。
- **产假期间不排任务**；回归第一课（不在 5 天内）：先做一次环境回归（打开 Docker Desktop → `docker compose up -d` → 后端启动 → `pnpm dev` → 登录看到列表），再继续阶段 2。

## 六、这 5 天结束时会多出什么

- 一个能跑、你能逐行讲清的后台管理系统：后端 `app.py` + `db.py` + `deps.py` + `routers/`（登录、分页搜索、增删改查、鉴权、日志），前端 `projects/repopal/admin/`（Vue3 + Element Plus，登录页 + 列表页 CRUD）。
- 一份自己画的**后端全流程地图**（由我整理成 reference，冲刺最后定稿）。
- 一份系统速览过的 **Python 语法速查表**（`reference/python-syntax-from-app.html`，冲刺最后按 5 天实际坑点补全）。
- 3 个明确写下来的"还说不清的点"——产假回来第一件事就解决它们，然后无缝进阶段 2。

## 七、打卡记录

| 天 | 日期 | 状态（完成/部分/跳过） | 卡在哪 / 明天第一件事 |
| --- | --- | --- | --- |
| Day 1 语法通览 + 请求的一生 + 范围表 | 2026-12-2x | 完成 | — |
| Day 2 MySQL 五步 + 分页/更新接口 | 2026-12-25 | 完成（用户借助 AI 完成，已 review） | 下一步 Day 3：登录 + token + 401 |
| Day 3 登录 + token + 401 鉴权 | 2026-12-28 | 完成（代码已实现：users/tokens 建表 + seed、/login、/me、get_current_user 依赖挂到 6 个 items 接口） | 下一步 Day 4 上半场：后端分层 + 日志 |
| Day 4 后端分层 + 日志 + Vue3 登录页 |  | 进行中 | 先做 0014 拆文件 + 日志，再做 0015 脚手架 + 登录页 |
| Day 5 列表页 CRUD + 复盘 |  |  |  |
| Day 6 缓冲 |  |  |  |
