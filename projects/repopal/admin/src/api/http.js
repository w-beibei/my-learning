// axios 统一封装：所有接口请求都通过这里，token 在这里加、错误在这里统一翻译、401 在这里统一处理
import axios from 'axios'

// 必须导出 create 出来的实例并统一用它，而不是挂到全局 axios 上：
// 否则页面 import 的 axios 没有 baseURL/拦截器，请求会直接打到当前源（5173）而不是 /api。
// baseURL: '/api' → 请求发到 http://localhost:5173/api/xxx，再由 Vite 代理去掉 /api 转给 8000。
// timeout: 请求超过 10 秒没响应就报错，避免页面一直转圈。
const http = axios.create({
  baseURL: '/api',
  timeout: 10000,
})

// 请求拦截器：每个请求发出前自动执行。
// 从 localStorage 读上次登录保存的 token，有就塞进 Authorization: Bearer <token>，
// 对应后端 HTTPBearer 的取值方式；没有 token 就不加，交给后端返回 401。
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截器：成功分支直接返回后端 JSON（http.post 拿到的就是业务数据本身，不用再 .data）；
// 失败分支把后端 detail 统一转成可读文字并放进 error.message，页面只需 catch 后展示 err.message。
// detail 两种形态：字符串（如 401 "用户名或密码错误"）直接用；
// 数组（422 校验错误，如 [{msg: "..."}]）取每条 msg 拼起来。
http.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 用可选链兜底：后端没开/断网时 error.response 是 undefined，直接读 .data 会再抛异常
    const status = error.response?.status
    const detail = error.response?.data?.detail
    if (Array.isArray(detail)) {
      error.message = detail.map((item) => item.msg).join('；')
    } else if (typeof detail === 'string' && detail) {
      error.message = detail
    }
    // 401 说明 token 失效/未登录：清掉本地登录态并整页跳回 /login。
    // 但登录页自己输错密码也是 401，这时候只把错误文案交给页面显示，
    // 不能刷新/跳转（否则页面被重载，ElMessage 提示直接被吞掉）。
    if (status === 401 && window.location.pathname !== '/login') {
      localStorage.removeItem('token')
      localStorage.removeItem('username')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export default http
