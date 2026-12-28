import { defineConfig, envField } from 'astro/config';
import vercel from '@astrojs/vercel';
import starlight from '@astrojs/starlight';
import starlightThemeRapide from 'starlight-theme-rapide';
import starlightLinksValidator from 'starlight-links-validator';
import { confirmedPages } from './src/confirmed-pages';
import { draftPages } from './src/plugins/draft-pages';

export default defineConfig({
	adapter: vercel({ webAnalytics: { enabled: true } }),
	env: {
		schema: {
			GITHUB_FEEDBACK_TOKEN: envField.string({ context: 'server', access: 'secret' }),
		},
	},
	integrations: [
		starlight({
			title: 'Ланка — посібник',
			plugins: [starlightThemeRapide(), draftPages(confirmedPages), starlightLinksValidator()],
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
				{
					label: 'Почати тут',
					items: [
						{ label: 'Що це за посібник', slug: 'index' },
						{ autogenerate: { directory: 'pochatok' } },
					],
				},
				{ label: 'Основи для всіх', items: [{ autogenerate: { directory: 'osnovy' } }] },
				{ label: 'Ролі', items: [{ autogenerate: { directory: 'roli' } }] },
				{ label: 'Уроки', items: [{ autogenerate: { directory: 'uroky' } }] },
				{ label: 'Самостійні завдання', items: [{ autogenerate: { directory: 'samostiino' } }] },
				{ label: 'Тренування', items: [{ autogenerate: { directory: 'trenuvannia' } }] },
				{ label: 'Принципи командира', items: [{ autogenerate: { directory: 'pryntsypy' } }] },
				{ label: 'Планування', items: [{ autogenerate: { directory: 'planuvannia' } }] },
				{ label: 'Довідка', items: [{ autogenerate: { directory: 'dovidka' } }] },
			],
		}),
	],
});
