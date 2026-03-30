import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

// Vite is the build tool that runs the React dev server.
// @vitejs/plugin-react enables Fast Refresh (live reloading as you edit).
// @tailwindcss/vite integrates Tailwind v4 without a separate config file.
export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
  ],
})
