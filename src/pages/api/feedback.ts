import type { APIRoute } from 'astro';
import { GITHUB_FEEDBACK_TOKEN } from 'astro:env/server';

export const prerender = false;

const REPO = 'arma-reforger-competitive/aegis-posibnyk';
const LABELS = ['feedback', 'needs-triage'];
const MIN_FILL_MS = 3000;

const LIMITS = {
	page: 300,
	pageTitle: 200,
	section: 200,
	from: 2000,
	to: 2000,
	comment: 4000,
} as const;

type Field = keyof typeof LIMITS;
type Feedback = Record<Field, string>;

function parse(form: FormData): Feedback | null {
	if (form.get('website')) return null;
	const openedAt = Number(form.get('openedAt'));
	if (!(openedAt > 0) || Date.now() - openedAt < MIN_FILL_MS) return null;

	const feedback = {} as Feedback;
	for (const [field, max] of Object.entries(LIMITS) as [Field, number][]) {
		const value = String(form.get(field) ?? '').trim();
		if (value.length > max) return null;
		feedback[field] = value;
	}
	if (!feedback.page.startsWith('/')) return null;
	if (!feedback.to && !feedback.comment) return null;
	return feedback;
}

// Readers are anonymous, so a stray "@name" must not ping a GitHub user.
const defuse = (text: string) => text.replaceAll('@', '@\u200b');

const quote = (text: string) =>
	defuse(text)
		.split(/\r?\n/)
		.map((line) => `> ${line}`)
		.join('\n');

function toIssue(f: Feedback, origin: string) {
	const subject = f.to || f.comment;
	const title = `[Відгук] ${f.pageTitle || f.page}: ${subject.slice(0, 60)}${subject.length > 60 ? '…' : ''}`;
	const body = [
		`**Сторінка:** [${defuse(f.pageTitle || f.page)}](${origin}${f.page})`,
		f.section && `**Розділ:** ${defuse(f.section)}`,
		f.from && `**Було:**\n${quote(f.from)}`,
		f.to && `**Має бути:**\n${quote(f.to)}`,
		f.comment && `**Коментар:**\n${quote(f.comment)}`,
		'---\n_Надіслано анонімно через віджет відгуків на сайті._',
	]
		.filter(Boolean)
		.join('\n\n');
	return { title: defuse(title), body, labels: LABELS };
}

export const POST: APIRoute = async ({ request }) => {
	const feedback = parse(await request.formData());
	if (!feedback) return new Response(null, { status: 400 });

	const res = await fetch(`https://api.github.com/repos/${REPO}/issues`, {
		method: 'POST',
		headers: {
			Accept: 'application/vnd.github+json',
			Authorization: `Bearer ${GITHUB_FEEDBACK_TOKEN}`,
			'X-GitHub-Api-Version': '2022-11-28',
		},
		body: JSON.stringify(toIssue(feedback, new URL(request.url).origin)),
	});
	if (!res.ok) {
		console.error('GitHub issue create failed', res.status, await res.text());
		return new Response(null, { status: 502 });
	}
	return new Response(null, { status: 201 });
};
