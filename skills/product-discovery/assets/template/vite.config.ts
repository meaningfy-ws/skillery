import react from '@vitejs/plugin-react'
import { defineConfig, type Plugin } from 'vite'

/** New model data reloads the page: a hot update alone keeps the rows already on screen. */
const reloadOnData: Plugin = {
  name: 'reload-on-data',
  handleHotUpdate({ file, server }) {
    if (!file.includes('/src/generated/')) return
    server.ws.send({ type: 'full-reload' })
    return []
  },
}

export default defineConfig({ plugins: [react(), reloadOnData], publicDir: false })
