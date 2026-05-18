import { defineConfig, devices } from '@playwright/test';

/**
 * Playwright Configuration
 * Project: AI-Assisted QA Demo — EventHub Booking Flow
 * Target: https://eventhub.rahulshettyacademy.com
 */
export default defineConfig({
  // ─── Test discovery ─────────────────────────────────────────────────────────
  testDir: './tests',
  testMatch: '**/*.spec.ts',

  // ─── Global settings ────────────────────────────────────────────────────────
  fullyParallel: false,          // booking test touches shared state; run serially
  retries: 1,                    // one retry on CI for flakiness tolerance
  workers: 1,                    // single worker keeps state consistent
  timeout: 60_000,               // 60 s per test
  expect: {
    timeout: 10_000,             // 10 s per assertion
  },

  // ─── Reporters ──────────────────────────────────────────────────────────────
  reporter: [
    ['list'],                                            // live terminal output
    ['html', { outputFolder: 'playwright-report', open: 'never' }],
  ],

  // ─── Shared browser context ─────────────────────────────────────────────────
  use: {
    baseURL: 'https://eventhub.rahulshettyacademy.com',
    headless: true,
    viewport: { width: 1280, height: 720 },
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    trace: 'retain-on-failure',
    actionTimeout: 15_000,
    navigationTimeout: 30_000,
  },

  // ─── Browser projects ───────────────────────────────────────────────────────
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],

  // ─── Output directory for test artefacts ────────────────────────────────────
  outputDir: 'test-results',
});
