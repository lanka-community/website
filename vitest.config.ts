import { getViteConfig } from 'astro/config';
import type { TestUserConfig } from 'vite-plus/test/config';

// Vite+ types `test` on its bundled Vite; Astro's helper takes upstream Vite's config.
declare module 'vite' {
	interface UserConfig {
		test?: TestUserConfig;
	}
}

// astro:env reads secrets when the config loads, before Vitest's `test.env` applies.
process.env.GITHUB_FEEDBACK_TOKEN = 'test-token';

export default getViteConfig({
	test: {
		include: ['tests/**/*.test.ts'],
	},
});
