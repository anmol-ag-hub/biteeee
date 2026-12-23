import { test, expect } from '@playwright/test';

test.describe('Mobile responsive checks', () => {
  test.use({ viewport: { width: 390, height: 844 } });

  test('home page college search box has proper mobile height and no horizontal overflow', async ({ page }) => {
    await page.goto('/');
    const box = await page.locator('#college-input-wrap').boundingBox();
    expect(box?.height).toBeGreaterThanOrEqual(48);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBeFalsy();
  });

  test('shop detail page hero renders full name, back button, and zero horizontal overflow on mobile', async ({ page }) => {
    await page.goto('/shop/rolls-nation');
    await expect(page.getByRole('link', { name: /Back to shops/i })).toBeVisible();
    await expect(page.getByRole('heading', { level: 1 })).toContainText(/Rolls Nation/i);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
    expect(overflow).toBeFalsy();
  });
});
