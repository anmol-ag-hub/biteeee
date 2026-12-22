import { test, expect } from '@playwright/test';

test.describe('Validation & auth guards', () => {
  test('invalid login shows error message', async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel(/Email or phone/i).fill('nobody@example.com');
    await page.locator('#login-password').fill('wrongpass');
    await page.getByRole('button', { name: /Log in|Sign in/i }).click();
    await expect(page.getByText(/Invalid email\/phone or password/i)).toBeVisible();
  });

  test('protected student, owner, and admin routes redirect guests to login', async ({ page }) => {
    for (const url of ['/profile', '/orders', '/owner/dashboard', '/owner/menu', '/owner/settings', '/admin', '/admin/shops/1']) {
      await page.goto(url);
      await expect(page).toHaveURL(/\/login/);
    }
  });

  test('header logos and back buttons exist consistently on auth and inner pages', async ({ page }) => {
    await page.goto('/login');
    await expect(page.getByRole('link', { name: /gatebite/i }).first()).toBeVisible();
    await expect(page.getByRole('link', { name: /Home/i })).toBeVisible();

    await page.goto('/cart');
    await expect(page.getByRole('link', { name: /gatebite/i }).first()).toBeVisible();
    await expect(page.getByRole('link', { name: /Back/i })).toBeVisible();
  });
});
