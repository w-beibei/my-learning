# POST /login、POST /logout、GET /me
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from db import get_conn
# 复用 deps.py 里的 bearer，不要在本文件再 new 一个 HTTPBearer：
# 同一个 bearer 实例保证鉴权依赖与 logout 解析的是同一套规则，也避免 OpenAPI 出现重复安全方案
from deps import bearer, get_current_user
from datetime import datetime, timedelta  # datetime 生成时间；timedelta 计算 24 小时有效期
import hashlib   # 密码加盐 hash：pbkdf2_hmac
import hmac      # compare_digest：常量时间比较，防时序攻击
from typing import Annotated
import secrets   # token_hex 生成盐 / token_urlsafe 生成登录 token


# APIRouter() 相当于一个"小号的 app"，只登记路由
router = APIRouter()


class LoginIn(BaseModel):
    # 登录请求体：前端传 JSON {"username": "...", "password": "..."}
    # 注意不要加 str_strip_whitespace，密码首尾空格不应被自动改掉
    username: str = Field(min_length=1, max_length=50)
    password: str = Field(min_length=1, max_length=100)


# 登录接口（不挂鉴权依赖：登录本身不需要 token）
@router.post("/login")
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
            # 只取一次 now：created_at、expires_at、过期清理都以它为基准，
            # 避免多次 datetime.now() 跨秒导致 TTL 变成 86399 秒，或与清理边界不一致
            now = datetime.now()
            now_str = now.strftime("%Y-%m-%d %H:%M:%S")
            # token 有效期 24 小时，MySQL DATETIME 用同样格式写入
            expires_str = (now + timedelta(hours=24)).strftime("%Y-%m-%d %H:%M:%S")
            # 登录时顺便清理已过期 token，防止 tokens 表只增不减；
            # 只删已过期的记录，不影响该用户其他未过期的设备 token。
            # 不使用 MySQL NOW()：写入 expires_at 用的是 Python 本地时间，两边时钟要一致。
            cur.execute("DELETE FROM tokens WHERE expires_at <= %s", (now_str,))
            # 新增 token 记录：四列与四个参数按顺序一一对应
            cur.execute(
                "INSERT INTO tokens (token, user_id, created_at, expires_at) VALUES (%s, %s, %s, %s)",
                (token, row["id"], now_str, expires_str),
            )
            conn.commit()  # 必须 commit：否则 DELETE/INSERT 都没落库（回滚），下次带它来还是 401
            # 只返回 token 和 username；绝不返回 password_hash
            return {"token": token, "username": data.username}
    finally:
        conn.close()

@router.get("/me")
def me(user: Annotated[dict, Depends(get_current_user)]):
    # user: Annotated[dict, Depends(get_current_user)] 逐段拆开看：
    #   user                        → 路由函数里的局部变量名，函数体里直接用
    #   Annotated[类型, 元数据...]   → typing.Annotated：第一个参数是真实类型，后面的只是附加说明，不改变运行时类型
    #   dict                        → 说明 user 的值是一个 dict（就是 get_current_user 查出来的 {"id": ..., "username": ...}）
    #   Depends(get_current_user)   → 附加"依赖"说明：FastAPI 不会从 query/body/path 里找 user 参数，
    #                                  而是先调用 get_current_user()（注意传的是函数本身，没加括号），
    #                                  把它的返回值注入 user；若它抛 HTTPException(401)，请求到此结束，不会进函数体。
    return user


# 登出接口：由服务端删除当前 Bearer token，使旧 token 立即失效
# 两个依赖缺一不可：
#   - get_current_user：校验 token 存在且未过期，无效直接 401（不进入函数体）
#   - bearer：取出原始 token 字符串，用于 DELETE 对应行（不把 token 放进请求体）
# FastAPI 会在同一请求内缓存 bearer 的解析结果，不会重复读取请求头。
@router.post("/logout")
def logout(
    _user: Annotated[dict, Depends(get_current_user)],
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
):
    # get_current_user 已经拦截了缺失/格式错误的请求头；这里再判一次：
    # 1) 明确 credentials 不是 None，供后续读取 .credentials；
    # 2) 放在建立数据库连接之前，避免异常路径泄漏连接。
    if credentials is None:
        raise HTTPException(status_code=401, detail="请先登录")

    token = credentials.credentials  # 去掉 "Bearer " 前缀后的原始 token 字符串
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            # 只删除当前请求携带的这一行 token，不影响同一用户其他设备未过期的登录态；
            # 使用参数化查询（%s），不要把 token 拼进 SQL 字符串
            cur.execute("DELETE FROM tokens WHERE token = %s", (token,))
        # DELETE 是写操作，必须 commit 才真正生效；放在 try 内，发生异常时不会误提交
        conn.commit()
    finally:
        conn.close()  # 无论成功或异常都释放连接

    # 返回明确 JSON，方便前端/curl 确认结果；不返回 token 等敏感信息
    return {"message": "已退出登录"}