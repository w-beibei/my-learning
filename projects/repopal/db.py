# DB_CONFIG、get_conn、init_db（含 items / users / tokens 建表 + admin seed）
# 该文件只负责"跟 MySQL 打交道"，不要 import fastapi
import pymysql
import secrets   # token_hex 生成盐 / token_urlsafe 生成登录 token
import hashlib   # 密码加盐 hash：pbkdf2_hmac
from datetime import datetime  # seed 插入 admin 时用的 created_at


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
            # expires_at 是过期时间；CREATE TABLE IF NOT EXISTS 不会给已有旧表加列，
            # 旧库需要人工迁移 ALTER TABLE（本次已迁移并回填），新库由这里的建表语句直接带上
            cur.execute("CREATE TABLE IF NOT EXISTS tokens (token VARCHAR(128) PRIMARY KEY, user_id INT NOT NULL, created_at DATETIME NOT NULL, expires_at DATETIME NOT NULL)")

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


# 注意：这里不要在模块顶层调用 init_db()。
# 入口 app.py 已经负责启动时调用；db.py 只被 import 时不应偷偷连库建表，
# 否则一次启动会执行两遍 init_db()。