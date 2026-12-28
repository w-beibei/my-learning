# NOTES

## 用户偏好
- **项目由用户借助 AI 自己写，别给成品代码（2026-12-25 最终确认）**：用户先说"这样写得太慢，学起来效率也很低"，随后明确"项目先不要给成品代码，我可以学习的时候借助 ai 完成"。冲刺剩余时间的做法：语法只一次通览（不逐块、不刷题、不留长测验）；项目每天给「功能清单 + 验收命令 + 关键坑/自检点」，用户用 AI 自己写，写完发我 review（先找真 bug → 改代码加注释 → 讲后果）；卡住时快速定位到哪一站/哪一行、给关键写法或命令，但**不贴整套成品代码**，也别用挤牙膏式 hint 拖慢进度。
- **语法一次通览、主线练项目（2026-12-25 再调整）**：用户要求"基础语法只需要系统过一遍，主要这 5 天的小项目可以进行练习"。已把 SPRINT.md 改为：语法只在 Day 1 用 `reference/python-syntax-from-app.html` 系统通览一遍（按项目代码组织的 1–13 节，之后遇到随手查），取消每天语法块与从零作业；Day 3–5 全部用于项目实操（每天加一层功能、当天跑通验收，我给成品代码+3 个要点，用户跑验收并改 1 处小地方）。
- 每次课 10–15 分钟：碎片时间，短课 + 少量练习。不要一次塞多个概念。
- 目标是"能用在工作里"，不是学术研究。例子要贴近前端真实工作场景。
- 语言：中文讲解；术语保留英文原名（如 bundle、reverse proxy、CORS、JWT），便于对照官方文档。
- 不要概念轰炸：新概念必须先讲"它解决什么麻烦"，再给名字；一次课只引入一个新概念。
- 每课必须有可见结果（能跑 / 能点 / 能返回），纯理论课直接判为设计失败。
- 用户是零基础，需要明确告知"这条命令在哪敲、敲完应该看到什么"。
- **练习后必做代码 review（2026-11-25 明确要求）**：每课实操/小挑战由用户自己先写，写完我再动手优化他的真实代码并补注释，而不是直接给标准答案。review 的顺序固定为：①先说有没有真 bug（会返回错东西 / 会崩 / 会慢 / 有安全风险）→ ②改代码 + 逐行注释 → ③解释每条改动对应的后果。保持他的写法和命名，不做"更优雅但看不懂"的重构。

## 工作笔记
- **当前主线（2026-11-16 起）**：从零补后端 + Agent，围绕单一项目 RepoPal（代码库问答助手）分 6 阶段生长。完整路线、过关标准、时间表见 **`CURRICULUM.md`**；改动动机见 `learning-records/0003-switch-to-fullstack-agent-practice.md`；新使命见 `MISSION.md`。
- **2026-12-23 插入 5 天冲刺（阶段 1.5）**：阶段 1 已学完；用户自述 Python 基础语法不熟，要求暂缓阶段 2，在阶段 2 前用 5 个工作日过一遍「后端全流程 + Python 语法」，并明确**冲刺 5 天的产出锁定为一个前后端通的简单后台管理系统**（纯学习练手）：后端 FastAPI + MySQL（RepoPal 原地扩展），前端 `projects/repopal/admin/` 用 **Vue 3 + Vite + Element Plus + axios + vue-router**（用户会前端、指定这套栈）。用户 6 个工作日后休产假 → Day 5 冲刺 + Day 6 缓冲，产假期间不排任务；回归第一课 = 环境重启 + 复盘，再继续阶段 2。计划见 **`SPRINT.md`**，决策见 `learning-records/0004-python-syntax-gap-and-five-day-sprint.md`。
- **冲刺 MVP 范围（锁死，防膨胀）**：3 张表（`users`/`tokens`/`items` 加 `done` 列）、6 个接口（`POST /login`、`GET /me`、`GET /items?page&page_size&keyword` 返回 `{items,total}`、`POST /items`、`PUT /items/{id}`、`DELETE /items/{id}`）；前端 2 个页面（`/login`、`/items` 带搜索/分页/新增编辑弹窗/删除确认/退出）。鉴权用 `HTTPBearer` + `Depends(get_current_user)`，token 存 `tokens` 表（`secrets.token_urlsafe`），密码 `hashlib.pbkdf2_hmac` 加盐 hash，seed `admin/admin123`——**不引新 Python 依赖**；Vite `server.proxy` 把 `/api` 转发到 8000（开发期不触发 CORS）。不做：注册/RBAC、上传、部署、Redis/大模型、UI 美化。
- **冲刺进度**：Day 1–3 已完成；Day 4 进行中。Day 1：`0009`/`0010` 已出并 review 完 `drill.py` 与 `create_item` 标注（修了冒号被注释掉的语法错误、commit 标错、漏标 try/with/finally/close）；用户曾因编辑器旧缓冲覆盖修复——改完文件要提醒他重新加载磁盘文件。
  - **Day 3 已完成（2026-12-28）**：用户借助 AI 在 `app.py` 实现 `users`/`tokens` 建表 + admin seed（pbkdf2_hmac + 盐）、`POST /login`、`GET /me`、`get_current_user`（`HTTPBearer(auto_error=False)`，401），依赖挂在 6 个 items 接口（`/login` 不挂）。
  - **Day 4 已开课（2026-12-28）**：新建 `lessons/0014-day4-backend-layers-logging.html`（拆 `app.py`/`db.py`/`deps.py`/`routers/auth.py`/`routers/items.py` + `@app.middleware("http")` 请求日志）与 `lessons/0015-day4-vue3-scaffold-login.html`（`projects/repopal/admin/` Vite+Vue3+Element Plus+axios+vue-router、Vite proxy `/api`、http.js 拦截器、路由守卫、登录页跳占位 `/items`）；待用户借助 AI 完成并 review。
  - **Day 2 已完成（2026-12-25，用户借助 AI 自己写、我 review）**：用户先用 AI 写了 `app.py` 的 Day 2 改动并自查通过；中途的 basedpyright 报错已处理（`where` 未定义→先初始化再按条件赋值；`cur.fetchone()["total"]` 的 tuple|None 是类型存根不认识 DictCursor 的误报→`# type: ignore`）。我 review 时修了 4 处：去掉编辑器自动导入的 `from turtle import done`；`list_items` 中两句单独执行的 `cur.execute("WHERE name LIKE %s")`（非法 SQL 导致 500）改为先拼 `where/params`；数据 SELECT 补 `done` 并返回 `{items,total}`；去掉 `search_items`/`get_item` 上默认 `done=False` 的过滤（会让已完成记录查不到）。另顺手修：`create_item` INSERT 列名补 `done`、`init_db()` 建表补 `done`（之前撤回时被删）、清遗留测试行 `__db_drill_nocommit__`（id 100018）。实测通过：`page=1/2` 不重叠 `total=100003`、`keyword=item-99999` → `total=1`、`page=0`/`page_size=200` → 422、POST/PUT/相同值 PUT 200/不存在 PUT 404/DELETE 正常；库 100003 行、done 全 0。之后补了逐行注释并统一格式。**下一步 Day 3**：登录 + token + 401 鉴权（`users`/`tokens` 表、`POST /login`、`GET /me`、`HTTPBearer` + `Depends(get_current_user)` 挂到 items 4 个接口）；仍按"用户借助 AI 写、我只给任务清单/验收/坑 + review、不给成品代码"推进，卡住时快速定位。
  - **语法练习已完成（2026-12-25）**：用户要求"把这一课的语法练习给我完成下"。已新建 `projects/repopal/syntax_practice.py`（对应 `reference/python-syntax-from-app.html` 1–12 节，12 段示例 + 打印输出，已用 `uv run python syntax_practice.py` 跑通）并补全 `projects/repopal/db_syntax_drill.py`（1 插入 2 查询 3 删除 4 不 commit 回滚，已跑通；测试行清理后库仍 100003 行，`fetchall()` 空结果为 `()`）；`app.py` 与数据库仍保持撤回后的 Day 1 状态（无 `done`、无 `PUT`），Day 2 项目代码留给用户用 AI 自己写。
  - （旧记录）Day 1 课程：`lessons/0009-day1-python-syntax.html`、`lessons/0010-day1-request-lifecycle.html`；Day 2 课程：`lessons/0011-day2-db-syntax.html`、`lessons/0012-day2-pagination-update.html`（内容仍可回看，按新偏好后续压缩）。
- **冲刺课设计约束（2026-12-23）**：每天 3 个 20–25 分钟原子块（A 语法热身 / B 后端全流程 / C 动手），每天约 1–1.5 小时；语法点全部取自用户自己的 `app.py`、`seed.py`，不另开语法教材；每天 1–2 节原子课，编号从 `0009` 起；动手必须先用户自己写、我按固定顺序 review（见上方 2026-11-25 偏好）；**不要提前讲阶段 2 内容（SSE/Redis/大模型）**，Day 5 只给 `async/await` 认脸。Day 1 加餐先验证 node/pnpm 与 npm install 网络可用（提前排雷）；冲刺结尾产出两张 reference（后端全流程地图、Python 语法速查卡）+ 3 个待补问题。
- 旧主线（2026-09-29 → 2026-11-16）「前端横向知识：构建 · 后端 · 网络运维」已降级为背景知识：`lessons/0001-end-to-end-map.html`、`0002-what-is-build.html` 保留，不再沿三模块推进。
- 待办：从阶段 0 第 1 课开始出课（lesson 0003），先确认用户机器上 Python 是否可用（已确认，见下）。
- 2026-11-16 二次调整（用户要求「针对招聘吃香的后端技术栈穿插学习」）：不新增独立课程，改为在每个阶段挂"顺手装上"的 JD 通用件——阶段 0 加 Linux/Git，阶段 1 加 MySQL/索引/pytest，阶段 2 加 Redis，阶段 3 加任务队列/向量库，阶段 4 加 LangGraph/MCP/评估集，阶段 5 加 Docker Compose/CI。语言仍定 Python，理由与 Java 迁移包见 `CURRICULUM.md` 第三节。

## 环境事实（2026-11-16 实测，写课时以此为准）
- **Python 已装**：`py -V` → 3.14.5，解释器在 `C:\Users\v_wbbiiwang\AppData\Local\Python\pythoncore-3.14-64\python.exe`；`py -m pip` → 26.1.1；`uv` → 0.11.13；Node → v22.23.4。
- **坑**：Git Bash 里 `python` 命中的是微软商店空壳 `AppData\Local\Microsoft\WindowsApps\python.exe`，会提示"run without arguments to install from the Microsoft Store"。以后一律用 `py` 或 `uv run`，不要让他重装。
- **项目骨架已建**：`projects/repopal/`（`uv init --python 3.12 --bare` + `uv add fastapi "uvicorn[standard]"`）。实测 `uv run uvicorn app:app --port 8000` 启动成功，`GET /hello` → `{"message":"hello from repopal","step":1}`，`/docs` → 200。验证完已 kill，端口 8000 空闲。
- 依赖版本参考：fastapi + pydantic 2.14.3 + starlette 1.10.0 + uvicorn 0.54.0。

## 节奏与外部条件
- 用户每周时间不确定（忙时无、闲时一天 2 小时）→ 课程单位从"周"改为"原子课"，配忙闲两档与"必做/加餐"分级，见 `CURRICULUM.md` 第五节。
- **暂无模型 API Key** → 阶段 2 先用本地"假模型"（逐字吐词的函数）打通 SSE 全链路，拿到 Key 只改配置。不要在课上假设他有 Key。
- 进度：lesson `0007`（MySQL 迁移）完成——Docker Desktop 4.103 + WSL 3.0.5.0 装好，`compose.yaml` 起 `repopal-mysql`（mysql:8.4）成功，`app.py` 换成 PyMySQL 版并由我实测通过（POST/GET/404/建表）；小挑战 `Field(min_length=1, max_length=50)` 用户写对，我补了 `model_config = ConfigDict(str_strip_whitespace=True)`（否则 `"   "` 能入库），实测 `""`/`"   "`/51 字符→422，`"  abc  "`→入库 `"abc"`。lesson `0008-index-explain.html`（索引 + EXPLAIN）已出并完成；阶段 1 结束，转入阶段 1.5 冲刺（见上）。
- 环境事实更新（2026-12-22）：Docker Desktop 已装但**不会开机自启**（重启后 `docker compose ps` 报 npipe 找不到 → 要用户手动开 Docker Desktop 再 `docker compose up -d`）；WSL 是手动下 MSI 装的（`wsl --install` 因 api.github.com 返回 403 失败，直接下 `wsl.3.0.5.0.x64.msi` 成功）；`Docker Desktop` 未勾选 "Start when you sign in"。
- 第 8 课实测数字（在临时库 `repopal_check` 测得，用完已 drop，未污染用户库）：executemany 插 10 万行 0.65s；无索引 `WHERE name=?` 约 8.6–9.0ms、EXPLAIN `type=ALL rows=100000 key=NULL`；`ALTER TABLE ADD INDEX idx_name(name)` 0.25s；加索引后约 0.3ms、`type=ref rows=1 key=idx_name`；`LIKE '%99999'` → `type=index rows=100000`；主键查询 `type=const key=PRIMARY rows=1`。
- 用户当前后端注意事项：`app.py` 里有 4 条既有测试数据（id 2/3/4）；`uv run` 必须在 `projects/repopal` 目录下执行（用户曾在工作区根目录启动导致 `Could not import module "app"`）。
- 技术选型决定（2026-12-15）：换 MySQL 走 **Docker Desktop**（用户选推荐项 A），已写入 lesson 0007：`compose.yaml` 用 `mysql:8.4`、root 密码 `root123`、库 `repopal`、卷 `repopal-mysql-data`；驱动用 `uv add pymysql cryptography`；新版 app.py 已 py_compile 校验语法（本机无 Docker，未做运行时验证，排错表按常见报错写）。
- 环境现状更新：`web/index.html` 已建（第 6 课动手），`app.py` 的 CORS 中间件在文件顶部 `app = FastAPI()` 之后，`allow_origins=["http://127.0.0.1:5500"]`（用户原先多写结尾斜杠导致 CORS 不生效，已修）。
- 第 6 课前已实测的 CORS 事实（写课依据，临时服务已清理）：未加中间件时 `curl -H "Origin: ..."` 返回 200 + 完整 body 但**无** `access-control-allow-origin`；加 `CORSMiddleware(allow_origins=["http://127.0.0.1:5500"])` 后该头出现，OPTIONS 预检返回 200 + `allow-methods`/`allow-headers`/`max-age: 600`；用 `http://localhost:5500` 作 Origin 时**仍无**该头（localhost 与 127.0.0.1 是两个源），已写进课程排错表。
- 又一个环境坑实录：在 Git Bash 里 `python - <<EOF` 也会命中商店空壳，必须用 `py`；这一坑已在 lesson 0003 讲过，写脚本时自己也要守这条。
- 用户代码现状（`projects/repopal/app.py`）：SQLite 增删查已通；`delete_item` 未判断 `rowcount`，删不存在的 id 也返回 `deleted:true`（第 5 课修正点）；有一处 5 空格缩进。
- 环境缺件（2026-11-25 实测）：**无 Docker、无 MySQL**（`docker`/`mysql` 命令都不存在，`C:\Program Files\MySQL` 不存在）。→ 阶段 1 顺序微调为：先「前端页面调通 + CORS」（零安装，第 6 课），再单独一课上 MySQL 安装与迁移（第 7 课）；MySQL 装法需先和用户确认：Docker Desktop（阶段 5 也要用，一举两得）还是官方 Windows 安装包。
- 节奏观察：第 4 课到第 5 课间隔 9 天（11/16 → 11/25），验证了"忙档是常态"的判断；课设计要继续保持可中断、单课独立。
- 已实测第 4 课代码可用（临时目录验证后已清理）：`POST /items` → `{"id":1,...}`；重启进程后库里数据仍在；少传字段返回 422。注意两个真实坑已写进课里——`DB="repopal.db"` 是相对路径（跟启动目录走）、Windows 终端用 curl 传中文 body 会 400（改用 `--data-binary @body.json`）。
- 仓库现状（供后续课用）：`my-learning` 是一个 git 仓库，`projects/repopal/__pycache__/*.pyc` 曾被提交，已在第 4 课教 `.gitignore` + `git rm -r --cached` 清理。

## 归档：旧主线（2026-09-29 → 2026-11-16，停止推进）
- 主线曾从「前端工作沟通表达」切换到「前端横向知识：构建 · 后端 · 网络运维」（2026-09-29），沟通课内容归档在 `archive/frontend-communication/`。
- 切换动机：用户作为前端开发，对"前端构建与发布、后端基础、网络与运维"存在知识盲点，导致和后台联调/协作时卡壳、效率低。三个盲点全选（构建与发布、后端基础、网络与运维），课程定位选"先沟通、再动手"——先用横向知识与心智模型扫盲，遇到必须动手的点再补实操。
- 母框架（对应沟通课的金字塔原理）：**端到端全链路地图**——一次请求从浏览器到数据库/缓存、一段前端代码从源码到线上。它是后续所有沟通的"锚点"：任何一次联调/排查，先定位"问题出在哪一段"，再谈为什么。
- 课程路线（三模块 + 综合）：
  - 模块 A 构建与发布：构建/打包是什么（dev vs prod）→ 环境与配置 → CI/CD 与发布流程
  - 模块 B 后端基础：HTTP 与接口 → 鉴权 → 数据库与缓存
  - 模块 C 网络与运维：域名/DNS/CDN/HTTPS/CORS → 日志与监控
  - 综合实战：一次线上故障排查
- 进度：第 1 课（端到端全链路地图）、第 2 课（构建/打包是什么）已完成。
- 真实样本（第 2 课实战，2026-10-12，用户项目 `d:/projects/bk-vision/frontend/web`），贯穿后续课：
  - 根 `package.json` 的 `dev`/`build` 只是 `pnpm --filter bk-vision dev|build` 转发；真正执行在 `packages/platform`（name=bk-vision）：`dev` = `bk-cli-service dev`，`build` = `node scripts/generate-bv-runtime-integrity.mjs && bk-cli-service build`，由 `bk.config.js` + `.bk.*.env` 驱动。
  - `predev`（`pull-ai-config.sh`/`sync-ai-config.sh`）同步的是 **AI 编码助手配置**（`.ai/`、`AGENTS.md`、`.cursor`/`.codebuddy`），与产品 AI 功能无关，易被名字误导。
  - 产品 AI 门控：`index.html` 用 EJS 模板 `<%= process.env.BK_AIDEV %>` 在**构建时**注入 `window.BK_AIDEV` / `window.BK_AI_DASH_ENABLED`（产物里是字符串，非空即开启；见 `docs/ai-dashboard/feature-gates.md`）。
  - 本地开、prod 不开的原因：`.bk.local.env`（被 gitignore，本地）写 `BK_AIDEV="true"`；`.bk.production.env`（仓库内）写 `BK_AIDEV='{{BK_AIDEV}}'` 占位符，真实值由蓝鲸 PaaS 部署时注入，未配置则落空 → prod 产物里为空 → AI 入口隐藏。要在 prod 开启需在 PaaS 应用环境变量配置后**重新构建部署**，改运行时变量无效。
- 沟通课的真实样本「合作方 UI 规范差异」的底层是"技术栈代差"（Vue3 vs Vue2），要点是"决策支持型表达"。该课题暂未展开，若日后回归沟通主线可作为候选。
