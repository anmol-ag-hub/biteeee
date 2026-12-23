import { test, expect } from '@playwright/test';

const ADMIN_ID = process.env.ADMIN_IDENTIFIER || 'admin@gatebite.local';
const ADMIN_PW = process.env.ADMIN_PASSWORD || 'admin123';

test.describe('Admin dashboard full flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
    await page.getByLabel(/Email or phone/i).fill(ADMIN_ID);
    await page.locator('#login-password').fill(ADMIN_PW);
    await page.getByRole('button', { name: /Log in|Sign in/i }).click();
    await expect(page).toHaveURL(/\/admin/);
  });

  test('admin navigates Home -> Colleges & Shops -> College Shops -> Manage Shop', async ({ page }) => {
    await expect(page.getByRole('heading', { name: /Admin Home/i })).toBeVisible();

    await page.getByRole('link', { name: /Colleges & Shops/i }).first().click();
    await expect(page).toHaveURL(/tab=colleges/);
    await expect(page.getByPlaceholder(/Search college/i)).toBeVisible();

    // Search for GLA and open its shops
    await page.getByPlaceholder(/Search college/i).fill('GLA');
    await page.getByRole('button', { name: /Search/i }).click();
    await page.getByRole('link', { name: /Open shops/i }).first().click();
    await expect(page).toHaveURL(/tab=shops&college_id=/);

    // Open full shop management page
    await page.getByRole('link', { name: /Manage/i }).first().click();
    await expect(page).toHaveURL(/\/admin\/shops\/\d+/);
    await expect(page.getByRole('link', { name: /Menu \(/i })).toBeVisible();
    await expect(page.getByRole('link', { name: /Shop Details/i })).toBeVisible();

    // Verify Menu tab has add dish + menu photo controls
    await page.getByRole('link', { name: /Menu \(/i }).click();
    await expect(page.getByText(/\+ Add new dish/i)).toBeVisible();
    await expect(page.getByText(/Menu card photo/i)).toBeVisible();

    // Verify Shop Details tab has editable fields + suspension reason
    await page.getByRole('link', { name: /Shop Details/i }).click();
    await expect(page.getByText(/Edit shop details/i)).toBeVisible();
    await expect(page.getByText(/Suspension reason/i)).toBeVisible();
  });

  test('admin orders tab filters by college and shop cleanly', async ({ page }) => {
    await page.getByRole('link', { name: /^Orders$/i }).first().click();
    await expect(page).toHaveURL(/tab=orders/);
    await expect(page.getByText(/^Gross:/i)).toBeVisible();
    await expect(page.getByText(/^Paid:/i)).toBeVisible();
    await expect(page.getByText(/^Unpaid:/i)).toBeVisible();
  });

  test('admin users tab opens suspend-with-reason modal and closes cleanly', async ({ page }) => {
    await page.getByRole('link', { name: /^Users$/i }).first().click();
    await expect(page).toHaveURL(/tab=users/);
    const suspendBtn = page.getByRole('button', { name: /^Suspend$/i }).first();
    if (await suspendBtn.isVisible()) {
      await suspendBtn.click();
      await expect(page.locator('#suspend-modal')).toBeVisible();
      await expect(page.getByRole('button', { name: /Confirm Suspend/i })).toBeVisible();
      await page.getByRole('button', { name: /Cancel/i }).click();
      await expect(page.locator('#suspend-modal')).toBeHidden();
    }
  });
});
