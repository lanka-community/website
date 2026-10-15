import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
	testDir: 'tests/e2e',
	use: { baseURL: 'http://localhost:4322' },
	projects: [{ name: 'chromium', use: devices['Desktop Chrome'] }],
	webServer: {
		command: 'pnpm astro dev --port 4322 --ignore-lock',
		url: 'http://localhost:4322',
		reuseExistingServer: !process.env.CI,
		env: { GITHUB_FEEDBACK_TOKEN: 'e2e-token' },
	},
});
