from datetime import datetime,timedelta

import pymysql

DB_CONFIG = {
    "host": "127.0.0.1",
    "port": 3306,
    "user": "root",
    "password": "root123",
    "database": "repopal",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.DictCursor,
}

N=100_000

conn = pymysql.connect(**DB_CONFIG)
try:
    base = datetime(2026, 1, 1,0,0,0)
    # 先在 Python 里把 10 万行都准备好，再一次性交给数据库
    rows = [
      (f"item-{i}", (base + timedelta(seconds=i)).strftime("%Y-%m-%d %H:%M:%S"))
        for i in range(1, N + 1)
    ]
    with conn.cursor() as cur:
      # executemany：一条语句批量插，比 for 循环里插一条就 commit 一次快几十倍
        cur.executemany(
            "INSERT INTO items (name, created_at) VALUES (%s, %s)", rows
        )
    conn.commit()
    print(f"inserted {N} rows")
finally:
    conn.close()