import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [vue()],
  server: {
    // Same-origin /api keeps the session cookie simple: no CORS.
    proxy: { '/api': 'http://backend:8000' },
  },
})
