/**
 * Test Suite  : Event Creation & Seat-Count Verification
 * Application : EventHub — https://eventhub.rahulshettyacademy.com
 *
 * Scenario
 * ────────
 * 1.  Login as an existing user.
 * 2.  Create a brand-new event from the admin panel.
 * 3.  Capture the available seat count before booking.
 * 4.  Complete a booking for the new event.
 * 5.  Verify the booking confirmation page.
 * 6.  Verify the booking appears in "My Bookings".
 * 7.  Confirm the seat count has dropped by exactly 1.
 *
 * AI-Assisted QA Phase : Automation (Phase 4 of 5)
 * Derived from         : docs/02-test-cases.md  →  TC-001
 */

import { test, expect } from '@playwright/test';
import { login, futureDateValue } from '../helpers/auth';

// ─── Test constants ───────────────────────────────────────────────────────────
const BASE_URL = 'https://eventhub.rahulshettyacademy.com';

// ─────────────────────────────────────────────────────────────────────────────

test.describe('Event Booking — End-to-End Flow', () => {

  test(
    'Create event → book it → verify seat count drops by 1',
    async ({ page }) => {

      // ── Step 1 : Login ────────────────────────────────────────────────────
      await login(page);


      // ── Step 2 : Create a new event ───────────────────────────────────────
      await page.goto('/admin/events');

      // Unique title — guaranteed not to collide with any pre-existing event
      const eventTitle = `Test Event ${Date.now()}`;

      await page.locator('#event-title-input').fill(eventTitle);
      await page.locator('#admin-event-form textarea').fill(
        'Automated test event created by the AI-QA demo suite.'
      );
      await page.getByLabel('City').fill('San Francisco');
      await page.getByLabel('Venue').fill('AI Conference Center');
      await page.getByLabel('Event Date & Time').fill(futureDateValue());
      await page.getByLabel('Price ($)').fill('100');
      await page.getByLabel('Total Seats').fill('50');

      await page.locator('#add-event-btn').click();

      // Confirm creation toast
      await expect(page.getByText('Event created!')).toBeVisible();


      // ── Step 3 : Find the event card & capture seats ──────────────────────
      await page.goto('/events');

      const allCards = page.getByTestId('event-card');

      // Wait for the page to load (at least the first card visible)
      await expect(allCards.first()).toBeVisible();

      // Filter cards by the unique event title
      const eventCard = allCards.filter({ hasText: eventTitle });
      await expect(eventCard).toBeVisible({ timeout: 5_000 });

      // Read the seat count text — e.g. "45 seats available"
      const seatElement = eventCard.locator(':text("seat")');
      const seatText    = await seatElement.innerText();
      const seatsBeforeBooking = parseInt(seatText.match(/\d+/)![0], 10);

      console.log(`[INFO] Seats before booking: ${seatsBeforeBooking}`);


      // ── Step 4 : Start booking ────────────────────────────────────────────
      await eventCard.getByTestId('book-now-btn').click();


      // ── Step 5 : Fill booking form ────────────────────────────────────────
      // Default ticket quantity should be 1
      await expect(page.locator('#ticket-count')).toHaveText('1');

      await page.getByLabel('Full Name').fill('Chloe Auto');
      await page.locator('#customer-email').fill('chloeauto@example.com');
      await page.getByPlaceholder('+91 98765 43210').fill('+14155550101');

      await page.locator('.confirm-booking-btn').click();


      // ── Step 6 : Verify booking confirmation ─────────────────────────────
      const bookingRefEl = page.locator('.booking-ref').first();
      await expect(bookingRefEl).toBeVisible();

      const bookingRef = (await bookingRefEl.innerText()).trim();
      console.log(`[INFO] Booking reference: ${bookingRef}`);


      // ── Step 7 : Verify in My Bookings ───────────────────────────────────
      await page.getByRole('link', { name: 'View My Bookings' }).click();

      await expect(page).toHaveURL(`${BASE_URL}/bookings`);

      const bookingCards = page.locator('#booking-card');
      await expect(bookingCards.first()).toBeVisible();

      // Find the card that matches our booking reference
      const matchedBookingCard = bookingCards.filter({
        has: page.locator(`.booking-ref:text("${bookingRef}")`),
      });
      await expect(matchedBookingCard).toBeVisible();

      // The card must also contain the event title we created
      await expect(matchedBookingCard).toContainText(eventTitle);


      // ── Step 8 : Verify seat reduction ───────────────────────────────────
      await page.goto('/events');

      const allCardsAfter = page.getByTestId('event-card');
      await expect(allCardsAfter.first()).toBeVisible();

      const eventCardAfter = allCardsAfter.filter({ hasText: eventTitle });
      await expect(eventCardAfter).toBeVisible();

      const seatElementAfter = eventCardAfter.locator(':text("seat")');
      const seatTextAfter    = await seatElementAfter.innerText();
      const seatsAfterBooking = parseInt(seatTextAfter.match(/\d+/)![0], 10);

      console.log(`[INFO] Seats after  booking: ${seatsAfterBooking}`);

      // Core assertion — the seat count must have dropped by exactly 1
      expect(seatsAfterBooking).toBe(seatsBeforeBooking - 1);
    }
  );

});
