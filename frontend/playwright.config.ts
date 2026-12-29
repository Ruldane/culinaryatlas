import { defineConfig, devices } from '@playwright/test';

// The isolated stack of compose.test.yaml. The tests never run against another address.
const baseURL = `http://localhost:${process.env.E2E_PORT ?? '5181'}`;

// scripts/check_browsers.py sets this address, before a release.
const server = process.env.BROWSER_SERVER;
const everyDay = [
  { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
  { name: 'mobile', use: { ...devices['Pixel 7'] } },
];
const beforeRelease = [
  { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
  { name: 'safari', use: { ...devices['Desktop Safari'] } },
  { name: 'iphone', use: { ...devices['iPhone 15'] } },
];

export default defineConfig({
  testDir: 'tests/e2e',
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: 0,
  workers: 4,
  timeout: 20_000,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL,
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    // The browsers in the container open the site of this computer.
    ...(server && { connectOptions: { wsEndpoint: server, exposeNetwork: '<loopback>' } }),
  },
  projects: server ? beforeRelease : everyDay,
});
