# 入口：建 app、CORS、日志中间件、include_router、启动时 init_db()
# 启动命令是 `uv run uvicorn app:app`，app.py 被当成顶层模块导入（不是包），
# 所以项目内互相导入一律用绝对导入（from routers import ...），不能用相对导入（from .routers ...）
from routers import auth, items
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from db import init_db

app = FastAPI()

# include_router：把各路由文件里 APIRouter 登记的路由挂到主 app 上。
# auth.router 里是 POST /login、GET /me；items.router 里是 6 个 /items 接口。
# 路由文件本身不建 app，只建 router；主 app 只负责组装——这样入口文件才会这么薄。
# 注意：这里挂载时不加 prefix，所以路径和拆分前保持完全一致（/login、/items）。
app.include_router(auth.router)
app.include_router(items.router)

# ===== CORS 中间件 =====
# CORS（跨源资源共享）：浏览器的同源策略规定，页面的源（协议+域名+端口）和请求的源不一致时，
# 默认不允许 JS 读取响应。比如本项目 Day 1-2 的练习页在 http://127.0.0.1:5500，
# 它用 fetch 调 http://127.0.0.1:8000 就是跨源请求，必须由后端在响应里带上
# Access-Control-Allow-Origin 头，浏览器才放行（复杂请求还会先发一个 OPTIONS 预检）。
# 这个中间件就是给每个响应统一补上这些头，并处理 OPTIONS 预检。
# 注意：Day 4 起前端 admin 走 Vite 代理访问 /api，浏览器只请求 5173 同源地址，
# 开发期不会触发 CORS；但 5500 的旧页面联调仍需保留这段配置。
# allow_origins 必须和页面地址逐字符一致：写 http://127.0.0.1:5500 时，
# 页面开在 http://localhost:5500 也不匹配（localhost 与 127.0.0.1 是两个源）。
app.add_middleware(
    CORSMiddleware,                           # 给每个响应统一补上这些头，并处理预检
    allow_origins=["http://127.0.0.1:5500"],  # 允许跨源的页面源；结尾不能带斜杠
    allow_methods=["*"],                      # 允许的 HTTP 方法，* = 不限
    allow_headers=["*"],                      # 允许前端携带的请求头，* = 不限（含 Authorization）
)

# ===== 请求日志中间件 =====
# 中间件（middleware）：包在"路由 + 依赖 + 业务函数"外面的一层代码，
# 每个 HTTP 请求进来都先经过它，再进入后面的路由处理，最后回到它这里拿到响应。
# 用 @app.middleware("http") 注册一个 HTTP 中间件，函数签名固定是 (request, call_next)：
#   request   → 当前请求对象，能读 .method（GET/POST）、.url.path（路径）等
#   call_next → 把请求继续往下传，等路由函数（含鉴权、校验）处理完返回 response；
#               它内部是异步的，所以函数必须写成 async def，并用 await 调用
# 这里只做一件事：在请求前后掐表，打印一行 "方法 路径 状态码 耗时ms"。
# 因为它在路由外层，所以 401/404/422 这些被框架或依赖提前拦下的请求也会被记录。
@app.middleware("http")
async def log_request(request, call_next):
    start = time.perf_counter()                  # 开始时间：perf_counter 专用于测时间间隔，精度比 datetime.now 高
    response = await call_next(request)          # 放行请求，等后面的路由/依赖/业务函数都跑完拿到响应
    elapsed_ms = (time.perf_counter() - start) * 1000  # 耗时：秒差 × 1000 转成毫秒
    print(f"{request.method} {request.url.path} {response.status_code} {elapsed_ms:.1f}ms")  # 终端打印一行日志，如 POST /login 200 23.4ms
    return response                              # 响应原样返回给客户端；中间件只观察，不改响应内容


# 启动时初始化数据库：建表（items / users / tokens）+ seed admin。
# 放在模块顶层：uvicorn 加载 app.py 时执行一次；不要在 db.py 里也调用，否则执行两遍。
init_db()