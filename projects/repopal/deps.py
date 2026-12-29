# bearer = HTTPBearer(auto_error=False)、get_current_user
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from fastapi import Depends, HTTPException
from db import get_conn  # 顶层模块绝对导入（启动命令是 uvicorn app:app，不是包）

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