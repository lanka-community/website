import { defineCollection } from 'astro:content';
import { docsLoader } from '@astrojs/starlight/loaders';
import { docsSchema } from '@astrojs/starlight/schema';
import { confirmedPages } from './confirmed-pages';
import { withDrafts } from './plugins/draft-pages';

export const collections = {
	docs: defineCollection({
		loader: withDrafts(docsLoader(), confirmedPages),
		schema: docsSchema(),
	}),
};
