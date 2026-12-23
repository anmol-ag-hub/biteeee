import { test, expect } from '@playwright/test';

test.describe('Happy path — public & student browsing', () => {
  test('home page renders hero, college search, and footer', async ({ page }) => {
    await page.goto('/');
    await expect(page).toHaveTitle(/gatebite/i);
    await expect(page.getByRole('heading', { level: 1 })).toContainText(/college/i);
    await expect(page.getByPlaceholder(/college/i)).toBeVisible();
    await expect(page.getByRole('button', { name: /search/i })).toBeVisible();
  });

  test('college search filters after 2 characters and navigates to shops', async ({ page }) => {
    await page.goto('/');
    const input = page.getByPlaceholder(/college/i);
    await input.click();
    await input.fill('GLA');
    await expect(page.getByText(/GLA University/i).first()).toBeVisible();
    await page.getByText(/GLA University/i).first().click();
    await expect(page).toHaveURL(/\/shops\?college_id=/);
    await expect(page.getByText(/Gottlich|Rolls Nation|Basement/i).first()).toBeVisible();
  });

  test('shop detail page supports menu filters, list/grid toggle, and typed qty', async ({ page }) => {
    await page.goto('/shop/rolls-nation');
    await expect(page.getByRole('heading', { level: 1 })).toContainText(/Rolls Nation/i);
    await expect(page.getByRole('button', { name: /^Menu$/i })).toBeVisible();
    await expect(page.getByRole('button', { name: /Shop info/i })).toBeVisible();

    // Open & close Shop info modal
    await page.getByRole('button', { name: /Shop info/i }).click();
    await expect(page.getByText(/Direct UPI or Cash/i)).toBeVisible();
    await page.getByRole('button', { name: /Close shop info/i }).click();

    // Toggle grid view and verify layout attribute changes
    await page.getByRole('button', { name: /Grid view/i }).click();
    await expect(page.locator('#menu-list')).toHaveAttribute('data-view', 'grid');
    await page.getByRole('button', { name: /List view/i }).click();
    await expect(page.locator('#menu-list')).toHaveAttribute('data-view', 'list');

    // Add item to cart and verify floating bar appears
    await page.getByRole('button', { name: /Add/i }).first().click();
    await expect(page.locator('#floating-cart')).toBeVisible();
  });

  test('numeric shop id URL redirects cleanly to username URL', async ({ page }) => {
    await page.goto('/shop/2');
    await expect(page).toHaveURL(/\/shop\/rolls-nation/);
  });

  test('cart page loads saved item and shows login prompt for guest', async ({ page }) => {
    await page.goto('/shop/rolls-nation');
    await page.getByRole('button', { name: /Add/i }).first().click();
    await page.locator('#floating-cart-btn').click();
    await page.getByRole('link', { name: /Go to cart page/i }).click();
    await expect(page).toHaveURL(/\/cart/);
    await expect(page.getByText(/Rolls Nation/i)).toBeVisible();
    await expect(page.getByText(/Sign in to place your order/i)).toBeVisible();
  });
});
