import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import App from './App.vue'
import HomeView from './views/HomeView.vue'
import BPPredictView from './views/BPPredictView.vue'

const routes = [
  { path: '/', component: HomeView },
  { path: '/predict', component: BPPredictView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

const app = createApp(App)
app.use(router)
app.mount('#app')
