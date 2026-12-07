import { fileURLToPath, URL } from 'node:url'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// The ERP is served by Frappe itself, from the same origin as the API, so the
// session cookie works and there is no CORS or token handling to get wrong.
// Assets land in the app's public folder, which Frappe publishes under
// /assets/appexa/erp/; www/erp.py reads the manifest to find them.
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  base: '/assets/appexa/erp/',
  build: {
    outDir: '../appexa/public/erp',
    emptyOutDir: true,
    target: 'es2017',
    manifest: true,
  },
  server: {
    port: 8081,
    proxy: {
      '/api': { target: 'http://127.0.0.1:8003', changeOrigin: false, headers: { Host: 'apexxa.localhost' } },
      '/files': { target: 'http://127.0.0.1:8003', changeOrigin: false, headers: { Host: 'apexxa.localhost' } },
    },
  },
})
