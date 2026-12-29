# POST /login、GET /me
from fastapi import APIRouter,HTTPException,Depends
from pydantic import BaseModel, Field
from db import get_conn
from deps import get_current_user
from datetime import datetime  # 生成 token 的 created_at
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
            cur.execute("INSERT INTO tokens (token, user_id, created_at) VALUES (%s, %s, %s)", (token, row["id"], datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            conn.commit()  # 必须 commit：否则 token 没落库（回滚），下次带它来还是 401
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