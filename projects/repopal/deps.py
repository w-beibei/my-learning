# bearer = HTTPBearer(auto_error=False)、get_current_user
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from fastapi import Depends, HTTPException
from db import get_conn  # 顶层模块绝对导入（启动命令是 uvicorn app:app，不是包）
from datetime import datetime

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
            # 查 tokens 表按 token 找到 user_id，再 JOIN users 拿 id、username；
            # 同时取出 t.expires_at 用于过期校验（故意不查 password_hash）
            cur.execute(
                "SELECT u.id, u.username, t.expires_at FROM tokens t JOIN users u ON u.id = t.user_id WHERE t.token = %s",
                (credentials.credentials,),
            )
            row = cur.fetchone()
        # 三种失效情况统一 401：
        # 1) row 为 None：token 不存在（伪造、已注销或已被清理）
        # 2) expires_at 为 None：旧表迁移时留下的空值，按失效处理，避免拿 None 比较报 500
        # 3) expires_at <= 当前时间：token 已过期
        # 说明：写入和比较都使用 Python 本地时间 datetime.now()，不要混用 MySQL NOW()（容器时区可能不同）。
        # PyMySQL 的 DATETIME 列读出来是 datetime 对象，可以直接比较；用 <= 表示到点即失效。
        if row is None or row["expires_at"] is None or row["expires_at"] <= datetime.now():
            raise HTTPException(status_code=401, detail="登录已失效，请重新登录")
        # 只返回接口需要的用户字段；不要把 expires_at 一起返回，否则 /me 会原样多吐一个字段
        # 返回给路由函数：/me 直接 return user，其他接口用它触发鉴权即可
        return {"id": row["id"], "username": row["username"]}
    finally:
        conn.close()