# 用户自述 Python 语法不熟，阶段 2 前插入 5 天「后端全流程 + 语法」冲刺

用户完成阶段 1（FastAPI + MySQL CRUD、索引 EXPLAIN，lesson 0003–0008）后明确表示：Python 基础语法很多不熟悉，希望在开始休产假前仅剩的 6 个工作日里用 5 天把后端全流程学一遍、顺带过一遍 Python 语法，因此暂缓阶段 2（接大模型 / SSE）。计划见 [[SPRINT.md]]：5 天（Day 1–5）+ 1 天缓冲（Day 6），每天 3 个 20–25 分钟原子块（语法 A / 流程 B / 动手 C），下一课编号从 0009 起。产假期间不排任务，回归第一课先做环境重启 + 冲刺复盘，再进阶段 2。

**Evidence**：用户原话"python基础语法要过一下，现在很多语法不熟悉""上班还有6天，上完就要休产假了，我希望用5天时间能把后端全流程学一遍"；阶段 1 的动手任务（含第 7、8 课）已完成，`projects/repopal/app.py` 已切到 MySQL 且功能跑通。

**Implications**：
- 接下来不推进阶段 2；语法讲解全部从用户自己的 `app.py` / `seed.py` 取材（类型注解、`with`、`try/except/finally`、解包、类与继承、装饰器、推导式、模块导入），不另开语法教材。
- 冲刺目标已由用户明确锁定：**5 天产出一个前后端通的简单后台管理系统**（纯学习后端练手，不部署）——后端在 RepoPal 上补登录鉴权（`users`/`tokens` 表 + `HTTPBearer` + `Depends`）、分页搜索、更新接口并分层；前端新建 `projects/repopal/admin/`，用用户指定的 **Vue 3 + Vite + Element Plus + axios + vue-router**。范围锁死为 3 张表 / 6 个接口 / 2 个页面，不做注册、RBAC、上传、部署、Redis/大模型。
- 冲刺结尾的可见产物是「能登录、能分页搜索、能 CRUD 的后台在浏览器里跑通」+ 两张 reference（后端全流程地图、Python 语法速查卡）+ 3 个写下来的待补问题，用来扛过产假空窗。
- 产假后第一课不直接进阶段 2：先环境回归（Docker Desktop、compose、uvicorn、`pnpm dev` 登录看到列表）+ 复盘 5 天冲刺，再继续。
