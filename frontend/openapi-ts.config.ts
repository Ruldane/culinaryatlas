import { defineConfig } from '@hey-api/openapi-ts';

// Everything in the output folder is generated: never edit it by hand.
export default defineConfig({
  input: '../contracts/openapi.json',
  output: { path: process.env.API_CLIENT_OUTPUT ?? 'src/lib/api/generated' },
  plugins: [
    { name: '@hey-api/client-fetch', baseUrl: false },
    '@hey-api/typescript',
    '@hey-api/sdk',
  ],
});
