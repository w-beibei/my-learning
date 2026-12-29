<!-- 列表组件（Day 4 占位页：先只显示用户名 + 退出按钮，表格/搜索/分页/弹窗在 Day 5 完成） -->
<template>
  <div>
    <h2>{{ username }}</h2>
    <el-button type="primary" @click="logout">退出登录</el-button>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'

// useRouter() 拿到路由实例，用于代码里主动跳转（router.push）
const router = useRouter()
// 显示登录时存下的用户名；刷新页面 localStorage 还在，所以刷新后仍能显示
const username = localStorage.getItem('username')

// 退出 = 清掉本地登录态（token + username）再跳回登录页；
// 路由守卫检查到没 token，之后再访问 /items 会被踢回 /login
const logout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('username')
  router.push('/login')
}
</script>
