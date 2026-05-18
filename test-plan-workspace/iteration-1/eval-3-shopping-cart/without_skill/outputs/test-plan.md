# QA Test Plan: E-Commerce Shopping Cart Feature

**Document Version:** 1.0
**Date:** 2026-05-18
**Author:** QA Team
**Status:** Draft

---

## Table of Contents

1. [Introduction](#introduction)
2. [Scope](#scope)
3. [Risk Analysis](#risk-analysis)
4. [Test Strategy](#test-strategy)
5. [Entry and Exit Criteria](#entry-and-exit-criteria)
6. [Test Environment](#test-environment)
7. [Test Scenarios](#test-scenarios)
8. [Traceability Matrix](#traceability-matrix)

---

## 1. Introduction

This test plan covers the quality assurance activities for the E-Commerce Shopping Cart feature. The feature enables guests and registered users to manage a shopping cart, apply discount coupons, and complete checkout. Guests interact via local storage; registered users have server-synced carts with cross-device persistence.

---

## 2. Scope

### 2.1 In Scope

- Add to Cart functionality (REQ-001)
- View Cart page at `/cart` (REQ-002)
- Update Quantity (increment, decrement, direct input, remove) (REQ-003)
- Apply Coupon Code (valid, invalid, expired) (REQ-004)
- Checkout flow for registered users; guest redirect behavior (REQ-005)
- Cart Merge on Login for guest-to-registered transition (REQ-006)
- Non-functional requirements: response time, line item capacity, cookie security

### 2.2 Out of Scope

- Payment gateway integration internals (mocked)
- Email delivery infrastructure (confirmed sent via mock/log)
- Account registration and login flows beyond their interaction with cart
- Inventory management admin panel
- Refund and order cancellation flows

---

## 3. Risk Analysis

| Risk ID | Risk Description | Likelihood | Impact | Severity | Mitigation |
|---------|-----------------|------------|--------|----------|------------|
| RISK-001 | Race condition in atomic stock decrement during concurrent checkouts | Medium | High | High | Concurrency tests; verify DB-level locking |
| RISK-002 | Cart merge logic incorrectly sums or exceeds max quantity cap | Medium | High | High | Exhaustive boundary-value tests on merge |
| RISK-003 | Guest cart data lost before 7-day expiry due to cookie/storage misconfiguration | Low | High | High | Cookie attribute verification; expiry tests |
| RISK-004 | Cart icon badge count desyncs from actual cart contents | Medium | Medium | Medium | UI sync tests after each cart mutation |
| RISK-005 | Coupon discount not recalculated after cart quantity changes | Medium | Medium | Medium | Test coupon persistence after qty updates |
| RISK-006 | Performance degradation with 50 line items | Low | Medium | Medium | Load test with max item count |
| RISK-007 | Guest HttpOnly/Secure cookie flags missing in certain environments | Low | High | High | Security header scan in all environments |
| RISK-008 | Checkout flow does not clear cart on order confirmation | Low | High | High | End-to-end checkout verification |
| RISK-009 | Stock cap enforcement missing when updating quantity directly | Medium | Medium | Medium | Boundary tests for quantity beyond stock |

---

## 4. Test Strategy

### 4.1 Test Levels

| Level | Description |
|-------|-------------|
| Unit Testing | Component-level tests for cart calculation logic (totals, discounts, quantity caps) — owned by developers |
| Integration Testing | API-level tests for cart CRUD, coupon validation, stock decrement, and merge endpoints |
| System Testing | End-to-end UI tests covering full user journeys for both guest and registered user roles |
| Non-Functional Testing | Performance testing for response time SLAs; security testing for cookie attributes |

### 4.2 Test Types

- **Functional Testing**: Verify all REQ-001 through REQ-006 behaviors
- **Boundary Value Testing**: Quantity limits (0, 1, 10, max stock, max+1), 50 line items, coupon edge cases
- **Negative Testing**: Invalid inputs, expired coupons, exceeding limits, unauthenticated checkout
- **Security Testing**: Cookie flags (HttpOnly, Secure), session isolation between users
- **Performance Testing**: Cart operation response time under 500ms; 50-item cart load
- **Regression Testing**: Full suite run on each build deployment
- **Exploratory Testing**: Session-based exploration of cart merge and checkout edge cases

### 4.3 Test Approach

- Automated regression suite for REQ-001, REQ-002, REQ-003 core paths
- Manual testing for edge cases in REQ-004, REQ-005, REQ-006
- API-level integration tests for stock decrement atomicity (RISK-001)
- Browser developer tools + proxy for cookie security verification (RISK-007)

### 4.4 Tools

| Tool | Purpose |
|------|---------|
| Selenium / Playwright | UI end-to-end automation |
| Postman / REST Assured | API integration testing |
| JMeter / k6 | Performance and load testing |
| OWASP ZAP | Security/cookie scanning |
| Jest / JUnit | Unit test framework |

---

## 5. Entry and Exit Criteria

### 5.1 Entry Criteria

- [ ] All functional requirements (REQ-001 to REQ-006) are implemented and deployed to the test environment
- [ ] Unit tests pass with >= 80% code coverage for cart calculation logic
- [ ] Test environment is stable with test data seeded (products, user accounts, coupon codes)
- [ ] API documentation is available for integration test design
- [ ] Build deployed to test environment and smoke test passed

### 5.2 Exit Criteria

- [ ] 100% of planned test scenarios executed
- [ ] 0 open Critical or High severity defects
- [ ] Medium severity defects reviewed and accepted by product owner or deferred to backlog
- [ ] All REQ traceability items covered by at least one passing test
- [ ] Performance benchmarks met: cart operations respond within 500ms
- [ ] Cookie security scan shows HttpOnly and Secure flags present
- [ ] Test summary report signed off by QA Lead and Product Owner

### 5.3 Suspension Criteria

- Blocker defect preventing more than 30% of test scenarios from executing
- Test environment unavailable for more than 1 business day
- Critical dependency (auth, product catalog) broken

---

## 6. Test Environment

| Environment | Purpose |
|-------------|---------|
| QA / Staging | Primary functional and regression testing |
| Performance | Isolated environment for load/performance tests |
| Security Scan | Proxy-enabled environment for cookie and header analysis |

**Test Data Requirements:**
- At least 5 products with varying stock levels (1, 5, 10, 0 [out of stock], 15+)
- 2 user accounts: guest session and registered user
- Valid coupon codes: percentage discount, fixed amount discount
- Invalid coupon: expired, nonexistent
- Account with pre-existing cart items (for merge testing)

---

## 7. Test Scenarios

### REQ-001: Add to Cart

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-001 | Add a new product to an empty cart (guest) | Navigate to product page; click "Add to Cart" | Item added; cart badge shows 1; cart contains item with qty 1 | High |
| TC-002 | Add same product again increments quantity | Add same product twice | Cart badge shows 1 item; quantity is 2 | High |
| TC-003 | Cart badge updates immediately | Add item; inspect header badge without reload | Badge reflects new count instantly | High |
| TC-004 | Add different products | Add product A then product B | Cart contains 2 line items; badge shows 2 | High |
| TC-005 | Add to Cart up to max quantity (10) | Add a product 10 times | Quantity is 10; Add to Cart button disabled or further clicks have no effect | High |
| TC-006 | Add to Cart when stock is less than 10 | Add item with stock of 3 more than 3 times | Quantity capped at 3 (stock level); warning displayed | High |
| TC-007 | Add to Cart as registered user syncs to account | Log in; add item; log out; log back in from different session | Item present in cart on new session | High |
| TC-008 | Guest cart persists for 7 days | Add item as guest; return within 7 days | Cart still contains item | Medium |

### REQ-002: View Cart

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-009 | Navigate to /cart with items | Add items; go to /cart | Shows product image, name, price per unit, editable qty, line total, order total | High |
| TC-010 | View empty cart | Navigate to /cart with no items | "Your cart is empty" message and link to continue shopping | High |
| TC-011 | Line total calculation | Add 3 units of $10 item | Line total shows $30.00 | High |
| TC-012 | Order total calculation | Add multiple items | Order total equals sum of all line totals | High |
| TC-013 | Product image displays correctly | View cart | Each item shows correct product thumbnail | Medium |

### REQ-003: Update Quantity

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-014 | Increment quantity with + button | On cart page, click + on a line item | Quantity increases by 1; line total and order total update | High |
| TC-015 | Decrement quantity with - button | Click - on a line item with qty 2 | Quantity decreases to 1; totals update | High |
| TC-016 | Decrement to 0 removes item | Click - on a line item with qty 1 | Item removed from cart; order total updates | High |
| TC-017 | Enter 0 in quantity field removes item | Type 0 in quantity input; confirm | Item removed from cart | High |
| TC-018 | Click remove button removes item | Click remove/delete icon | Item removed; totals recalculated | High |
| TC-019 | Type valid quantity directly | Type 5 in quantity input | Quantity updates to 5; totals recalculate | High |
| TC-020 | Quantity exceeding stock shows warning | Set quantity higher than available stock | Quantity capped at max stock; inline warning shown | High |
| TC-021 | Quantity exceeding 10 capped | Attempt to set quantity to 15 on item with stock > 15 | Quantity capped at 10; warning shown | High |
| TC-022 | Non-numeric input rejected | Type letters in quantity field | Input rejected or reverted to last valid value | Medium |

### REQ-004: Apply Coupon Code

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-023 | Apply valid percentage coupon | Enter valid coupon code; click Apply | Discount shown as line item; total recalculated correctly | High |
| TC-024 | Apply valid fixed-amount coupon | Enter valid fixed coupon; click Apply | Fixed discount deducted; total correct | High |
| TC-025 | Apply invalid coupon | Enter nonexistent code; click Apply | Error: "Invalid or expired coupon code" | High |
| TC-026 | Apply expired coupon | Enter expired coupon; click Apply | Error: "Invalid or expired coupon code" | High |
| TC-027 | Only one coupon at a time | Apply coupon A; then apply coupon B | Coupon B replaces coupon A (or error if second not allowed) | High |
| TC-028 | Coupon persists after quantity update | Apply coupon; update item quantity | Discount still applied; total recalculates with updated qty | Medium |
| TC-029 | Remove applied coupon | Apply coupon; click remove/clear | Discount removed; original total restored | Medium |
| TC-030 | Empty coupon field | Click Apply with empty input | Appropriate validation message shown; no error thrown | Low |

### REQ-005: Checkout

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-031 | Guest clicks Checkout — redirected to login | As guest with items in cart, click Checkout | Redirected to login/register page | High |
| TC-032 | Guest redirected back to cart after login | Click Checkout as guest; log in | Returned to cart with items intact | High |
| TC-033 | Checkout flow steps in order | As registered user, click Checkout | Steps: Review → Shipping Address → Payment → Confirm | High |
| TC-034 | Order confirmation shows order ID | Complete checkout | Order ID displayed on confirmation page | High |
| TC-035 | Confirmation email sent on order | Complete checkout | Confirmation email received (verify via mock/log) | High |
| TC-036 | Cart cleared after order confirmation | Complete checkout | Cart is empty; badge shows 0 | High |
| TC-037 | Stock decremented after order | Order item with known stock; complete checkout | Product stock reduced by ordered quantity | High |
| TC-038 | Concurrent checkout atomicity | Two users simultaneously order last unit of same item | Only one succeeds; other receives stock error | High |
| TC-039 | Incomplete checkout does not decrement stock | Abandon checkout at payment step | Stock unchanged | Medium |

### REQ-006: Cart Merge on Login

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-040 | Guest with new items logs in — items added | Add items as guest not in account cart; log in | New items appear in account cart | High |
| TC-041 | Guest with overlapping items — quantities summed | Guest has item A qty 2; account has item A qty 3; log in | Item A qty becomes 5 | High |
| TC-042 | Merged quantity capped at max | Guest has item A qty 8; account has item A qty 5; log in | Item A qty capped at 10 (or stock); warning shown | High |
| TC-043 | Merge notification shown | Log in with guest cart items | Notification: "Your cart has been updated with items from your previous session." | High |
| TC-044 | Empty guest cart — no merge notification | Log in with empty guest cart | No merge notification shown; account cart unchanged | Medium |
| TC-045 | Guest cart cleared after merge | Log in with guest cart; inspect local storage/cookie | Guest cart data cleared post-merge | Medium |

### Non-Functional

| ID | Scenario | Steps | Expected Result | Priority |
|----|----------|-------|-----------------|----------|
| TC-046 | Add to Cart responds within 500ms | Measure response time for Add to Cart API call | Response time < 500ms | High |
| TC-047 | Remove item responds within 500ms | Measure response time for remove operation | Response time < 500ms | High |
| TC-048 | Update quantity responds within 500ms | Measure response time for qty update | Response time < 500ms | High |
| TC-049 | Cart handles 50 distinct line items | Add 50 different products | Cart displays all 50 items; no errors or truncation | High |
| TC-050 | Guest cart cookie is HttpOnly | Inspect cart cookie via browser/proxy | Cookie has HttpOnly flag set | High |
| TC-051 | Guest cart cookie is Secure | Inspect cart cookie via browser/proxy | Cookie has Secure flag set | High |
| TC-052 | Cart data isolated between user sessions | Log in as User A, add items; log in as User B | User B does not see User A's cart | High |

---

## 8. Traceability Matrix

| Requirement | Description | Test Case IDs | Coverage |
|-------------|-------------|---------------|----------|
| REQ-001 | Add to Cart | TC-001, TC-002, TC-003, TC-004, TC-005, TC-006, TC-007, TC-008 | Full |
| REQ-002 | View Cart | TC-009, TC-010, TC-011, TC-012, TC-013 | Full |
| REQ-003 | Update Quantity | TC-014, TC-015, TC-016, TC-017, TC-018, TC-019, TC-020, TC-021, TC-022 | Full |
| REQ-004 | Apply Coupon Code | TC-023, TC-024, TC-025, TC-026, TC-027, TC-028, TC-029, TC-030 | Full |
| REQ-005 | Checkout | TC-031, TC-032, TC-033, TC-034, TC-035, TC-036, TC-037, TC-038, TC-039 | Full |
| REQ-006 | Cart Merge on Login | TC-040, TC-041, TC-042, TC-043, TC-044, TC-045 | Full |
| NFR-001 | Response time < 500ms | TC-046, TC-047, TC-048 | Full |
| NFR-002 | Up to 50 line items | TC-049 | Full |
| NFR-003 | HttpOnly and Secure cookie | TC-050, TC-051 | Full |

**Total Test Cases:** 52
**Requirements Covered:** 9 / 9 (100%)

---

## 9. Defect Management

### Severity Definitions

| Severity | Description | Example |
|----------|-------------|---------|
| Critical | System crash, data loss, security vulnerability, checkout blocked | Stock not decremented; cart data exposed cross-user |
| High | Core feature broken for most users | Add to Cart fails; coupon not applied; merge broken |
| Medium | Feature partially broken; workaround exists | Badge count delayed; quantity warning not shown |
| Low | Minor UI/UX issues | Typo in error message; minor alignment issue |

### Defect Prioritization

Defects will be logged in the project issue tracker with severity, reproduction steps, environment, and linked test case ID. Critical and High defects block release. Medium defects require product owner sign-off to defer.

---

*End of Test Plan*
