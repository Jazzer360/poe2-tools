import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

const backendUrl = 'http://127.0.0.1:8765';

export default defineConfig({
  plugins: [react()],
  server: { proxy: { '/api': backendUrl } },
  test: { environment: 'jsdom', globals: true, setupFiles: ['./src/test-setup.ts'] },
});
