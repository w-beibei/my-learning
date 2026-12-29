// Vite 配置：构建工具 + 开发服务器（pnpm dev 起在 5173）
import vue from '@vitejs/plugin-vue'   // 让 Vite 能识别并编译 .vue 单文件组件
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  devtools: {
    // Remove this `apply` property to enable devtools for build as well
    apply: 'serve',
  },
  plugins: [vue()],
  server: {
    // 开发期代理：浏览器请求 /api/xxx（同源 5173）→ Vite 服务器端转发到后端 8000 的 /xxx。
    // 浏览器看到的始终是同源请求，所以不触发 CORS 预检；改这里后必须重启 pnpm dev 才生效。
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',   // 后端 uvicorn 地址
        // rewrite：后端路由是 POST /login 而不是 POST /api/login，转发前把开头的 /api 去掉
        rewrite: (p) => p.replace(/^\/api/, ''),
      },
    },
  },
})
