import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  retries: 0,
  reporter: 'line',
  use: {
    baseURL: 'http://127.0.0.1:5001',
    trace: 'retain-on-failure',
    launchOptions: {
      executablePath: 'C:/Users/Anmol/AppData/Local/ms-playwright/chromium-1234/chrome-win64/chrome.exe',
    },
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  webServer: {
    command: 'C:/Users/Anmol/AppData/Local/Programs/Python/Python314/python.exe app.py',
    url: 'http://127.0.0.1:5001',
    reuseExistingServer: true,
    timeout: 20000,
    env: {
      FLASK_DEBUG: 'false',
      PORT: '5001',
    },
  },
});
