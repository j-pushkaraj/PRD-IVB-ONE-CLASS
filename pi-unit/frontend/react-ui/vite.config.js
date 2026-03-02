import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // Camera & Dataset (Pi Endpoints)
      '/dataset-count': 'http://localhost:5003',
      '/capture': 'http://localhost:5003',
      '/start_auto_capture': 'http://localhost:5003',
      '/stop_auto_capture': 'http://localhost:5003',
      '/video_feed': 'http://localhost:5003',
      '/dataset-list': 'http://localhost:5003',
      '/delete': 'http://localhost:5003',
      '/static': 'http://localhost:5003',
      '/upload_to_laptop': 'http://localhost:5003',
      '/retrieve_model': 'http://localhost:5003',
      '/check_model_status': 'http://localhost:5003',

      // Laptop Server Endpoints (Connection, Training, etc.)
      '/request_connection': 'http://localhost:5001',
      '/check_permission': 'http://localhost:5001',
      '/train': 'http://localhost:5001',
      '/status': 'http://localhost:5001',
      '/deploy': 'http://localhost:5001',
    }
  }
})
