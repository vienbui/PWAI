/**
 * Test Suite  : Login Screen — Authentication
 * Application : EventHub — https://eventhub.rahulshettyacademy.com
 *
 * Scenario
 * ────────
 * TC-001  Valid credentials  → authenticated, "Browse Events" visible
 * TC-002  Wrong password     → error message shown, user stays on /login
 * TC-003  Empty email        → form submission blocked
 * TC-004  Empty password     → form submission blocked
 *
 * AI-Assisted QA Phase : Automation (Phase 3 of 3)
 * Derived from         : docs/02-test-cases_login.md
 */

import { test, expect } from '@playwright/test';
import { USER_EMAIL, USER_PASSWORD } from '../helpers/auth';

// ─── Selectors ────────────────────────────────────────────────────────────────
const LOGIN_BTN     = '#login-btn';
const BROWSE_EVENTS = 'Browse Events';

// ─────────────────────────────────────────────────────────────────────────────

test.describe('Login Screen', () => {

  test.beforeEach(async ({ page }) => {
    await page.goto('/login');
  });

  // ── TC-001 ─────────────────────────────────────────────────────────────────
  test('TC-001 | valid credentials → user is authenticated', async ({ page }) => {

    // ── Step A : Fill the login form ──────────────────────────────────────
    await page.getByPlaceholder('you@email.com').fill(USER_EMAIL);
    await page.getByLabel('Password').fill(USER_PASSWORD);
    await page.locator(LOGIN_BTN).click();

    // ── Step B : Assert successful login ──────────────────────────────────
    // Post-login layout renders two "Browse Events" links (a hero CTA with "→"
    // and a nav link). Use exact: true to target the nav link unambiguously.
    await expect(page.getByRole('link', { name: BROWSE_EVENTS, exact: true })).toBeVisible();
    await expect(page).not.toHaveURL(/\/login/);
  });


  // ── TC-002 ─────────────────────────────────────────────────────────────────
  test('TC-002 | wrong password → error shown, login rejected', async ({ page }) => {

    // ── Step A : Fill form with bad credentials ───────────────────────────
    await page.getByPlaceholder('you@email.com').fill(USER_EMAIL);
    await page.getByLabel('Password').fill('wrongpassword');
    await page.locator(LOGIN_BTN).click();

    // ── Step B : Assert login was rejected ────────────────────────────────
    await expect(
      page.getByRole('alert').or(page.locator('.error, .alert, [class*="error"], [class*="alert"]').first())
    ).toBeVisible();

    await expect(page.getByRole('link', { name: BROWSE_EVENTS, exact: true })).not.toBeVisible();
  });


  // ── TC-003 ─────────────────────────────────────────────────────────────────
  test('TC-003 | empty email → submission blocked', async ({ page }) => {

    // ── Step A : Leave email blank, fill password ─────────────────────────
    await page.getByLabel('Password').fill(USER_PASSWORD);
    await page.locator(LOGIN_BTN).click();

    // ── Step B : Assert user stays on login page ──────────────────────────
    await expect(page.getByRole('link', { name: BROWSE_EVENTS, exact: true })).not.toBeVisible();
    await expect(page).toHaveURL(/\/login/);
  });


  // ── TC-004 ─────────────────────────────────────────────────────────────────
  test('TC-004 | empty password → submission blocked', async ({ page }) => {

    // ── Step A : Fill email, leave password blank ─────────────────────────
    await page.getByPlaceholder('you@email.com').fill(USER_EMAIL);
    await page.locator(LOGIN_BTN).click();

    // ── Step B : Assert user stays on login page ──────────────────────────
    await expect(page.getByRole('link', { name: BROWSE_EVENTS, exact: true })).not.toBeVisible();
    await expect(page).toHaveURL(/\/login/);
  });

});
