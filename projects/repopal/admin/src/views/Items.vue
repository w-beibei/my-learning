<!-- 列表组件（Day 5B：列表、搜索、分页、新增/编辑/删除） -->
<template>
  <el-container>
    <el-header style="margin-bottom: 40px;">
      <h2>{{ username }}</h2>
      <el-button type="primary" :loading="logoutLoading" @click="logout">退出登录</el-button>
    </el-header>
    <el-main style="margin-top: 40px;">
      <!-- 表格搜索：按钮、回车和清空都能搜索；不要同时监听 input 的 change，
           否则回车/失焦会和 keyup.enter 叠加，发出重复请求 -->
      <div style="display: flex; gap: 8px; margin-bottom: 20px;">
        <el-input
          v-model="searchKeyword"
          clearable
          placeholder="请输入搜索内容"
          @keyup.enter="search"
          @clear="handleClear"
        />
        <el-button type="primary" @click="search">搜索</el-button>
      </div>
      <!-- 新增按钮 -->
      <el-button type="primary" @click="handleAdd" style="margin-bottom: 12px;">新增</el-button>
      <!-- loading 绑定到请求期间的状态，加载时表格出现遮罩，避免误以为“没数据” -->
      <el-table :data="list" v-loading="loading" style="width: 100%">
        <!-- 普通文本列交给 prop 渲染即可；不要在这里写 {{ item.id }}：
             组件默认插槽会为每一行调用，但没有声明插槽参数时 item 未定义，单元格渲染会报错/为空 -->
        <el-table-column prop="id" label="ID" />
        <el-table-column prop="name" label="名称" />
        <!-- 需要自定义标签样式时，用作用域插槽 #default="{ row }" 拿到当前行，再读 row.done -->
        <el-table-column prop="done" label="状态">
          <template #default="{ row }">
            <el-tag :type="Boolean(row.done) ? 'success' : 'info'">
              {{ Boolean(row.done) ? '已完成' : '未完成' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" size="small" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <!-- 只监听 UI 触发的 update 事件（不是任何值变化都会触发的 change），
           这样搜索里用代码把 currentPage 重置为 1 时，不会再额外触发一次加载 -->
      <el-pagination
        style="margin-top: 20px;"
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[10, 20, 50, 100]"
        :total="totalNum"
        layout="total, prev, pager, next, sizes"
        @update:current-page="handleCurrentPageChange"
        @update:page-size="handlePageSizeChange"
      />
    </el-main>
  </el-container>
  <!-- 新增/编辑共用对话框：保存期间禁止关闭，避免请求还没结束弹窗就消失 -->
  <el-dialog
    v-model="dialogVisible"
    :title="form.id ? '编辑事项' : '新增事项'"
    width="30%"
    :close-on-click-modal="false"
    :close-on-press-escape="!saveLoading"
    :show-close="!saveLoading"
  >
    <el-form :model="form" label-width="80px" :rules="rules" ref="formRef" :disabled="saveLoading">
      <el-form-item label="名称" prop="name">
        <el-input v-model="form.name" />
      </el-form-item>
      <el-form-item label="状态">
        <el-switch v-model="form.done" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button :disabled="saveLoading" @click="dialogVisible = false">取消</el-button>
      <el-button type="primary" :loading="saveLoading" @click="handleSave">保存</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import http from '../api/http'

// useRouter() 拿到路由实例，用于代码里主动跳转（router.push）
const router = useRouter()
// 显示登录时存下的用户名；刷新页面 localStorage 还在，所以刷新后仍能显示
const username = localStorage.getItem('username')

// 退出 = 先通知服务端删除当前 token（让它立即失效），再清本地登录态回登录页。
// 无论注销接口成功还是失败，finally 都清本地并跳转，避免用户被困在当前页。
// loading 防止连续点击重复发注销请求（第二次会因 token 已删而 401）。
const logoutLoading = ref(false)
const logout = async () => {
  if (logoutLoading.value) return
  logoutLoading.value = true
  try {
    await http.post('/logout')
  } catch (error) {
    // 后端离线或 token 已失效时本地退出仍应完成，不用“退出失败”误导用户；
    // 留一条控制台警告方便排查服务端注销没成功的情况
    console.warn('服务端注销未完成，继续清除本地登录态:', error)
  } finally {
    localStorage.removeItem('token')
    localStorage.removeItem('username')
    logoutLoading.value = false
    // 用 replace 而不是 push：退出后返回键不会回到已无权限的 /items
    await router.replace('/login')
  }
}

// 表格数据
const list = ref([])
// 总数
const totalNum = ref(0)
// 当前页数
const currentPage = ref(1)
// 每页条数
const pageSize = ref(10)
// 搜索关键词
const searchKeyword = ref('')
// 加载状态
const loading = ref(false)

// 给每次请求编号：快速连续搜索/翻页时，只采用最后一次请求的结果，
// 防止较早的请求后返回，把新结果覆盖成旧数据
let latestRequestId = 0

// 拉取列表数据
const loadItems = async () => {
  const requestId = ++latestRequestId
  loading.value = true
  try {
    const { items, total } = await http.get('/items', {
      params: {
        page: currentPage.value,
        // 参数名必须和后端函数签名完全一致：后端是 page_size（下划线），
        // 写 pageSize 会被忽略，后端始终按默认 10 条返回，分页就不会真正生效
        page_size: pageSize.value,
        keyword: searchKeyword.value
      }
    })
    // 已经有更新的请求发出时，本次旧响应直接丢弃
    if (requestId !== latestRequestId) return
    list.value = items
    totalNum.value = total
  } catch (err) {
    if (requestId !== latestRequestId) return
    ElMessage.error(err.message || '获取列表失败')
  } finally {
    // 只有最后一次请求结束时才关闭 loading，避免旧请求提前把加载遮罩关掉
    if (requestId === latestRequestId) {
      loading.value = false
    }
  }
}

// 表格搜索：回到第 1 页后只发一次请求
const search = () => {
  currentPage.value = 1
  loadItems()
}

// 点清空图标时先显式清空关键词，再执行搜索，不依赖事件的先后顺序
const handleClear = () => {
  searchKeyword.value = ''
  search()
}

// 用户点分页/切换每页条数时触发；每页条数变化回到第 1 页，避免停在越界页码
const handleCurrentPageChange = (page) => {
  currentPage.value = page
  loadItems()
}

const handlePageSizeChange = (size) => {
  pageSize.value = size
  currentPage.value = 1
  loadItems()
}

// 新增/编辑对话框
const saveLoading = ref(false)
const dialogVisible = ref(false)
const formRef = ref()
// 表单数据
const form = ref({
  id: null,
  name: '',
  done: false
})

// 名称校验：先 trim 再判断，避免 "   " 这种全是空格的名称通过必填
const rules = ref({
  name: [
    {
      validator: (_rule, value, callback) => {
        const name = (value || '').trim()
        if (!name) {
          callback(new Error('名称不能为空'))
        } else if (name.length > 50) {
          callback(new Error('名称长度不能超过 50 个字符'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
})

// 打开弹窗后清掉上一次留下的校验提示（弹窗内容是懒渲染的，要等 nextTick）
const openDialog = async () => {
  dialogVisible.value = true
  await nextTick()
  formRef.value?.clearValidate()
}

// 新增
const handleAdd = () => {
  form.value = {
    id: null,
    name: '',
    done: false
  }
  openDialog()
}

// 编辑：只取表单需要的字段，并把 MySQL 返回的 1/0 转成 el-switch 要的布尔值
const handleEdit = (row) => {
  form.value = {
    id: row.id,
    name: row.name,
    done: Boolean(row.done)
  }
  openDialog()
}

// 保存：必须等接口成功后再提示、关闭、刷新；失败保留弹窗和用户输入
const handleSave = async () => {
  // 防重复提交（按钮 loading 之外的兜底）
  if (saveLoading.value) return

  // 触发表单校验：不通过会在对应表单项下显示错误，不发请求
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  const name = form.value.name.trim()
  saveLoading.value = true
  try {
    // 只提交后端需要的字段，不把 id、created_at 等多余字段带上
    const payload = { name, done: Boolean(form.value.done) }
    if (form.value.id) {
      // 编辑：await 确保 PUT 真正成功后才刷新，否则 GET 可能先返回旧数据
      await http.put(`/items/${form.value.id}`, payload)
      ElMessage.success('编辑成功')
    } else {
      // 新增：await 后记录已经入库，再回第 1 页刷新就能立刻看到
      await http.post('/items', payload)
      ElMessage.success('新增成功')
      currentPage.value = 1
    }
    dialogVisible.value = false
    await loadItems()
  } catch (error) {
    ElMessage.error(error.message || '保存失败')
  } finally {
    saveLoading.value = false
  }
}

// 删除：先确认，确认后等 DELETE 成功再修正页码并刷新
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除「${row.name}」吗？`, '提示', {
      type: 'warning',
      confirmButtonText: '确定',
      cancelButtonText: '取消'
    })
  } catch {
    // 点取消/关闭确认框是正常操作，直接返回，不弹错误提示
    return
  }

  try {
    await http.delete(`/items/${row.id}`)
    ElMessage.success('删除成功')
    // 只有确认删除成功后才把页码减 1；提前减会让用户取消时页码和表格对不上
    if (list.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1
    }
    await loadItems()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}

// 初始化时拉取列表数据
onMounted(() => {
  loadItems()
})
</script>
