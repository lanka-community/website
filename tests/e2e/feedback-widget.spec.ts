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
const isOpen = (page: Page) =>
	page.locator('dialog[aria-labelledby=fb-heading]').evaluate((d: HTMLDialogElement) => d.open);

test.describe('selection button', () => {
	test('offers an edit for selected article text and prefills the form with it', async ({
		page,
	}) => {
		await page.goto('/fokusy/80-20/');

		await dragSelect(page, 'Зараз офіцери на Aegis');
		await pin(page).click();

		await expect(form(page).getByLabel('Було')).toHaveValue(/^Зараз офіцери на Aegis/);
		await expect(form(page).getByLabel('Розділ')).toHaveValue('Проблема');
	});

	test('appears for a selection across several paragraphs', async ({ page }) => {
		await page.goto('/');

		await dragSelect(page, 'Це не збірка правил', 'Посібник дає спільну мову');

		await expect(pin(page)).toBeVisible();
	});

	test('stays hidden for text outside the article', async ({ page }) => {
		await page.goto('/fokusy/80-20/');

		await dragSelect(page, page.locator('starlight-toc h2'));
		await page.waitForTimeout(400);

		await expect(pin(page)).toBeHidden();
	});

	test('disappears when the selection is cleared', async ({ page }) => {
		await page.goto('/fokusy/80-20/');
		await dragSelect(page, 'Зараз офіцери на Aegis');
		await expect(pin(page)).toBeVisible();

		await page.getByRole('heading', { name: 'Фокус 2: 80/20' }).click();

		await expect(pin(page)).toBeHidden();
	});
});

test.describe('feedback form', () => {
	test.beforeEach(async ({ page }) => {
		await page.goto('/fokusy/80-20/');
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

	test('sends the edit with the page it was made on, thanks the reader and closes', async ({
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

		await form(page).getByLabel('Має бути').fill('Новий текст');
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		await expect(form(page).getByRole('status')).toHaveText('Дякуємо! Правку передано редакторам.');
		expect(sent?.get('page')).toBe('/fokusy/80-20/');
		expect(sent?.get('pageTitle')).toBe('Фокус 2: 80/20');
		expect(sent?.get('to')).toBe('Новий текст');
		await expect.poll(() => isOpen(page)).toBe(false);
	});

	test('keeps the text and asks to retry when sending fails', async ({ page }) => {
		await page.route('/api/feedback', (route) => route.fulfill({ status: 502 }));

		await form(page).getByLabel('Має бути').fill('Новий текст');
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		await expect(form(page).getByRole('status')).toHaveText(
			'Не вдалося надіслати. Спробуйте ще раз.',
		);
		await expect(form(page).getByLabel('Має бути')).toHaveValue('Новий текст');
		expect(await isOpen(page)).toBe(true);
	});

	test('asks for new text or a comment before sending', async ({ page }) => {
		let requests = 0;
		await page.route('/api/feedback', (route) => {
			requests++;
			return route.fulfill({ status: 201 });
		});

		await form(page).getByLabel('Було').fill('Старий текст');
		await form(page).getByRole('button', { name: 'Надіслати' }).click();

		await expect(form(page).getByRole('status')).toHaveText('Заповніть «Має бути» або «Коментар».');
		expect(requests).toBe(0);
	});
});
