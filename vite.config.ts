import { defineConfig } from 'vite-plus';

export default defineConfig({
	fmt: {
		useTabs: true,
		singleQuote: true,
		ignorePatterns: ['package-lock.json'],
	},
});
