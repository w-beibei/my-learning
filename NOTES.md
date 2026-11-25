# NOTES

## 用户偏好
- 每次课 10–15 分钟：碎片时间，短课 + 少量练习。不要一次塞多个概念。
- 目标是"能用在工作里"，不是学术研究。例子要贴近前端真实工作场景。
- 语言：中文讲解；术语保留英文原名（如 bundle、reverse proxy、CORS、JWT），便于对照官方文档。
- 不要概念轰炸：新概念必须先讲"它解决什么麻烦"，再给名字；一次课只引入一个新概念。
- 每课必须有可见结果（能跑 / 能点 / 能返回），纯理论课直接判为设计失败。
- 用户是零基础，需要明确告知"这条命令在哪敲、敲完应该看到什么"。

## 工作笔记
- **当前主线（2026-11-16 起）**：从零补后端 + Agent，围绕单一项目 RepoPal（代码库问答助手）分 6 阶段生长。完整路线、过关标准、时间表见 **`CURRICULUM.md`**；改动动机见 `learning-records/0003-switch-to-fullstack-agent-practice.md`；新使命见 `MISSION.md`。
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
- 进度：lesson `0003-first-backend-process.html`（阶段 0 第 1 课）已完成——用户跑通 `/hello` + `/health`，实测 `{"ok":"true"}`（字符串，不是布尔）。lesson `0004-data-survives-restart.html`（阶段 1 第 1 课，SQLite 持久化）已出，待用户完成重启验证与 DELETE 小挑战。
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
