# 入口：建 app、CORS、日志中间件、include_router、启动时 init_db()

from datetime import datetime
from typing import Annotated

import pymysql
from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

import hashlib   # 密码加盐 hash：pbkdf2_hmac
import hmac      # compare_digest：常量时间比较，防时序攻击
import secrets   # token_hex 生成盐 / token_urlsafe 生成登录 token


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],  # 页面的源，逐字符匹配，结尾不能带斜杠
    allow_methods=["*"],
    allow_headers=["*"],
)

# 连接 MySQL 的参数。这几个值必须和 compose.yaml 对得上：
#   user / password 对应 MYSQL_ROOT_PASSWORD，database 对应 MYSQL_DATABASE
#   port 是 "Windows 这一侧的端口"，来自 ports: "3306:3306" 左边那个
DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "root123",
    "database": "repopal",
    "charset": "utf8mb4",                        # 支持中文和 emoji
    "cursorclass": pymysql.cursors.DictCursor,   # 查出来的行直接是字典，不用再 dict(row)
}


def get_conn():
    # 每次请求新建一个连接（学习阶段够用）。
    # 以后并发上来会改成"连接池"，但路由里的代码不用动。
    return pymysql.connect(**DB_CONFIG)


def init_db():
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # IF NOT EXISTS：表已存在也不报错，所以每次启动跑一遍是安全的
            # 注意 MySQL 方言：AUTO_INCREMENT（不是 AUTOINCREMENT）、
            # VARCHAR 必须给长度、时间用 DATETIME
            cur.execute("""
                CREATE TABLE IF NOT EXISTS items (
                    id INT PRIMARY KEY AUTO_INCREMENT,
                    name VARCHAR(255) NOT NULL,
                    created_at DATETIME NOT NULL,
                    done TINYINT(1) NOT NULL DEFAULT 0
                )
            """)
            # 用户表：username 唯一；password_hash 存 "盐$hash"，绝不存明文
            cur.execute("CREATE TABLE IF NOT EXISTS users (id INT PRIMARY KEY AUTO_INCREMENT, username VARCHAR(50) NOT NULL UNIQUE, password_hash VARCHAR(255) NOT NULL, created_at DATETIME NOT NULL)")
            # 登录态表：一次成功登录插一行；token 是随机字符串，user_id 指向 users.id
            cur.execute("CREATE TABLE IF NOT EXISTS tokens (token VARCHAR(128) PRIMARY KEY, user_id INT NOT NULL, created_at DATETIME NOT NULL)")

            # seed 管理员：先查 admin 在不在；已有就跳过，重启不会撞 UNIQUE
            cur.execute("SELECT id FROM users WHERE username = %s",("admin",))
            row = cur.fetchone() # 取上一条 SELECT 查询的第一行；None 表示库里还没有 admin
            if row is None:
                salt = secrets.token_hex(16)  # 随机盐（32 位 hex），每个账号独立
                h = hashlib.pbkdf2_hmac("sha256", b"admin123", salt.encode(), 100_000).hex()  # 密码+盐迭代 10 万次 → 64 位 hash，不可逆
                password_hash = f"{salt}${h}"  # 存成 "盐$hash"，登录时再拆开校验
                cur.execute("INSERT INTO users (username, password_hash, created_at) VALUES (%s, %s, %s)", ("admin", password_hash, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        # MySQL 不自动提交。建表语句本身会隐式提交，但显式写明，不依赖"潜规则"
        conn.commit()
    finally:
        conn.close()  # 放在 finally：无论成功还是异常，连接都会关掉


init_db()


class ItemIn(BaseModel):
    # 校验前先去掉首尾空格：这样 "   "（三个空格）会被剪成 ""，再被 min_length=1 拦下。
    # 不写这行的话 "   " 长度是 3，能通过 min_length —— 库里就会出现一条"空白名字"
    model_config = ConfigDict(str_strip_whitespace=True)

    # 后端的硬约束：1~50 个字符。前端 trim 只是防手滑，绕过页面照样能发请求，
    # 所以"名字不能空、不能太长"这条规则必须写在这里
    name: str = Field(min_length=1, max_length=50)

    # 是否完成：不传默认 False（新建时默认未完成）；入库后 MySQL 里存的是 0/1
    done: bool = False

# HTTPBearer：FastAPI 的安全方案对象，负责从请求头 Authorization: Bearer <token> 解析出 token。
# auto_error=False：缺头/格式不对时不自动报 403，而是给 None，让 get_current_user 自己返回 401。
bearer = HTTPBearer(auto_error=False)

# 该函数的作用是什么？
# 从请求头 Authorization: Bearer <token> 里取出 token，到 tokens 表校验并查出当前用户。
# 校验失败抛 401；成功返回 {"id": ..., "username": ...}，供受保护接口复用。
def get_current_user(
    # credentials 参数是什么意思？
    # FastAPI 的依赖注入：Depends(bearer) 会读取请求头并解析出 HTTPAuthorizationCredentials（含 .credentials 即 token），
    # 没带/格式不对时因 auto_error=False 得到 None。用 Annotated 把依赖写进类型标注，避免在默认值里调用 Depends。
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    # 没带 Authorization 头 / 不是 Bearer 格式：bearer 返回 None，这里手动 401（不是 403）
    if credentials is None:
        raise HTTPException(status_code=401, detail="请先登录")
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # credentials.credentials 就是 "Bearer " 后面那串 token
            # 查 tokens 表按 token 找到 user_id，再 JOIN users 拿 id、username（故意不查 password_hash）
            cur.execute(
                "SELECT u.id, u.username FROM tokens t JOIN users u ON u.id = t.user_id WHERE t.token = %s",
                (credentials.credentials,),
            )
            row = cur.fetchone()
        # 查不到 = token 不存在（伪造的或已删除）→ 401
        if row is None:
            raise HTTPException(status_code=401, detail="登录已失效，请重新登录")
        # 返回给路由函数：/me 直接 return user，其他接口用它触发鉴权即可
        return row
    finally:
        conn.close()


class LoginIn(BaseModel):
    # 登录请求体：前端传 JSON {"username": "...", "password": "..."}
    # 注意不要加 str_strip_whitespace，密码首尾空格不应被自动改掉
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=100)


# 登录接口（不挂鉴权依赖：登录本身不需要 token）
@app.post("/login")
def login(data: LoginIn):
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 按用户名查用户：查不到和密码错返回同一句 401，避免暴露"哪些用户名存在"
            cur.execute("SELECT id, password_hash FROM users WHERE username = %s", (data.username,))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=401, detail="用户名或密码错误")
            # seed 时存的是 f"{salt}${hash}"，拆出盐和保存的 hash
            password_hash = row["password_hash"]
            salt, saved_hash = password_hash.split("$", 1)
            # 用同一份盐对用户输入的密码重算，compare_digest 比较（常量时间，防时序攻击）
            calc = hashlib.pbkdf2_hmac("sha256", data.password.encode(), salt.encode(), 100_000).hex()
            if not hmac.compare_digest(calc, saved_hash):
                raise HTTPException(status_code=401, detail="用户名或密码错误")
            # 登录成功：生成随机 token 存进 tokens 表（token ↔ user_id）
            token = secrets.token_urlsafe(32)
            cur.execute("INSERT INTO tokens (token, user_id, created_at) VALUES (%s, %s, %s)", (token, row["id"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()  # 必须 commit：否则 token 没落库（回滚），下次带它来还是 401
            # 只返回 token 和 username；绝不返回 password_hash
            return {"token": token, "username": data.username}
    finally:
        conn.close()

@app.get("/me")
def me(user: Annotated[dict, Depends(get_current_user)]):
    # user: Annotated[dict, Depends(get_current_user)] 逐段拆开看：
    #   user                        → 路由函数里的局部变量名，函数体里直接用
    #   Annotated[类型, 元数据...]   → typing.Annotated：第一个参数是真实类型，后面的只是附加说明，不改变运行时类型
    #   dict                        → 说明 user 的值是一个 dict（就是 get_current_user 查出来的 {"id": ..., "username": ...}）
    #   Depends(get_current_user)   → 附加"依赖"说明：FastAPI 不会从 query/body/path 里找 user 参数，
    #                                  而是先调用 get_current_user()（注意传的是函数本身，没加括号），
    #                                  把它的返回值注入 user；若它抛 HTTPException(401)，请求到此结束，不会进函数体。
    return user


@app.post("/items")  # [站3] 把函数登记进路由表（装饰器在这一行执行，不是调用函数）
def create_item(item: ItemIn, user: Annotated[dict, Depends(get_current_user)]):  # 进函数前先鉴权（无效 token → 401）；[站5] 校验通过后，框架才会把 ItemIn 实例传进来
    conn = get_conn()  # [站6] 建一条 MySQL 连接（真正连到站 7 的 MySQL）
    try:  # [站6] try/finally 包住整块数据库操作：无论成功还是报错，最后都会走 finally
        with conn.cursor() as cur:  # [站6] 游标 = 发 SQL 的工具；with 结束自动关游标
            # %s 是 MySQL 驱动的占位符（SQLite 那边是 ?）。
            # 依旧用参数传值、不拼字符串 —— 防 SQL 注入
            cur.execute(
                "INSERT INTO items (name, done, created_at) VALUES (%s, %s, %s)",  # [站6] 把 SQL 交给驱动，占位符留给下一行参数填
                (item.name, item.done, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),  # [站6] 元组参数按顺序对应三个 %s
            )
            # 必须手动提交：忘了这一行，接口返回 200 但库里查不到
            # （连接关闭时未提交的事务会被回滚）
            conn.commit()  # [站6] 提交事务：让 INSERT 在站 7 的 MySQL 里真正生效
            return {"id": cur.lastrowid, "name": item.name, "done": item.done}  # [回程] 返回 dict（lastrowid：刚插入那条的自增 id）→ FastAPI 序列化成 JSON
    finally:  # [站6] 收尾：即使上面抛异常也会执行到这里
        conn.close()  # [站6] 关闭连接，把资源还给 MySQL


@app.get("/items")
def list_items(
    user: Annotated[dict, Depends(get_current_user)],  # 鉴权依赖：放在有默认值的参数之前，否则 Python 语法不允许
    page: int = 1,
    page_size: int = 10,
    keyword: str = "",
):
    # 先校验参数，再连数据库：参数都不合法，就没必要白建一次连接
    # （Windows 上建一次 MySQL 连接要二十多毫秒，比这次查询本身贵几十倍）
    # 用 422 而不是 400：框架自己的类型校验（?page=abc）返回的就是 422，
    # 统一成一个码，前端只需要认"422 = 参数不对"，不用记第二种
    if page < 1 or page_size < 1 or page_size > 100:
        raise HTTPException(status_code=422, detail="page and page_size must be greater than 0, page_size must be less than or equal to 100")

    # 只在 keyword 非空时才加 WHERE 条件；% 通配符放在参数值里，不拼进 SQL
    keyword = keyword.strip()
    where = ""
    params = []
    if keyword:
        where = "WHERE name LIKE %s"
        params.append(f"%{keyword}%")

    # 第 1 页跳过 0 条，第 2 页跳过 page_size 条……
    offset = (page - 1) * page_size
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 1) 总数：WHERE 和数据查询保持一致，否则 total 对不上
            # 注意：f-string 只拼了上面写死的 where 片段，用户输入都在 params 里
            cur.execute(f"SELECT COUNT(*) AS total FROM items {where}", params)
            # fetchone() 的类型提示是 tuple | None（不认识 DictCursor），这里实际是 dict；COUNT 一定有行
            total = cur.fetchone()["total"]  # type: ignore

            # 2) 当前页数据：按 id 倒序，LIMIT 取几条、OFFSET 跳过前面 offset 条
            cur.execute(
                f"SELECT id, name, done, created_at FROM items {where} ORDER BY id DESC LIMIT %s OFFSET %s",
                params + [page_size, offset],
            )
            items = cur.fetchall()  # DictCursor 下直接是 list[dict]
            return {"items": items, "total": total}
    finally:
        conn.close()

@app.put("/items/{id}")
def update_item(id: int, item: ItemIn, user: Annotated[dict, Depends(get_current_user)]):  # 鉴权依赖：无效 token 直接 401
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE items SET name = %s, done = %s WHERE id = %s",
                (item.name, item.done, id),
            )
            # 写操作：commit 后才真正生效。忘了它：同一连接里的 SELECT 看着正常，
            # 别的连接看不到，连接一关闭整条事务回滚。
            conn.commit()

            # 不能拿 cur.rowcount == 0 判 404：MySQL 的 UPDATE 返回的是"真正被改动的行数"，
            # 提交的值和库里一样时 rowcount 也是 0，会误判 404。
            # 更新后再查一次，查不到（None）才说明 id 不存在。
            cur.execute("SELECT id, name, done, created_at FROM items WHERE id = %s", (id,))
            row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail=f"item {id} not found")
        return row  # 返回更新后的行（done 从库里读回来是 0/1）
    finally:
        conn.close()

@app.get("/items/search")
def search_items(name: str, user: Annotated[dict, Depends(get_current_user)]):  # 鉴权依赖：无效 token 直接 401
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 按 name 精确查：参数用单元素元组传入（末尾逗号不能少）
            cur.execute("SELECT id, name, done, created_at FROM items WHERE name = %s LIMIT 20",
                (name,),)
            return cur.fetchall()
    finally:
        conn.close()

@app.get("/items/{id}")
def get_item(id: int, user: Annotated[dict, Depends(get_current_user)]):  # 鉴权依赖：无效 token 直接 401
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 路径参数 id 被框架转成 int；/items/abc 会在进函数前就被拦成 422
            cur.execute("SELECT id, name, done, created_at FROM items WHERE id = %s", (id,))
            row = cur.fetchone()  # 查不到时返回 None
        if row is None:
            raise HTTPException(status_code=404, detail=f"item {id} not found")
        return row
    finally:
        conn.close()


@app.delete("/items/{id}")
def delete_item(id: int, user: Annotated[dict, Depends(get_current_user)]):  # 鉴权依赖：无效 token 直接 401
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM items WHERE id = %s", (id,))
            conn.commit()           # DELETE 是写操作，提交后才真正生效
            changed = cur.rowcount  # 真正删掉了几行；0 行说明这个 id 不存在
        if changed == 0:
            raise HTTPException(status_code=404, detail=f"item {id} not found")
        return {"id": id, "deleted": True}  # 布尔 True → JSON true
    finally:
        conn.close()
