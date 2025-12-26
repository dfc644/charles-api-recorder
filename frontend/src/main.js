import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import api from './api/client'

const app = createApp(App)
app.use(ElementPlus)
app.config.globalProperties.$axios = api
app.mount('#app')