import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import Vue3Toastify from 'vue3-toastify'
import 'vue3-toastify/dist/index.css'
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css'
import '@fortawesome/fontawesome-free/css/all.min.css'
import 'bootstrap'
import * as bootstrap from 'bootstrap'
window.bootstrap = bootstrap

const app = createApp(App)
app.use(router)
app.use(createPinia())
app.use(Vue3Toastify, {
    autoClose: 3000,
    position: 'top-right',
    theme: 'dark',
})
app.mount('#app')