import { readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import type { StarlightPlugin, StarlightUserConfig } from '@astrojs/starlight/types';
import type { Loader } from 'astro/loaders';

type SidebarItem = NonNullable<StarlightUserConfig['sidebar']>[number];
type LinkNode = { properties: Record<string, unknown>; children: unknown[] };
type LinkContext = { replaceNode(node: LinkNode, children: unknown[]): void };

/** All pages that are not confirmed. Fails when a confirmed page has no file. */
export function findDrafts(pages: string[], confirmed: string[]): Set<string> {
	const missing = confirmed.filter((page) => !pages.includes(page));
	if (missing.length > 0) {
		throw new Error(
			`src/confirmed-pages.ts lists pages that do not exist: ${missing.join(', ')}. ` +
				'Use the path in src/content/docs/ without ".md", or delete the entry.',
		);
	}
	return new Set(pages.filter((page) => !confirmed.includes(page)));
}

export function isDraftLink(href: unknown, drafts: Set<string>): boolean {
	if (typeof href !== 'string' || !href.startsWith('/')) return false;
	const page = href.replace(/[?#].*$/, '').replace(/^\/|\/$/g, '');
	return drafts.has(page || 'index');
}

/** Removes the menu categories in which every page is a draft. */
export function confirmedSidebar(items: SidebarItem[], confirmed: string[]): SidebarItem[] {
	return items.flatMap((item): SidebarItem[] => {
		if (typeof item === 'string') return confirmed.includes(item) ? [item] : [];
		if ('items' in item) {
			const children = confirmedSidebar(item.items as SidebarItem[], confirmed);
			return children.length > 0 ? [{ ...item, items: children } as SidebarItem] : [];
		}
		if ('autogenerate' in item) {
			const folder = `${item.autogenerate.directory}/`;
			return confirmed.some((page) => page.startsWith(folder)) ? [item] : [];
		}
		if ('slug' in item) return confirmed.includes(item.slug) ? [item] : [];
		return [item];
	});
}

/** Marks each page that is not confirmed with Starlight's `draft` field. */
export function withDrafts(loader: Loader, confirmed: string[]): Loader {
	return {
		...loader,
		load: (context) =>
			loader.load({
				...context,
				parseData: (entry) =>
					context.parseData({
						...entry,
						data: { ...entry.data, draft: !confirmed.includes(entry.id) },
					}),
				// Astro reuses a page while its digest is the same, so the list is part of it.
				generateDigest: (content) => context.generateDigest(JSON.stringify([confirmed, content])),
			}),
	} as Loader;
}

/**
 * Starlight leaves drafts out of the build. This plugin also removes their empty
 * categories, and turns links to them into plain text. Put it before the links
 * validator, which fails the build on a link to a page that is not there.
 */
export function draftPages(confirmed: string[]): StarlightPlugin {
	return {
		name: 'draft-pages',
		hooks: {
			'config:setup'({ astroConfig, command, config, updateConfig, addIntegration }) {
				const docs = fileURLToPath(new URL('content/docs/', astroConfig.srcDir));
				const pages = readdirSync(docs, { recursive: true, encoding: 'utf8' })
					.filter((file) => /\.mdx?$/.test(file))
					.map((file) => file.replace(/\.mdx?$/, ''));
				const drafts = findDrafts(pages, confirmed);
				if (command !== 'build') return;

				updateConfig({ sidebar: confirmedSidebar(config.sidebar ?? [], confirmed) });
				addIntegration({
					name: 'draft-pages',
					hooks: {
						'astro:config:setup'() {
							const { hastPlugins } = astroConfig.markdown.processor.options as {
								hastPlugins: unknown[];
							};
							hastPlugins.push({
								name: 'draft-pages',
								element: {
									filter: ['a'],
									visit(node: LinkNode, context: LinkContext) {
										if (isDraftLink(node.properties.href, drafts)) {
											context.replaceNode(node, node.children);
										}
									},
								},
							});
						},
					},
				});
			},
		},
	};
}
