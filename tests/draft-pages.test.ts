import { expect, test } from 'vite-plus/test';
import { confirmedSidebar, findDrafts, isDraftLink } from '../src/plugins/draft-pages';

test('every page that is not confirmed is a draft', () => {
	expect(findDrafts(['index', 'roli/sl', 'roli/pl'], ['index', 'roli/sl'])).toEqual(
		new Set(['roli/pl']),
	);
});

test('a confirmed page without a file is an error that names the page', () => {
	expect(() => findDrafts(['index'], ['index', 'roli/typo'])).toThrow(/do not exist: roli\/typo/);
});

test.each([
	['/roli/pl/', true],
	['/roli/pl/#до-гри', true],
	['/roli/sl/', false],
	['/roli/typo/', false],
	['https://example.com/roli/pl/', false],
	['#до-гри', false],
])('a link to %s goes to a draft: %s', (href, expected) => {
	expect(isDraftLink(href, new Set(['roli/pl']))).toBe(expected);
});

test('the menu loses a category only when all its pages are drafts', () => {
	const start = { label: 'Start', items: [{ label: 'Home', slug: 'index' }] };
	const roles = { label: 'Roles', items: [{ autogenerate: { directory: 'roli' } }] };
	const lessons = { label: 'Lessons', items: [{ autogenerate: { directory: 'uroky' } }] };

	expect(confirmedSidebar([start, roles, lessons], ['index', 'roli/sl'])).toEqual([start, roles]);
});
