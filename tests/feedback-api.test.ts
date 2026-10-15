import { afterEach, describe, expect, test, vi } from 'vite-plus/test';
import { POST } from '../src/pages/api/feedback';

const ORIGIN = 'https://posibnyk.example';

const VALID = {
	page: '/roli/serzhant/',
	pageTitle: 'Сержант',
	section: 'Обовʼязки',
	from: 'TL веде бій',
	to: 'TL веде бій у відділеннях 4-5',
	comment: 'Так домовились на AAR після гри',
};

function submit(overrides: Record<string, string> = {}) {
	const form = new FormData();
	form.set('openedAt', String(Date.now() - 10_000));
	for (const [key, value] of Object.entries({ ...VALID, ...overrides })) form.set(key, value);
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

		const res = await submit();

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
				'**Коментар:**\n> Так домовились на AAR після гри',
				'---\n_Надіслано анонімно через віджет відгуків на сайті._',
			].join('\n\n'),
		});
	});

	test('authenticates to GitHub with the server token', async () => {
		const github = stubGitHub();

		await submit();

		expect(new Headers(github.calls()[0]![1].headers).get('Authorization')).toBe(
			'Bearer test-token',
		);
	});

	test('titles the issue with the page path when there is no page title', async () => {
		const github = stubGitHub();

		await submit({ pageTitle: '' });

		expect(github.sentIssue().title).toBe(
			'[Відгук] /roli/serzhant/: TL веде бій у відділеннях 4-5',
		);
	});

	test('cuts a long title subject to 60 characters', async () => {
		const github = stubGitHub();

		await submit({ to: 'а'.repeat(61) });

		expect(github.sentIssue().title).toBe(`[Відгук] Сержант: ${'а'.repeat(60)}…`);
	});

	test('quotes every line of multi-line text', async () => {
		const github = stubGitHub();

		await submit({ to: 'рядок 1\nрядок 2' });

		expect(github.sentIssue().body).toContain('**Має бути:**\n> рядок 1\n> рядок 2');
	});

	test('does not let anonymous text mention GitHub users', async () => {
		const github = stubGitHub();

		await submit({
			pageTitle: '@team',
			section: '@a',
			from: '@b',
			to: '@c',
			comment: '@dima, поясни це новачкам',
		});

		const { title, body } = github.sentIssue();
		expect(`${title}\n${body}`).not.toMatch(/@\w/);
	});

	test('accepts an explanation of exactly 20 characters', async () => {
		stubGitHub();

		const res = await submit({ comment: 'а'.repeat(20) });

		expect(res.status).toBe(201);
	});

	test.each([
		['the honeypot is filled', { website: 'spam.example' }],
		['it was sent under 3 seconds after opening', { openedAt: String(Date.now() - 1000) }],
		['the open time is missing', { openedAt: '' }],
		['the section is empty', { section: ' ' }],
		['the current text is empty', { from: '' }],
		['the new text is empty', { to: '' }],
		['the explanation is empty', { comment: '' }],
		['the explanation is under 20 characters', { comment: 'а'.repeat(19) }],
		['the explanation is 20 characters only with padding', { comment: `  ${'а'.repeat(18)}  ` }],
		['the page is not a site path', { page: 'https://evil.example/' }],
		['a field is over its length limit', { to: 'x'.repeat(2001) }],
	])('rejects the submission when %s', async (_case, overrides) => {
		const github = stubGitHub();

		const res = await submit(overrides);

		expect(res.status).toBe(400);
		expect(github.calls()).toHaveLength(0);
	});

	test('reports a bad gateway when GitHub refuses the issue', async () => {
		stubGitHub(401);
		vi.spyOn(console, 'error').mockImplementation(() => {});

		const res = await submit();

		expect(res.status).toBe(502);
	});
});
