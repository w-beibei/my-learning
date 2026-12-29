# GET /items、POST /items、PUT /items/{id}、GET /items/{id}、GET /items/search、DELETE /items/{id}
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, ConfigDict, Field
from db import get_conn
from deps import get_current_user
from datetime import datetime
from typing import Annotated


router = APIRouter()

class ItemIn(BaseModel):
    # 校验前先去掉首尾空格：这样 "   "（三个空格）会被剪成 ""，再被 min_length=1 拦下。
    # 不写这行的话 "   " 长度是 3，能通过 min_length —— 库里就会出现一条"空白名字"
    model_config = ConfigDict(str_strip_whitespace=True)

    # 后端的硬约束：1~50 个字符。前端 trim 只是防手滑，绕过页面照样能发请求，
    # 所以"名字不能空、不能太长"这条规则必须写在这里
    name: str = Field(min_length=1, max_length=50)

    # 是否完成：不传默认 False（新建时默认未完成）；入库后 MySQL 里存的是 0/1
    done: bool = False

@router.post("/items")  # [站3] 把函数登记进路由表（装饰器在这一行执行，不是调用函数）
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


@router.get("/items")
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

@router.put("/items/{id}")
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

@router.get("/items/search")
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

@router.get("/items/{id}")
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


@router.delete("/items/{id}")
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