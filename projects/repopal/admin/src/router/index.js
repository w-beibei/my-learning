// 路由配置：把"路径 → 页面组件"的对应关系登记下来，并控制"没登录不能进业务页"
// Vue 3 的 vue-router（4+）不再用 Vue.use(Router)：没有默认导出的 Router，也没有 Vue.use。
// 必须具名导入 createRouter、createWebHistory；旧写法会让整个路由模块加载失败 → 页面白屏。
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  // createWebHistory：使用 HTML5 History 模式（地址栏是 /login 这种正常路径，不是 /#/login）；
  // 需要服务器/开发服务器把非静态资源请求都回退到 index.html（Vite dev 已自动处理）。
  history: createWebHistory(),
  routes: [
    // 访问根路径直接重定向到 /items（登录后会跳到 /items；没登录守卫会再踢到 /login）
    { path: '/', redirect: '/items' },
    {
      path: '/login',
      name: 'Login',
      // 懒加载：只有访问到这条路由时才去加载 Login.vue，首屏少下载一个页面文件
      component: () => import('../views/Login.vue'),
    },
    {
      path: '/items',
      name: 'Items',
      // meta.requiresAuth 是自定义记号，不会自动生效，配合下面的守卫判断使用
      meta: {
        requiresAuth: true,
      },
      component: () => import('../views/Items.vue'),
    },
  ],
})

// 全局前置守卫：每次路由跳转前都会先执行，决定"放行还是改道"。
// to    = 正要去的路由；from = 当前路由；next = 放行函数（不调用 next 导航就会一直卡住）
// to.matched 是匹配到的路由记录数组，some 检查其中有没有 meta.requiresAuth 标记。
router.beforeEach((to, from, next) => {
  if (to.matched.some((record) => record.meta.requiresAuth)) {
    // 需要登录的页面：localStorage 里没有 token → 改道去登录页，并把原目标放进 query.redirect 备查
    if (!localStorage.getItem('token')) {
      next({
        path: '/login',
        query: {
          redirect: to.fullPath,
        },
      })
    } else {
      // 有 token（只是判存在，token 真假交给后端 401 校验）→ 放行
      next()
    }
  } else {
    // 不需要登录的页面（如 /login）→ 直接放行
    next()
  }
})

export default router
