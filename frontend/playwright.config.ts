import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e', timeout: 30000, workers: 1, retries: 0,
  reporter: 'list', outputDir: './test-results',
  use: { baseURL: 'http://localhost:4173', headless: true,
    channel: process.env.PLAYWRIGHT_CHANNEL || undefined, trace: 'off' },
  webServer: { command: 'npm run preview', url: 'http://localhost:4173', reuseExistingServer: !process.env.CI, timeout: 30000 },
});
