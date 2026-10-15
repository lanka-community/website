import { afterEach, describe, expect, test, vi } from 'vite-plus/test';
import { POST } from '../src/pages/api/feedback';

const ORIGIN = 'https://posibnyk.example';

function submit(fields: Record<string, string>) {
	const form = new FormData();
	form.set('openedAt', String(Date.now() - 10_000));
	for (const [key, value] of Object.entries(fields)) form.set(key, value);
	const request = new Request(`${ORIGIN}/api/feedback`, { method: 'POST', body: form });
	return POST({ request } as Parameters<typeof POST>[0]) as Promise<Response>;
}

function stubGitHub(status = 201) {
	const github = vi.fn(async (_url: string, _init: RequestInit) => new Response('{}', { status }));
	vi.stubGlobal('fetch', github);
	return {
		sentIssue: () => JSON.parse(github.mock.calls[0]![1].body as string),
		calls: () => github.mock.calls,
	};
}

afterEach(() => vi.unstubAllGlobals());

describe('POST /api/feedback', () => {
	test('files a triage issue in the guide repo with the reader’s text', async () => {
		const github = stubGitHub();

		const res = await submit({
			page: '/roli/serzhant/',
			pageTitle: 'Сержант',
			section: 'Обовʼязки',
			from: 'TL веде бій',
			to: 'TL веде бій у відділеннях 4-5',
			comment: 'Так у AAR',
		});

		expect(res.status).toBe(201);
		const [url, init] = github.calls()[0]!;
		expect(url).toBe(
			'https://api.github.com/repos/arma-reforger-competitive/aegis-posibnyk/issues',
		);
		expect(init.method).toBe('POST');
		expect(github.sentIssue()).toEqual({
			title: '[Відгук] Сержант: TL веде бій у відділеннях 4-5',
			labels: ['feedback', 'needs-triage'],
			body: [
				'**Сторінка:** [Сержант](https://posibnyk.example/roli/serzhant/)',
				'**Розділ:** Обовʼязки',
				'**Було:**\n> TL веде бій',
				'**Має бути:**\n> TL веде бій у відділеннях 4-5',
				'**Коментар:**\n> Так у AAR',
				'---\n_Надіслано анонімно через віджет відгуків на сайті._',
			].join('\n\n'),
		});
	});

	test('authenticates to GitHub with the server token', async () => {
		const github = stubGitHub();

		await submit({ page: '/', to: 'x' });

		expect(new Headers(github.calls()[0]![1].headers).get('Authorization')).toBe(
			'Bearer test-token',
		);
	});

	test('leaves out the sections the reader skipped', async () => {
		const github = stubGitHub();

		await submit({ page: '/zminy/', to: 'Додати дату' });

		expect(github.sentIssue().body).toBe(
			[
				'**Сторінка:** [/zminy/](https://posibnyk.example/zminy/)',
				'**Має бути:**\n> Додати дату',
				'---\n_Надіслано анонімно через віджет відгуків на сайті._',
			].join('\n\n'),
		);
	});

	test('titles the issue with the page path and comment when there is no page title or new text', async () => {
		const github = stubGitHub();

		await submit({ page: '/fokusy/mitky/', comment: 'Незрозуміло' });

		expect(github.sentIssue().title).toBe('[Відгук] /fokusy/mitky/: Незрозуміло');
	});

	test('cuts a long title subject to 60 characters', async () => {
		const github = stubGitHub();

		await submit({ page: '/', pageTitle: 'Вступ', to: 'а'.repeat(61) });

		expect(github.sentIssue().title).toBe(`[Відгук] Вступ: ${'а'.repeat(60)}…`);
	});

	test('quotes every line of multi-line text', async () => {
		const github = stubGitHub();

		await submit({ page: '/', to: 'рядок 1\nрядок 2' });

		expect(github.sentIssue().body).toContain('**Має бути:**\n> рядок 1\n> рядок 2');
	});

	test('does not let anonymous text mention GitHub users', async () => {
		const github = stubGitHub();

		await submit({
			page: '/',
			pageTitle: '@team',
			section: '@a',
			from: '@b',
			to: '@c',
			comment: '@d',
		});

		const { title, body } = github.sentIssue();
		expect(`${title}\n${body}`).not.toMatch(/@\w/);
	});

	test.each([
		['the honeypot is filled', { page: '/', to: 'x', website: 'spam.example' }],
		[
			'it was sent under 3 seconds after opening',
			{ page: '/', to: 'x', openedAt: String(Date.now() - 1000) },
		],
		['the open time is missing', { page: '/', to: 'x', openedAt: '' }],
		['there is neither new text nor a comment', { page: '/', from: 'x', section: 'y' }],
		['the page is not a site path', { page: 'https://evil.example/', to: 'x' }],
		['a field is over its length limit', { page: '/', to: 'x'.repeat(2001) }],
	])('rejects the submission when %s', async (_case, fields) => {
		const github = stubGitHub();

		const res = await submit(fields);

		expect(res.status).toBe(400);
		expect(github.calls()).toHaveLength(0);
	});

	test('reports a bad gateway when GitHub refuses the issue', async () => {
		stubGitHub(401);
		vi.spyOn(console, 'error').mockImplementation(() => {});

		const res = await submit({ page: '/', to: 'x' });

		expect(res.status).toBe(502);
	});
});
