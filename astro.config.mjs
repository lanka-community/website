// @ts-check
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';

export default defineConfig({
	integrations: [
		starlight({
			title: 'Польовий посібник Aegis',
			locales: {
				root: { label: 'Українська', lang: 'uk' },
			},
			lastUpdated: true,
			sidebar: [
				{ label: 'Вступ', slug: 'index' },
				{ label: 'Структура', items: [{ autogenerate: { directory: 'struktura' } }] },
				{ label: 'Ролі', items: [{ autogenerate: { directory: 'roli' } }] },
				{ label: 'Фокуси', items: [{ autogenerate: { directory: 'fokusy' } }] },
				{ label: 'Підготовка', items: [{ autogenerate: { directory: 'pidhotovka' } }] },
				{ label: 'Що змінилось', slug: 'zminy' },
			],
		}),
	],
});
