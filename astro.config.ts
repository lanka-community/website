import { defineConfig, envField } from 'astro/config';
import vercel from '@astrojs/vercel';
import starlight from '@astrojs/starlight';
import starlightThemeRapide from 'starlight-theme-rapide';
import starlightLinksValidator from 'starlight-links-validator';

export default defineConfig({
	adapter: vercel({ webAnalytics: { enabled: true } }),
	env: {
		schema: {
			GITHUB_FEEDBACK_TOKEN: envField.string({ context: 'server', access: 'secret' }),
		},
	},
	integrations: [
		starlight({
			title: 'Ланка',
			plugins: [starlightThemeRapide(), starlightLinksValidator()],
			customCss: ['./src/styles/theme.css'],
			components: {
				ThemeProvider: './src/components/ThemeProvider.astro',
				PageFrame: './src/components/PageFrame.astro',
			},
			locales: {
				root: { label: 'Українська', lang: 'uk' },
			},
			lastUpdated: true,
			sidebar: [
				{ label: 'Про Ланку', slug: 'index' },
				{ label: 'Структура', items: [{ autogenerate: { directory: 'struktura' } }] },
				{ label: 'Ролі', items: [{ autogenerate: { directory: 'roli' } }] },
				{ label: 'Фокуси', items: [{ autogenerate: { directory: 'fokusy' } }] },
				{ label: 'Підготовка', items: [{ autogenerate: { directory: 'pidhotovka' } }] },
				{ label: 'Рівні загрози', slug: 'rivni-zahrozy' },
				{ label: 'Навчання', items: [{ autogenerate: { directory: 'navchannia' } }] },
				{ label: 'Довідка', items: [{ autogenerate: { directory: 'dovidka' } }] },
				{ label: 'Що змінилось', slug: 'zminy' },
			],
		}),
	],
});
