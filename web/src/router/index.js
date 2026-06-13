import Vue from 'vue'
import VueRouter from 'vue-router'
import ChatView from '../views/ChatView.vue'

Vue.use(VueRouter)

const routes = [
  {
    path: '/',
    name: 'chat',
    component: ChatView,
  },
  {
    path: '/settings',
    name: 'settings',
    component: () =>
      import(/* webpackChunkName: "settings" */ '../views/SettingsView.vue'),
  },
]

const router = new VueRouter({
  mode: 'hash',
  routes,
})

export default router
