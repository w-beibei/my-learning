<!-- 登录组件：用户名/密码表单 → 调 POST /api/login → 存 token/username → 跳 /items -->
<template>
  <div class="login-page">
    <div class="login-card">
      <h1 class="login-title">RepoPal 管理后台</h1>
      <p class="login-subtitle">登录后管理你的事项</p>
      <!-- @submit.prevent 阻止表单默认的整页提交刷新；回车由输入框上的 keyup.enter 触发登录 -->
      <el-form class="login-form" label-width="70px" @submit.prevent>
        <el-form-item label="用户名" required>
          <el-input v-model="username" placeholder="请输入用户名" @keyup.enter="login"></el-input>
        </el-form-item>
        <el-form-item label="密码" required>
          <el-input type="password" show-password placeholder="请输入密码" v-model="password" @keyup.enter="login"></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="login">登录</el-button>
        </el-form-item>
      </el-form>
    </div>
  </div>
</template>

<script setup>
// 组合式 API 里 ref / useRouter / ElMessage / http 都必须显式导入（没有自动注入）；
// 且 login 里用了 await，函数必须声明成 async，否则编译直接报错、整个页面加载失败。
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '../api/http'

const router = useRouter()
// ref('') 创建响应式变量：模板里的 v-model 双向绑定它们，值变了页面会自动更新
const username = ref('')
const password = ref('')
// loading 控制登录按钮转圈并防止重复点击（请求期间按钮 loading，结束后 finally 里复位）
const loading = ref(false)

// 注意写成 const login = async () => {}（箭头函数）而不是 function 声明也可以；
// 关键是函数内用了 await，必须加 async。
const login = async () => {
  // 前置校验：空用户名/空密码不发请求，直接提示（后端也有校验，这里是省一次网络往返）
  if (!username.value.trim()) {
    ElMessage.warning('用户名不能为空')
    return
  }
  if (!password.value.trim()) {
    ElMessage.warning('密码不能为空')
    return
  }
  loading.value = true
  try {
    // 走 http.js 封装的实例：自动带 /api 前缀，经 Vite 代理转到后端 POST /login。
    // 成功时响应拦截器已经剥了一层，拿到的 data 就直接是 {token, username}。
    const data = await http.post('/login', { username: username.value, password: password.value })
    // 登录成功：把 token 和用户名存进 localStorage（刷新页面仍在，路由守卫和请求拦截器都读它）
    localStorage.setItem('token', data.token)
    localStorage.setItem('username', data.username)
    ElMessage.success('登录成功')
    router.push('/items')
  } catch (err) {
    // 后端错误文案由响应拦截器放进 err.message（如「用户名或密码错误」）；
    // 后端没起/断网等没拿到 detail 的情况走 || 兜底文案
    ElMessage.error(err.message || '登录失败')
  } finally {
    // 不管成功失败都要停掉 loading，否则失败后按钮会一直转圈点不了
    loading.value = false
  }
}
</script>

<style scoped>
/* 整页铺满视口，用 flex 把登录卡片在水平和垂直方向都居中 */
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 24px;
  box-sizing: border-box;
  background: linear-gradient(135deg, #eef2ff 0%, #f8fafc 50%, #ecfeff 100%);
}

/* 卡片：固定最大宽度，窄屏自动收缩，白底圆角加轻微阴影 */
.login-card {
  width: 100%;
  max-width: 400px;
  padding: 36px 32px 24px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 12px 32px rgba(15, 23, 42, 0.08);
}

.login-title {
  margin: 0 0 8px;
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
  text-align: center;
}

.login-subtitle {
  margin: 0 0 28px;
  font-size: 14px;
  color: #909399;
  text-align: center;
}

/* 按钮撑满表单宽度，和输入框对齐 */
.login-form :deep(.el-button) {
  width: 100%;
}
</style>
