import { fileURLToPath } from 'node:url';

import react from '@vitejs/plugin-react';
import { defineConfig } from 'vitest/config';

// The browser only ever talks to this origin. nginx does the same forwarding in production.
const target = process.env.API_PROXY_TARGET ?? 'http://localhost:8010';
const proxy = Object.fromEntries(
  ['/api', '/health', '/ready'].map((path) => [path, { target, xfwd: true }]),
);

export default defineConfig({
  plugins: [react()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  server: { host: true, port: 5173, strictPort: true, proxy },
  // Nothing is inlined, so that the content security policy can stay strict.
  // The licenses of what the browser receives must travel with it.
  build: { assetsInlineLimit: 0, license: { fileName: 'licenses.txt' } },
  test: {
    environment: 'jsdom',
    // tokens.test.ts reads the real style sheet.
    css: true,
    include: ['src/**/*.test.{ts,tsx}'],
    setupFiles: ['./src/test/setup.ts'],
    restoreMocks: true,
    testTimeout: 15_000,
    coverage: {
      include: ['src/**/*.{ts,tsx}'],
      exclude: ['src/lib/api/generated/**', 'src/test/**', 'src/main.tsx'],
      thresholds: { lines: 80 },
    },
  },
});
