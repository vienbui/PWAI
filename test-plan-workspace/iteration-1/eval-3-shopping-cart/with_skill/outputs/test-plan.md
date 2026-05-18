# Test Plan — E-Commerce Shopping Cart

This test plan covers QA verification of the shopping cart feature for an online retail platform. It encompasses all cart-related functionality from item addition through checkout, including guest and registered user workflows, coupon application, and cart persistence. The plan is intended for QA engineers, developers, and product stakeholders and is written against the requirements defined in `req-shopping-cart.md` (version reviewed: 2026-05-18).

---

## 2. Scope

### In Scope

- **REQ-001 — Add to Cart**: "Add to Cart" button behavior on product pages, quantity incrementing logic, max quantity enforcement (10 units or available stock), header badge count update.
- **REQ-002 — View Cart**: Cart page at `/cart`, display of product image/name/unit price/quantity/line total/order total, empty-cart state.
- **REQ-003 — Update Quantity**: Inline +/- controls and direct quantity input, item removal at quantity 0, stock-cap enforcement with inline warning.
- **REQ-004 — Apply Coupon Code**: Coupon input and apply flow, valid coupon discount rendering, invalid/expired coupon error message, single-coupon-at-a-time rule.
- **REQ-005 — Checkout (Registered Users Only)**: Guest redirect to login/register and return to cart, four-step checkout flow (Review → Shipping → Payment → Confirm), order confirmation display (order ID, confirmation email, cart cleared), atomic stock decrement.
- **REQ-006 — Cart Merge on Login**: Quantity summation (capped at max), new-item addition, merge notification message.
- **Non-Functional**: Response time ≤ 500 ms for add/remove/update operations; cart capacity of up to 50 distinct line items; guest cart cookie attributes (HttpOnly, Secure).
- **Guest persistence**: Local-storage cart persists for 7 days.
- **Registered user persistence**: Cart synced across devices and sessions.

### Out of Scope

- Third-party payment gateway integration (e.g., Stripe, PayPal internals) — only the hand-off to and return from the payment provider is verified.
- Post-checkout order management (order history, returns, refunds) — outside cart feature boundary.
- Email delivery infrastructure — confirmation email sending is verified at the API/trigger level, not inbox delivery.
- Mobile native apps — requirements reference a web platform; native iOS/Android are not mentioned.
- Accessibility (WCAG) audits — not addressed in the requirements; should be added as a separate workstream.
- Load/stress testing beyond the 50-item and 500 ms NFR — full performance benchmarking is a separate engagement.

---

## 3. Risk Analysis

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| Race condition when two tabs/sessions add the last unit of stock simultaneously | Medium | High | Test concurrent add-to-cart requests; verify atomic stock decrement (REQ-005) covers pre-checkout stock checks too |
| Cart merge logic produces quantities exceeding the 10-unit cap | Medium | High | Dedicated boundary tests for merge scenarios (REQ-006); confirm cap is enforced server-side, not just client-side |
| Coupon discount applied before or after tax/shipping is unspecified | High | Medium | Flagged ambiguity — requirements do not define discount calculation order; obtain clarification and add tests once confirmed |
| Guest local-storage cart expiry not enforced consistently across browsers | Medium | Medium | Test 7-day expiry in Chrome, Firefox, and Safari; verify stale-cart cleanup on page load |
| Guest checkout redirect loses cart state (redirect loop or empty cart on return) | Medium | High | End-to-end test: add items as guest → attempt checkout → log in → verify cart intact on return |
| Stock level not decremented atomically on payment failure/timeout | Low | High | Simulate payment timeout; verify stock is not decremented if order is not confirmed |
| Coupon field accepts SQL/XSS injection strings | Low | High | Negative tests with malicious coupon strings; verify server-side sanitization |
| Order total recalculation not triggered after quantity update + coupon combo | Medium | Medium | Combinatorial tests: update quantity while coupon is applied; verify all totals refresh |

---

## 4. Test Strategy

### Testing Types

- **Smoke**: Verify the critical path (add item → view cart → checkout as registered user) works end-to-end before each deployment to catch build-breaking regressions quickly.
- **Functional**: Core coverage for every requirement — happy paths, alternate flows, and explicit acceptance criteria from the requirements doc.
- **Negative / Error Path**: Coupon codes (invalid, expired, second coupon attempt), quantity inputs (0, negative, above stock, non-numeric), guest checkout redirect, and stock-exceeded scenarios.
- **Boundary**: Quantity boundaries (1, 10, stock limit, stock limit + 1); cart capacity (50-item limit); 7-day guest cart expiry edge; merge quantity summing at the cap.
- **Integration**: Cart merge on login (local storage ↔ server account cart); header badge sync after cart mutations; checkout flow cross-step state consistency; confirmation email trigger.
- **Performance (NFR)**: Measure p95 response time for add/remove/update under normal load to confirm ≤ 500 ms; test cart page render with 50 line items.
- **Security**: Guest cookie flags (HttpOnly, Secure); coupon input sanitization; ensure cart data of user A cannot be accessed by user B.

Regression testing will be automated for P0/P1 scenarios using the project's existing end-to-end framework; P2/P3 scenarios may remain manual initially.

### Priority of Testing

1. P0 — Add to cart, view cart, checkout happy path (revenue-critical path)
2. P1 — Update quantity, cart merge on login, guest redirect
3. P2 — Coupon application, persistence (guest 7-day, cross-device)
4. P3 — Edge cases, NFR measurements, security hardening checks

### Environment

Tests will run against the **staging environment** configured with production-parity data (anonymized product catalogue, simulated stock levels). A dedicated test payment sandbox account will be used for checkout flows.

### Test Data Strategy

- Maintain a seed script that creates: products with known stock levels (e.g., stock = 1, stock = 5, stock = 10, stock = 0/out-of-stock), at least one valid coupon, one expired coupon, and one coupon with a percentage discount vs. a fixed discount.
- Guest sessions use fresh browser profiles (no pre-existing local storage) for isolation.
- Registered test accounts: one with an empty account cart, one with pre-existing items matching guest cart items (for merge tests).

### Tools

- End-to-end: Playwright (existing project stack assumed)
- API-level tests: Jest + supertest for cart mutation endpoints
- Performance: k6 for NFR response-time checks
- Cookie inspection: Browser DevTools / Playwright `context.cookies()`

---

## 5. Entry & Exit Criteria

### Entry Criteria

- Shopping cart feature branch deployed to staging and passing CI build checks.
- Product catalogue seed data loaded (including products with varied stock levels: in-stock, low-stock = 1, out-of-stock).
- Coupon codes seeded: at least one valid (percentage), one valid (fixed), one expired, one already-used.
- Test accounts created: guest-only browser profile, registered user with empty cart, registered user with pre-existing cart items.
- Payment sandbox configured and reachable from staging.
- All P0 blocker bugs from prior cycles resolved.

### Exit Criteria

- 100% of P0 test scenarios passed with no open defects.
- 100% of P1 test scenarios passed, or all open defects triaged and accepted by product owner.
- No open P0 or P1 severity defects; P2 defects documented with agreed resolution timeline.
- Traceability matrix shows ✅ Full coverage for all requirements (or ⚠️ Partial with documented justification).
- NFR scenarios (500 ms response time, 50-item cart) verified and within threshold.
- QA sign-off documented and communicated to release manager.

---

## 6. Test Scenarios

### REQ-001: Add to Cart

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-001 | Click "Add to Cart" on a product page with stock ≥ 1 (item not yet in cart) | Functional | P0 | Item added with quantity 1; header badge increments by 1 immediately |
| TS-002 | Click "Add to Cart" on a product already in cart (quantity < 10 and < stock) | Functional | P0 | Existing line item quantity increments by 1; badge updates |
| TS-003 | Click "Add to Cart" when item is already at quantity 10 (stock > 10) | Boundary | P1 | Quantity stays at 10; error or info message shown indicating max reached |
| TS-004 | Click "Add to Cart" when item is already at max available stock (stock < 10, quantity = stock) | Boundary | P1 | Quantity stays at stock limit; inline warning shown |
| TS-005 | Click "Add to Cart" on an out-of-stock product | Negative | P1 | Button is disabled or not present; item cannot be added |
| TS-006 | Click "Add to Cart" as a guest user — verify local storage updated | Functional | P1 | Item written to local storage; badge updates without login |
| TS-007 | Header badge shows correct aggregated item count after multiple distinct products added | Functional | P1 | Badge displays total unit count (sum of all line item quantities) |

### REQ-002: View Cart

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-008 | Navigate to /cart with one or more items in cart | Functional | P0 | Each line item shows product image, name, unit price, editable quantity, line total; order total displayed |
| TS-009 | Navigate to /cart with no items | Functional | P1 | Page shows "Your cart is empty" message with a link to continue shopping |
| TS-010 | Line total reflects unit price × quantity for each item | Functional | P0 | Line total = unit price × quantity; recalculates if quantity changes |
| TS-011 | Order total equals sum of all line totals (no coupon) | Functional | P0 | Order total matches sum of all line totals |
| TS-012 | Cart page loads within 500 ms with 1 line item | Performance | P2 | Page response ≤ 500 ms (measured at API level) |
| TS-013 | Cart page loads with 50 distinct line items | Performance | P2 | All 50 items rendered correctly; page responds within reasonable time |

### REQ-003: Update Quantity

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-014 | Click "+" button to increment quantity (current qty < 10 and < stock) | Functional | P0 | Quantity increments by 1; line total and order total update |
| TS-015 | Click "-" button to decrement quantity (current qty > 1) | Functional | P0 | Quantity decrements by 1; totals update |
| TS-016 | Click "-" button when quantity is 1 | Functional | P1 | Item is removed from cart; totals recalculate; cart may show empty state |
| TS-017 | Type 0 directly into quantity field and confirm | Functional | P1 | Item removed from cart |
| TS-018 | Type a valid quantity (e.g., 5) directly into quantity field | Functional | P0 | Quantity updates to 5; line total and order total recalculate |
| TS-019 | Type a quantity exceeding available stock | Boundary | P1 | Quantity capped at max available stock; inline warning displayed |
| TS-020 | Type a quantity of 11 (exceeds 10-unit max, stock > 10) | Boundary | P1 | Quantity capped at 10; inline warning or validation message shown |
| TS-021 | Type a negative number into quantity field | Negative | P2 | Input rejected or treated as 0 (item removal); no negative quantities stored |
| TS-022 | Type a non-numeric value (e.g., "abc") into quantity field | Negative | P2 | Input rejected; quantity reverts to previous valid value |
| TS-023 | Remove item using explicit "Remove" link/button | Functional | P1 | Item removed from cart; totals recalculate |
| TS-024 | Update quantity and verify cart response time ≤ 500 ms | Performance | P2 | API response for quantity update ≤ 500 ms |

### REQ-004: Apply Coupon Code

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-025 | Enter a valid percentage-discount coupon and click "Apply" | Functional | P1 | Discount shown as a separate line item (e.g., "SAVE10 -$X"); order total recalculated correctly |
| TS-026 | Enter a valid fixed-amount coupon and click "Apply" | Functional | P1 | Fixed discount deducted; order total reflects correct reduced amount |
| TS-027 | Enter an invalid coupon code and click "Apply" | Negative | P1 | Error message: "Invalid or expired coupon code" displayed; total unchanged |
| TS-028 | Enter an expired coupon code and click "Apply" | Negative | P1 | Error message: "Invalid or expired coupon code" displayed; total unchanged |
| TS-029 | Attempt to apply a second coupon while one is already applied | Negative | P1 | Second coupon rejected; existing coupon and discount remain; error or info message shown |
| TS-030 | Remove applied coupon (if UI supports it) and verify total reverts | Functional | P2 | Discount line item removed; order total restores to pre-coupon amount |
| TS-031 | Update item quantity after coupon applied — verify discount recalculates | Integration | P1 | Discount amount recalculates against new subtotal; order total is consistent |
| TS-032 | Enter coupon code with SQL injection string (e.g., `' OR 1=1--`) | Security | P2 | Input sanitized; no server error; "Invalid or expired coupon code" returned |
| TS-033 | Enter coupon code with XSS string (e.g., `<script>alert(1)</script>`) | Security | P2 | Script not executed; input treated as invalid coupon string |

### REQ-005: Checkout (Registered Users Only)

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-034 | Registered user clicks "Checkout" with items in cart | Smoke | P0 | Proceeds to checkout Review step |
| TS-035 | Guest user clicks "Checkout" | Functional | P0 | Redirected to login/register page; after successful login, returned to cart with items intact |
| TS-036 | Guest completes login after checkout redirect — cart items preserved | Integration | P0 | Cart items from guest session present in cart after redirect back |
| TS-037 | Complete Review → Shipping Address → Payment → Confirm steps successfully | Functional | P0 | Order placed; order ID displayed on confirmation page |
| TS-038 | Confirmation email triggered on successful order placement | Integration | P1 | Email send event triggered (verified at API/log level); contains expected order ID |
| TS-039 | Cart is cleared after successful order confirmation | Functional | P0 | Cart is empty after order confirmed; header badge shows 0 |
| TS-040 | Stock levels decremented after successful order | Integration | P0 | Product stock reduced by ordered quantity; reflected in product page and subsequent add-to-cart attempts |
| TS-041 | Simulate payment failure — verify stock NOT decremented | Negative | P0 | Stock unchanged; order not created; user shown payment failure message |
| TS-042 | Attempt checkout with empty cart | Negative | P1 | Checkout button disabled or user shown "Your cart is empty"; cannot proceed |
| TS-043 | Navigate back from Shipping step to Review step — data preserved | Functional | P2 | Review step data still intact; no duplicate items added |
| TS-044 | Checkout with item that goes out of stock between add-to-cart and order placement | Negative | P1 | User notified that item is no longer available; order not placed; cart updated |

### REQ-006: Cart Merge on Login

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-045 | Guest has items in local cart → logs in → account cart is empty | Functional | P1 | All guest items transferred to account cart; merge notification shown |
| TS-046 | Guest has Item A (qty 3) → logs in → account cart has Item A (qty 5) | Functional | P1 | Item A quantity becomes 8 (3+5); merge notification shown |
| TS-047 | Guest has Item A (qty 7) → logs in → account cart has Item A (qty 6): sum exceeds 10-unit cap | Boundary | P1 | Item A quantity capped at 10; inline or merge notification reflects cap |
| TS-048 | Guest has Item B (not in account cart) → logs in | Functional | P1 | Item B added to account cart; merge notification shown |
| TS-049 | Guest has no items in local cart → logs in | Functional | P2 | No merge notification; account cart unchanged |
| TS-050 | Merge notification message text matches spec: "Your cart has been updated with items from your previous session." | Functional | P2 | Exact message text displayed after merge |
| TS-051 | Guest cart (local storage) is cleared after successful merge on login | Functional | P2 | Local storage cart entry removed after merge; no duplication on subsequent logout/login |

### Guest Cart Persistence & Security

| ID | Scenario | Type | Priority | Expected Result |
|----|----------|------|----------|-----------------|
| TS-052 | Guest adds items; returns to site within 7 days | Functional | P1 | Cart items still present in local storage and displayed in cart |
| TS-053 | Guest adds items; returns to site after 7 days | Boundary | P1 | Cart is empty; expired local storage entry cleared |
| TS-054 | Inspect guest cart cookie — verify HttpOnly flag is set | Security | P1 | Cookie has HttpOnly attribute; not accessible via JavaScript |
| TS-055 | Inspect guest cart cookie — verify Secure flag is set | Security | P1 | Cookie has Secure attribute; transmitted over HTTPS only |
| TS-056 | Registered user cart persists across two different browsers/devices | Functional | P2 | Items added in Browser A appear in Browser B after login |

---

## 7. Traceability Matrix

| Requirement ID / Description | Test Scenario IDs | Coverage |
|------------------------------|-------------------|----------|
| REQ-001: Add to Cart (button, increment, max qty, badge update) | TS-001, TS-002, TS-003, TS-004, TS-005, TS-006, TS-007 | ✅ Full |
| REQ-002: View Cart (fields, empty state, totals) | TS-008, TS-009, TS-010, TS-011, TS-012, TS-013 | ✅ Full |
| REQ-003: Update Quantity (+/- buttons, direct input, remove at 0, stock cap warning) | TS-014, TS-015, TS-016, TS-017, TS-018, TS-019, TS-020, TS-021, TS-022, TS-023, TS-024 | ✅ Full |
| REQ-004: Apply Coupon Code (valid, invalid, expired, one-at-a-time) | TS-025, TS-026, TS-027, TS-028, TS-029, TS-030, TS-031, TS-032, TS-033 | ✅ Full |
| REQ-005: Checkout — guest redirect | TS-035, TS-036 | ✅ Full |
| REQ-005: Checkout — four-step flow | TS-034, TS-037, TS-043 | ✅ Full |
| REQ-005: Checkout — order confirmation (ID, email, cart cleared) | TS-037, TS-038, TS-039 | ✅ Full |
| REQ-005: Checkout — atomic stock decrement | TS-040, TS-041, TS-044 | ✅ Full |
| REQ-006: Cart Merge on Login (sum quantities, add new items, cap at max, notification) | TS-045, TS-046, TS-047, TS-048, TS-049, TS-050, TS-051 | ✅ Full |
| NFR: Cart operations ≤ 500 ms | TS-012, TS-024 | ⚠️ Partial — covers view and update; dedicated performance test for add/remove operations should be added |
| NFR: Cart handles up to 50 distinct line items | TS-013 | ✅ Full |
| NFR: Guest cart cookie HttpOnly + Secure | TS-054, TS-055 | ✅ Full |
| Guest cart persists 7 days via local storage | TS-052, TS-053 | ✅ Full |
| Registered user cart synced across devices/sessions | TS-056 | ⚠️ Partial — single cross-device test; concurrent session conflict behavior is unspecified in requirements and untested |
| Coupon discount calculation order (pre/post tax/shipping) | — | ❌ Not covered — requirements do not specify whether discount applies before or after tax/shipping; clarification needed before tests can be written |

### Ambiguities Flagged

1. **Coupon discount calculation order**: Requirements (REQ-004) specify that the discount is "shown as a line item" and the total is "recalculated" but do not state whether the coupon applies before or after tax and/or shipping costs. This affects total calculation tests. Needs product owner clarification.
2. **Guest checkout redirect — register vs. login**: REQ-005 says the guest is redirected to "login/register." It is unclear whether completing registration (new account creation) also triggers the redirect-back-to-cart behavior, or only login. Tests TS-035/TS-036 cover the login path; a separate scenario for the register path should be added once confirmed.
3. **Cart merge and out-of-stock items**: REQ-006 does not address what happens if a guest cart item is out of stock at the time of login/merge. This edge case is unspecified and untested.
4. **"Add to Cart" on 50-item cart (at capacity)**: Requirements specify a 50-item capacity NFR but do not define the user-facing behavior when a 51st distinct item is added. Test coverage for this boundary is absent pending clarification.
