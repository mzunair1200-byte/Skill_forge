import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), tailwindcss()],
  build: {
    // Plotly (~4.5 MB) is split into its own chunk and only loaded when a chart is shown.
    chunkSizeWarningLimit: 5000,
  },
  server: {
    port: 5173,
    host: true,
  },
})
