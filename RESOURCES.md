# 前端横向知识 Resources —— 构建 / 后端 / 网络运维

## Knowledge（一手/权威出处）

### 心智模型与 Web 基础
- [MDN: How the web works](https://developer.mozilla.org/zh-CN/docs/Learn/Getting_started_with_the_web/How_the_Web_works)
  端到端心智模型：浏览器 → DNS → 服务器 → 响应 → 渲染。Use for：第 1 课全链路地图的总纲。
- [MDN: What is a web server?](https://developer.mozilla.org/zh-CN/docs/Learn/Common_questions/Web_mechanics/What_is_a_web_server)
  静态/动态服务器、网关（gateway/proxy）边界。Use for：区分"谁在哪一段"。
- [MDN: How the Internet works（域名、DNS、HTTP 等合集）](https://developer.mozilla.org/zh-CN/docs/Learn/Common_questions/Web_mechanics)

### 前端构建与发布
- [MDN: 前端工具链](https://developer.mozilla.org/zh-CN/docs/Learn/Tools_and_testing/Understanding_client-side_tools/Overview)
  现代前端工具链全景：打包器、转译器、依赖管理。Use for：模块 A"构建是什么"。
- [Vite 官方文档](https://cn.vitejs.dev/guide/why.html)
  开发服务器 vs 构建（`vite build`）、依赖预构建、HMR。Use for：dev/prod 差异、打包产物。
- [Webpack 官方文档](https://webpack.js.org/concepts/)
  entry/output/loader/plugin/代码分割。Use for：理解打包器的通用概念。
- [MDN: 资源加载（defer/async、缓存、预加载）](https://developer.mozilla.org/zh-CN/docs/Learn/HTML/Howto/Use_data_attributes)

### 后端基础
- [MDN: HTTP 概览](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Overview)
  请求/响应、方法、状态码、幂等性。Use for：模块 B"HTTP 与接口"。
- [MDN: HTTP 状态码](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Status)
  2xx/3xx/4xx/5xx 含义速查。Use for：联调时看懂对方说的状态码。
- [MDN: HTTP 鉴权](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Authentication)
- [jwt.io](https://jwt.io/)
  JWT 结构（header.payload.signature）可视化。Use for：鉴权课 Token/JWT。
- [MDN: HTTP Cookie](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Cookies)
  Cookie/Session 登录态机制。Use for：鉴权课"为什么前端要带 token/cookie"。
- [MDN: HTTP 缓存](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Caching)
  强缓存/协商缓存、Cache-Control/ETag。Use for：缓存"改了不生效"与数据一致性问题。

### 网络与运维
- [MDN: DNS](https://developer.mozilla.org/zh-CN/docs/Learn/Common_questions/Web_mechanics/What_is_a_DNS)
  域名解析流程。Use for：模块 C"域名/DNS"。
- [MDN: CORS（跨源资源共享）](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/CORS)
  跨域机制、预检请求、Access-Control-* 头。Use for：前端最常碰到的"跨域"盲点。
- [MDN: HTTPS 与 TLS](https://developer.mozilla.org/zh-CN/docs/Web/Security/Transport_Layer_Security)
  证书、加密、为什么浏览器要求 HTTPS。
- [Google Web Fundamentals: CDN](https://web.dev/articles/content-delivery-networks)
  CDN 原理与静态资源加速。Use for：静态资源上 CDN。
- [MDN: HTTP 条件请求与日志/监控相关（DevTools Network）](https://developer.mozilla.org/zh-CN/docs/Tools/Network_Monitor)

## Wisdom（社区/实践）
- [r/ExperiencedDevs](https://www.reddit.com/r/ExperiencedDevs/)
  跨前后端协作、线上排查、发布流程的真实经验请教。
- 尚未确认用户是否愿意加入社区——下次课程前询问，若不愿加入则记录并停止推荐。

## Knowledge：Python 语法（阶段 1.5 五天冲刺用）

- [Python 官方教程（中文）](https://docs.python.org/zh-cn/3/tutorial/)
  类型、数据结构、控制流、函数、类、异常、模块与包。Use for：冲刺每天 A 块（语法热身）的唯一权威速查。
- [Python 内置类型（中文）](https://docs.python.org/zh-cn/3/library/stdtypes.html)
  `str` / `list` / `dict` / `tuple` 的常用方法与真假值判断。Use for：Day 1–2 语法练习。
- [Python `with` 语句上下文管理器（中文）](https://docs.python.org/zh-cn/3/reference/compound_stmts.html#the-with-statement)
  `with ... as ...` 语义与 `__enter__/__exit__`。Use for：Day 2 读懂 `with conn.cursor() as cur:`。
- [Pydantic 文档](https://docs.pydantic.dev/)
  `BaseModel`、`Field`、`ConfigDict`（`str_strip_whitespace`）。Use for：Day 3「校验与类」。
- [FastAPI 中文文档](https://fastapi.tiangolo.com/zh/)（已在上面列过，复用）
  Use for：Day 3–4 路由注册、请求体校验、`APIRouter` 拆分的对照参考。

## Knowledge：后端 + Agent（新主线，2026-11-16 起）

- [FastAPI 中文文档](https://fastapi.tiangolo.com/zh/)
  请求处理、路径/查询参数、请求体校验、自动 API 文档（/docs）。Use for：阶段 0–1 写接口的唯一参考。
- [MDN: HTTP 概览](https://developer.mozilla.org/zh-CN/docs/Web/HTTP/Overview)（已在上面列过，复用）
- [SQLite 官方 SQL 语法](https://www.sqlite.org/lang.html)
  建表、INSERT/SELECT/UPDATE/DELETE。Use for：阶段 1 存数据。
- [MDN: 服务器发送事件（SSE）](https://developer.mozilla.org/zh-CN/docs/Web/API/Server-sent_events/Using_server-sent_events)
  流式输出的浏览器侧机制。Use for：阶段 2 让回答一个字一个字出现。
- [OpenAI: Function calling 指南](https://platform.openai.com/docs/guides/function-calling)
  工具调用协议（模型如何"申请"执行函数）。Use for：阶段 4 Agent 循环。
- [Docker: Get started](https://docs.docker.com/get-started/)
  镜像/容器/端口映射。Use for：阶段 5 打包上线。
- [Nginx: 反向代理入门](https://nginx.org/en/docs/beginners_guide.html)
  把 80/443 转给你的后端进程。Use for：阶段 5 配域名与 HTTPS。

## Wisdom：社区（新主线）
- [r/learnpython](https://www.reddit.com/r/learnpython/) 零基础术语与报错求助，回复质量稳定。
- [GitHub Discussions: fastapi](https://github.com/fastapi/fastapi/discussions) 框架级问题。
- 尚未确认用户是否愿意加入社区——阶段 1 结束后再问一次。

## Gaps
- 缺少一份"前端高频联调盲点 → 对应问题清单"（如：接口 502 问网关、数据不对问缓存、线上不生效问发布）。计划积累 2–3 课后自产一份 reference。
- 缺少用户真实工作里的联调样本（一次真实的接口对接、一次线上排查记录）：已获得第一个真实样本——bk-vision 的"本地开 AI、prod 不开"环境变量案例（见 `NOTES.md`），用于贯穿构建/环境课程。继续积累接口对接、线上排查类样本。
- 新主线缺：可用的模型 API 渠道。已确认用户**暂无 Key**，对策：阶段 2 先用本地假模型打通流式链路，不阻塞；真要用真模型时再选一个国内有免费额度/低价的 OpenAI 兼容端点（选型前先核实当期额度政策，不要凭印象承诺免费）。
- 新主线缺：部署目标（有没有云服务器/能否买/是否接受用免费容器平台），阶段 5 前确认。

## 招聘市场证据（JD 抽样，2026-11-16）

用于校准"该学什么"，不作为教程使用。抽样结论：传统后端岗几乎全部要求 Java + Spring Cloud + MySQL + Redis + MQ + Docker/K8s；AI 应用/Agent 岗几乎全部要求 Python + FastAPI/Flask + RAG + LangChain/LangGraph + MCP/Function Calling + 向量库 + MySQL/Redis + Git/Docker/Linux。

- [BOSS直聘：后端工程师（厦门）](https://www.zhipin.com/job_detail/41bebb2297c7c5d10nZ809i4GVdQ.html)
  Java + SpringBoot/Cloud + MySQL + Redis + Docker/Jenkins/K8s。Use for：确认"传统后端岗"的门槛构成。
- [BOSS直聘：Java 后端工程师（武汉）](https://m.zhipin.com/job_detail/c576f812acea0e4a0nZy39y0GFpU.html)
  MySQL/PostgreSQL + Redis 分布式锁 + Kafka/RocketMQ + Docker/K8s。Use for：消息队列与缓存在 JD 中的具体用法描述。
- [智联招聘：后端工程师 JD（广州，AI 业务）](https://www.zhaopin.com/jobdetail/CCL1513621840J40869474505.htm)
  Python/Java/Go 至少两种 + MySQL/Redis + 云服务 + AI 业务后端。Use for：证明"AI 业务后端"允许 Python 为主导语言。
- [猎聘：AI Agent 工程师](https://www.liepin.com/job/1984814855.shtml)
  Python 进阶（asyncio/类型提示/装饰器）+ FastAPI/Django/Flask + LangGraph/AutoGen/CrewAI/Dify。Use for：阶段 4 选 LangGraph 的依据。
- [全职招聘网：Agent 开发工程师](https://m1.quanzhi.com/job/detail/6a0e4c8da35f11329357bbaa)
  LangChain/LangGraph + RAG（GraphRAG/向量检索/图谱）+ MCP + 向量库/图数据库 + Prompt/Context Engineering。Use for：阶段 3–4 的能力清单。
- [厦门人才网：AI Agent 开发工程师](https://www.xmrc.com.cn/Recruit/RecruitInfo/4ee079a9cb3e41549ba89afd92061023)
  RAG 全链路（解析/切分/向量化/检索/重排/溯源）+ Function Calling + MCP + 评估与监控。Use for：阶段 3 的过关标准与阶段 4 的可观测要求。
