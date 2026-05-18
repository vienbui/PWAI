import { Page, expect } from '@playwright/test';

// ─── Credentials ─────────────────────────────────────────────────────────────
export const USER_EMAIL    = 'chloeauto@example.com';
export const USER_PASSWORD = 'Test@123';

/**
 * login
 * ─────
 * Navigates to /login, fills credentials, submits the form,
 * and asserts the "Browse Events" link is visible — confirming a successful
 * authenticated session.
 *
 * @param page  The Playwright Page object for the current test.
 */
export async function login(page: Page): Promise<void> {
  await page.goto('/login');

  // Email — located by its placeholder text
  await page.getByPlaceholder('you@email.com').fill(USER_EMAIL);

  // Password — located by its form label
  await page.getByLabel('Password').fill(USER_PASSWORD);

  // Submit — located by its element id
  await page.locator('#login-btn').click();

  // Confirm login success: "Browse Events" nav link becomes visible
  await expect(page.getByRole('link', { name: 'Browse Events' })).toBeVisible();
}

/**
 * futureDateValue
 * ───────────────
 * Returns an ISO-like datetime string set 30 days in the future,
 * formatted as "YYYY-MM-DDTHH:MM" — compatible with <input type="datetime-local">.
 *
 * Example output: "2026-06-17T10:00"
 */
export function futureDateValue(): string {
  const d = new Date();
  d.setDate(d.getDate() + 30);

  const pad = (n: number): string => String(n).padStart(2, '0');

  const year  = d.getFullYear();
  const month = pad(d.getMonth() + 1);
  const day   = pad(d.getDate());
  const hours = pad(10);   // fixed to 10:00 AM for determinism
  const mins  = pad(0);

  return `${year}-${month}-${day}T${hours}:${mins}`;
}
