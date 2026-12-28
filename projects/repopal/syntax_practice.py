"""《python-syntax-from-app.html》配套语法练习（已完成版）。

运行：cd projects/repopal && uv run python syntax_practice.py
每题对应速查表的一节：注释是题目要点，代码是完成后的样子，打印结果方便对照。
"""

import asyncio
import hashlib
import secrets
from datetime import datetime

from pydantic import BaseModel, Field, ValidationError

# 1. 变量、基本类型、f-string、真假值
print("=== 1. 基本类型与 f-string ===")
name = "test-put-item"
limit = 20
done = True
nothing = None
print(type(limit).__name__, f"limit is {limit}, name is {name}")
keyword = "   ".strip()
print("空 keyword 为假:", not keyword)
print("nothing is None:", nothing is None)

# 2. 容器：list / dict / tuple
print("\n=== 2. list / dict / tuple ===")
items = [{"id": 1, "name": "a"}, {"id": 2, "name": "b"}]
print(items[0]["name"], len(items))
cfg = {"host": "127.0.0.1", "port": 3306}
print(cfg["port"], cfg.get("user", "root"))  # 取不到时给默认值
pair = ("__x__", "2026-12-25 10:00:00")
single = ("only",)  # 单元素元组必须带逗号
print(pair[0], single[0])

# 3. 控制流：if / for / in / range
print("\n=== 3. 控制流 ===")
page = 0
if page < 1:
    print("page 不合法:", page)
for item in items:
    print(f"{item['id']}. {item['name']}")
for k, v in items[0].items():
    print("dict 遍历:", k, v)
print("'name' 在 dict 里:", "name" in items[0])
print("range(1, 4):", list(range(1, 4)))

# 4. 函数、默认参数、类型注解、** 解包
print("\n=== 4. 函数与参数 ===")


def page_offset(page: int = 1, page_size: int = 10) -> int:
    return (page - 1) * page_size


print("page_offset(3, 20) =", page_offset(3, 20))  # 40


def connect_demo(host, port):
    print(f"connect -> {host}:{port}")


connect_demo(**cfg)  # ** 把字典摊成关键字参数

# 5. 推导式
print("\n=== 5. 推导式 ===")
names = [it["name"] for it in items]
squares = [i * i for i in range(1, 4)]
print("names:", names)
print("squares:", squares)

# 6. 异常：try / except / finally / raise
print("\n=== 6. 异常 ===")


def parse_page(value: str) -> int:
    if value == "abc":
        raise ValueError("page 必须是数字")
    return int(value)


for raw in ("2", "abc"):
    try:
        print("parse:", raw, "->", parse_page(raw))
    except ValueError as e:
        print("捕获到 ValueError:", e)
    finally:
        print("finally 一定执行:", raw)

# 7. with 上下文管理器
print("\n=== 7. with ===")


class DemoCursor:
    def __enter__(self):
        print("进入 with，拿到游标")
        return self

    def __exit__(self, exc_type, exc, tb):
        print("离开 with，自动关闭游标")
        return False  # 不吞异常


with DemoCursor() as cur:
    print("在这里执行 SQL")

# 8. 类与继承（Pydantic 模型）
print("\n=== 8. 类与 Pydantic 模型 ===")


class ItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=50)
    done: bool = False


item = ItemIn(name="demo")
print("校验通过:", item.name, item.done)
try:
    ItemIn(name="")
except ValidationError as e:
    print("校验失败类型:", type(e).__name__)

# 9. 装饰器：接收函数、返回函数
print("\n=== 9. 装饰器 ===")


def log_call(fn):
    def wrapper(*args, **kwargs):
        print(f"调用 {fn.__name__}，参数={args} {kwargs}")
        return fn(*args, **kwargs)

    return wrapper


@log_call
def add(a: int, b: int) -> int:
    return a + b


print("add(1, 2) =", add(1, 2))

# 10. 模块与导入、__main__
print("\n=== 10. 模块与 __main__ ===")
print("当前直接运行时 __name__ =", __name__)
print("datetime 模块:", datetime.__name__)

# 11. 标准库片段：时间、密码 hash、token
print("\n=== 11. 标准库 ===")
print("now:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
salt = secrets.token_hex(16)
pwd = "admin123"
h1 = hashlib.pbkdf2_hmac("sha256", pwd.encode(), salt.encode(), 100_000).hex()
h2 = hashlib.pbkdf2_hmac("sha256", pwd.encode(), salt.encode(), 100_000).hex()
print("同密码同盐两次 hash 一致:", h1 == h2, "长度:", len(h1))
print("随机 token 长度:", len(secrets.token_urlsafe(32)))

# 12. async / await
print("\n=== 12. async / await ===")


async def hello():
    await asyncio.sleep(0.1)
    return "ok"


print("async 结果:", asyncio.run(hello()))
