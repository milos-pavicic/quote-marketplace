import Aura from '@primeuix/themes/aura'
import { VueQueryPlugin } from '@tanstack/vue-query'
import { createPinia } from 'pinia'
import PrimeVue from 'primevue/config'
import { createApp } from 'vue'

import { queryClient } from './api/queries'
import App from './App.vue'
import { router } from './router'
import './style.css'

createApp(App)
  .use(createPinia())
  .use(VueQueryPlugin, { queryClient })
  .use(PrimeVue, { theme: { preset: Aura, options: { darkModeSelector: false } } })
  .use(router)
  .mount('#app')
