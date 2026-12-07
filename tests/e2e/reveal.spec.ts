import { expect, test } from '@playwright/test';

const base = '/26Q3_research_methodology';
test('interactive presentation and PDF remain linked and usable', async ({ page, request }) => {
  await page.goto(`${base}/`);
  await page.getByRole('link', { name: 'Abrir versão interativa · Reveal.js' }).click();
  await expect(page.locator('.slides > section')).toHaveCount(17);
  const pdf = page.getByRole('link', { name: 'Abrir PDF para comparação', exact: true });
  await expect(pdf).toHaveAttribute('href', '../../documents/works/apresentacao-pre-projeto.pdf');
  const response = await request.get(new URL((await pdf.getAttribute('href'))!, page.url()).href);
  expect(response.status()).toBe(200);
  expect((await response.body()).subarray(0, 5).toString()).toBe('%PDF-');
  await page.goto(`${base}/slides/pre-projeto/#/7`);
  await page.locator('[data-demo="rf"] [data-select-day="3"]').click();
  await expect(page.locator('[data-demo="rf"] .fixed')).toHaveCount(4);
  await expect(page.locator('[data-demo="rf"] .relaxed')).toHaveCount(2);
  await page.goto(`${base}/slides/pre-projeto/#/8`);
  await page.locator('[data-demo="fo"] [data-select-day="4"]').click();
  await expect(page.locator('[data-demo="fo"] .fixed')).toHaveCount(6);
  await expect(page.locator('[data-demo="fo"] .relaxed')).toHaveCount(0);
  await page.goto(`${base}/slides/pre-projeto/#/14`);
  await page.locator('[data-flow-next]').click();
  await expect(page.locator('[data-flow-status]')).toHaveText('Problema dos cartões');
  await page.getByRole('button', { name: 'Abrir as quatro condições convencionais' }).click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await expect(page.locator('#conditions-dialog dt')).toHaveCount(4);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).not.toBeVisible();
});
