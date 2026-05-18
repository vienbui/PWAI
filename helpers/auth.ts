import { Page, expect } from '@playwright/test';

export const USER_EMAIL    = 'chloeauto@example.com';
export const USER_PASSWORD = 'Test@123';

/**
 * login
 * ─────
 * Navigates to /login, fills valid credentials, submits the form,
 * and asserts the "Browse Events" link is visible — confirming a successful
 * authenticated session.
 *
 * @param page  The Playwright Page object for the current test.
 */
export async function login(page: Page): Promise<void> {
  await page.goto('/login');

  await page.getByPlaceholder('you@email.com').fill(USER_EMAIL);
  await page.getByLabel('Password').fill(USER_PASSWORD);
  await page.locator('#login-btn').click();

  await expect(page.getByRole('link', { name: 'Browse Events', exact: true })).toBeVisible();
}
