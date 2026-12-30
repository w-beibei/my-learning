# RepoPal 管理后台

1. 启动数据库：打开 Docker Desktop，在 `projects/repopal` 目录执行 `docker compose up -d`
2. 启动后端：在 `projects/repopal` 目录执行 `uv run uvicorn app:app --port 8000`
3. 启动前端：在 `projects/repopal/admin` 目录执行 `pnpm install && pnpm dev`
4. 打开页面：浏览器访问 `http://localhost:5173/login`
5. 测试账号：用户名 `admin`，密码 `admin123`
