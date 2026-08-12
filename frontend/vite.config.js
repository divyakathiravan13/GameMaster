import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    // Proxy API requests to the FastAPI backend during development.
    // This means a request to /health in the browser goes to http://localhost:8000/health
    // This avoids CORS issues during development.
    proxy: {
      '/health': 'http://localhost:8000',
      '/api': 'http://localhost:8000',
    }
  }
})
