import { expect, test, type Locator, type Page } from '@playwright/test';

async function dragSelect(page: Page, from: string | Locator, to: string | Locator = from) {
	const at = (target: string | Locator) =>
		typeof target === 'string' ? page.getByText(target).first() : target;
	const start = (await at(from).boundingBox())!;
	const end = (await at(to).boundingBox())!;
	await page.mouse.move(start.x + 2, start.y + 8);
	await page.mouse.down();
	await page.mouse.move(end.x + end.width - 4, end.y + end.height - 8, { steps: 10 });
	await page.mouse.up();
	expect(await page.evaluate(() => getSelection()?.toString().trim())).not.toBe('');
}

const form = (page: Page) => page.getByRole('dialog', { name: 'Запропонувати правку' });
const pin = (page: Page) => page.locator('.fb-pin');
const toast = (page: Page) => page.locator('.fb-toast');
const isOpen = (page: Page) =>
	page.locator('dialog[aria-labelledby=fb-heading]').evaluate((d: HTMLDialogElement) => d.open);

async function fillValid(page: Page) {
	await form(page).getByLabel('Розділ').fill('Проблема');
	await form(page).getByLabel('Було').fill('Старий текст');
	await form(page).getByLabel('Має бути').fill('Новий текст');
	await form(page).getByLabel('Коментар').fill('Так домовились на AAR після гри');
}

function countRequests(page: Page) {
	let requests = 0;
	void page.route('/api/feedback', (route) => {
		requests++;
		return route.fulfill({ status: 201 });
	});
	return () => requests;
}

async function expectTopRight(page: Page) {
	const box = (await toast(page).boundingBox())!;
	const viewport = page.viewportSize()!;
	expect(box.x + box.width).toBeGreaterThan(viewport.width - 40);
	expect(box.y).toBeLessThan(120);
}

test.describe('selection button', () => {
	test('offers an edit for selected article text and prefills the form with it', async ({
		page,
	}) => {
		await page.goto('/pryntsypy/80-20/');

		await dragSelect(page, 'Часто SL грають як стрільці з рацією');
		await pin(page).click();

		await expect(form(page).getByLabel('Було')).toHaveValue(
			/^Часто SL грають як стрільці з рацією/,
		);
		await expect(form(page).getByLabel('Розділ')).toHaveValue('Проблема');
	});

	test('appears for a selection across several paragraphs', async ({ page }) => {
		await page.goto('/');

		const paragraphs = page.locator('.sl-markdown-content > p');
		await dragSelect(page, paragraphs.nth(0), paragraphs.nth(1));

		await expect(pin(page)).toBeVisible();
	});

	test('stays hidden for text outside the article', async ({ page }) => {
		await page.goto('/pryntsypy/80-20/');

		await dragSelect(page, page.locator('starlight-toc h2'));
		await page.waitForTimeout(400);

		await expect(pin(page)).toBeHidden();
	});

	test('disappears when the selection is cleared', async ({ page }) => {
		await page.goto('/pryntsypy/80-20/');
		await dragSelect(page, 'Часто SL грають як стрільці з рацією');
		await expect(pin(page)).toBeVisible();

		await page.getByRole('heading', { name: '80/20' }).click();

		await expect(pin(page)).toBeHidden();
	});
});

test.describe('feedback form', () => {
	test.beforeEach(async ({ page }) => {
		await page.goto('/pryntsypy/80-20/');
		await page.getByRole('button', { name: 'Запропонувати правку' }).first().click();
		await expect(form(page)).toBeVisible();
	});

	test('closes on a click outside it', async ({ page }) => {
		await page.mouse.click(10, 450);

		expect(await isOpen(page)).toBe(false);
	});

	test('stays open on a click inside it, even at its edge', async ({ page }) => {
		const box = (await form(page).boundingBox())!;
		await page.mouse.click(box.x + 3, box.y + 3);

		expect(await isOpen(page)).toBe(true);
	});

	test('stays open when a drag starts in a field and ends outside', async ({ page }) => {
		const field = (await form(page).getByLabel('Має бути').boundingBox())!;
		await page.mouse.move(field.x + 10, field.y + 10);
		await page.mouse.down();
		await page.mouse.move(5, 5, { steps: 5 });
		await page.mouse.up();

		expect(await isOpen(page)).toBe(true);
	});

	test('sends the edit with the page it was made on, closes and confirms in a corner notification', async ({
		page,
	}) => {
		let sent: URLSearchParams | undefined;
		await page.route('/api/feedback', async (route) => {
			const req = route.request();
			const fields = new Map<string, string>();
			const raw = req.postDataBuffer()!.toString();
			for (const m of raw.matchAll(/name="(\w+)"\r\n\r\n([\s\S]*?)\r\n--/g))
				fields.set(m[1]!, m[2]!);
			sent = new URLSearchParams([...fields]);
			await route.fulfill({ status: 201 });
		});

		await fillValid(page);
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		await expect(toast(page)).toHaveText('Дякуємо! Правку передано редакторам.');
		await expectTopRight(page);
		expect(await isOpen(page)).toBe(false);
		expect(sent?.get('page')).toBe('/pryntsypy/80-20/');
		expect(sent?.get('pageTitle')).toBe('80/20');
		expect(sent?.get('to')).toBe('Новий текст');
	});

	test('keeps the form and text and reports the failure in a corner notification', async ({
		page,
	}) => {
		await page.route('/api/feedback', (route) => route.fulfill({ status: 502 }));

		await fillValid(page);
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		await expect(toast(page)).toHaveText('Не вдалося надіслати. Спробуйте ще раз.');
		await expectTopRight(page);
		await expect(form(page).getByLabel('Має бути')).toHaveValue('Новий текст');
		expect(await isOpen(page)).toBe(true);
	});

	test('hides the notification by itself after a few seconds', async ({ page }) => {
		await page.route('/api/feedback', (route) => route.fulfill({ status: 201 }));

		await fillValid(page);
		await form(page).getByRole('button', { name: 'Надіслати' }).click();
		await expect(toast(page)).toBeVisible();

		await expect(toast(page)).toBeHidden({ timeout: 6000 });
	});

	test('does not send until every field is filled', async ({ page }) => {
		const requests = countRequests(page);

		await form(page).getByLabel('Має бути').fill('Новий текст');
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		for (const label of ['Розділ', 'Було', 'Коментар'])
			expect(
				await form(page)
					.getByLabel(label)
					.evaluate((f: HTMLTextAreaElement) => f.validity.valueMissing),
			).toBe(true);
		expect(await isOpen(page)).toBe(true);
		expect(requests()).toBe(0);
	});

	test('does not send an explanation shorter than 20 characters', async ({ page }) => {
		const requests = countRequests(page);

		await fillValid(page);
		await form(page).getByLabel('Коментар').fill('а'.repeat(19));
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		expect(
			await form(page)
				.getByLabel('Коментар')
				.evaluate((f: HTMLTextAreaElement) => f.validity.tooShort),
		).toBe(true);
		expect(requests()).toBe(0);
	});

	test('tells the reader the explanation needs at least 20 characters', async ({ page }) => {
		await expect(form(page).getByLabel('Коментар')).toHaveAttribute('placeholder', /20 символів/);
	});
});
