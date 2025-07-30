import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { createPinia } from 'pinia'
import 'vue3-toastify/dist/index.css'
import '@fortawesome/fontawesome-free/css/all.min.css'


// Bootstrap
import 'bootstrap/dist/css/bootstrap.min.css'
import 'bootstrap-icons/font/bootstrap-icons.css'
import 'bootstrap'
import * as bootstrap from 'bootstrap' // 👈 this gives you the Modal class etc.
window.bootstrap = bootstrap

const app = createApp(App)
app.use(router)
app.use(createPinia())

app.mount('#app')
