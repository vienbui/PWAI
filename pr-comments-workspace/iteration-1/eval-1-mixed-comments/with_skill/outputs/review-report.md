# PR Review Report: #141 — Add booking confirmation email and seat validation

**Repo:** `axon-rto/e2e-platform`
**Branch:** `feature/booking-confirmation` → `main`
**Author:** @dev-alice
**Reviewed:** 2026-05-18
**Assisted by:** Claude (AI-assisted review — human verification required)

---

> 🚨 **This PR has 2 high issue(s) that may require attention before merge.**
> See highlighted items below.

---

## Summary

| Category        | Count |
| --------------- | ----- |
| 🔴 Critical     | 0     |
| 🟠 High         | 2     |
| 🟡 Medium       | 1     |
| 🟢 Low          | 2     |
| 💬 Discussion   | 1     |
| ❓ Questions    | 1     |
| ✅ Auto-fixed   | 0     |
| ⚠️ Conflicts    | 0     |
| **Total**       | 5     |

---

## 🟠 High Findings

### 1. `src/booking/confirmationService.ts:34` — Missing null check on booking object

**Reviewer:** @copilot | **Type:** Bug / Crash

> "Consider adding a null check before accessing `booking.seats`. If `booking` is undefined this will throw a TypeError."

**Why it matters:** If `bookingId` does not match any record, `db.bookings.findById()` likely returns `null` or `undefined`. Accessing `.seats` and `.user.email` on a null object will throw a `TypeError` at runtime, causing the entire request to fail with an unhandled exception. This is a crash path in production.

**Suggested fix:**
```ts
const booking = await db.bookings.findById(bookingId);
if (!booking) throw new Error('Booking not found');
const seats = booking.seats;
const email = booking.user.email;
```

---

### 2. `src/booking/seatValidator.ts:22` — No guard against negative seat count

**Reviewer:** @qa-engineer

> "What happens if `availableSeats` is already 0 when this code runs? I don't see a guard against going negative."

**Why it matters:** If `decrementSeats` is called when `event.availableSeats` is already `0`, the value will go negative (e.g. `-1`, `-2`). This means more bookings can be created than seats exist, leading to over-booking and data corruption. This is the core invariant the PR claims to protect, so its absence is a significant bug.

**Suggested fix:**
```ts
export async function decrementSeats(eventId: string) {
  const event = await db.events.findById(eventId);
  if (event.availableSeats <= 0) {
    throw new Error('No seats available');
  }
  event.availableSeats -= 1;
  await db.events.update(eventId, { availableSeats: event.availableSeats });
}
```

---

## 🟡 Medium Findings

### 1. `src/booking/confirmationService.ts:50` — Inline email send is fragile (no queue)

**Reviewer:** @senior-dev

> "Should we consider using a job queue (e.g. Bull) for sending emails rather than doing it inline in the request handler? If the email service is down, the booking request will fail."

**Suggested improvement:** This is an architectural concern — see the Needs Discussion section below for full context.

---

## 🟢 Low / Style

### 1. `src/booking/confirmationService.ts:1` — Remove unused import `lodash`

**Reviewer:** @copilot

> "Remove unused import `lodash` — it's imported on line 1 but never used in this file."

**Note:** The `lodash` import adds unnecessary bundle weight and will trigger lint warnings (`no-unused-vars` / `@typescript-eslint/no-unused-vars`). Remove the line:
```ts
// Remove this line:
import _ from 'lodash';
```

---

### 2. `src/booking/confirmationService.ts:44` — Rename `tmp` to descriptive variable name

**Reviewer:** @copilot

> "Rename `tmp` to a more descriptive variable name like `emailTemplate` to improve readability."

**Note:** `tmp` is a meaningless name that obscures intent. Replacing it with `emailTemplate` makes the code self-documenting.
```ts
const emailTemplate = buildTemplate(booking);
```

---

## 💬 Needs Discussion

These comments raise architectural or design questions that require team input before action.

### 1. `src/booking/confirmationService.ts:50` — Email delivery reliability: inline vs. job queue

**Reviewer:** @senior-dev

> "Should we consider using a job queue (e.g. Bull) for sending emails rather than doing it inline in the request handler? If the email service is down, the booking request will fail."

**Context:** Moving email dispatch to a job queue (e.g. BullMQ, Bee-Queue) would decouple the booking transaction from the email service's availability. This means a temporary email outage would not roll back or block a booking. However, this is an architectural change that introduces infrastructure dependencies (Redis) and requires decisions about retry policies, idempotency, and observability. This warrants team discussion before implementation. For now, at minimum, wrapping `sendEmail` in a try/catch and logging failures is a lower-risk mitigation.

---

## ❓ Questions for the Author

These are open questions from reviewers that the PR author should address.

1. **@qa-engineer** (`src/booking/seatValidator.ts:22`): "What happens if `availableSeats` is already 0 when this code runs? I don't see a guard against going negative."

---

## Recommended Next Actions

1. **Before merge:** Add the null guard on `booking` in `confirmationService.ts:34` — this is a crash path on invalid booking IDs.
2. **Before merge:** Add a `<= 0` check in `seatValidator.ts:22` to prevent negative seat counts — this directly contradicts the PR's stated goal of preventing over-booking.
3. **Before merge:** Remove the unused `lodash` import and rename `tmp` to `emailTemplate` (low effort, clean up now).
4. **Post-merge:** Discuss the job queue approach with the team and open a follow-up ticket if the decision is to adopt it. In the interim, consider wrapping `sendEmail` in a try/catch to prevent email failures from failing bookings silently.

---

*⚠️ AI-Assisted Review — Human Verification Required*
*This report was generated by Claude and may contain mistakes. Review all suggested changes carefully before applying. You are responsible for the final code decisions.*
