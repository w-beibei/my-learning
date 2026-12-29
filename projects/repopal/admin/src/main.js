// 应用入口（index.html 只留了一个 <div id="app"> 和指向本文件的 <script type="module" src="/src/main.js">）
import { createApp } from 'vue'
import './style.css'              // 全局样式：清 body 默认外边距
import App from './App.vue'       // 根组件：里面只有一个 <router-view>
import ElementPlus from 'element-plus'   // Element Plus 组件库（el-form / el-input / el-button…）
import 'element-plus/dist/index.css'     // 组件库样式，不引会变成裸 HTML
import router from './router'     // 路由实例（src/router/index.js）

// 链式组装：根组件 App + 注册 ElementPlus + 挂载路由 → 挂到 #app 节点上
createApp(App).use(ElementPlus).use(router).mount('#app')
