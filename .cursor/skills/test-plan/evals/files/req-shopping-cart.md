# Requirements: E-Commerce Shopping Cart

## Overview
A shopping cart feature for an online retail platform. Guests can add items; only logged-in users can checkout.

## User Roles
- **Guest**: Can add/remove items; cart persists via local storage for 7 days
- **Registered User**: Cart synced to account; persists across devices and sessions

## Functional Requirements

### REQ-001: Add to Cart
- Any product page has an "Add to Cart" button
- Clicking it adds 1 unit to the cart (or increments if already present)
- Max quantity per line item: 10 units (or available stock, whichever is lower)
- Cart icon in header shows updated item count badge immediately

### REQ-002: View Cart
- Cart accessible at /cart
- Shows: product image, name, price per unit, quantity (editable), line total, order total
- Empty cart shows "Your cart is empty" with a link to continue shopping

### REQ-003: Update Quantity
- User can type a quantity or use +/- buttons
- Entering 0 or clicking remove: removes the item from cart
- Quantity exceeding stock: capped at max available; inline warning shown

### REQ-004: Apply Coupon Code
- Input field + "Apply" button on cart page
- Valid coupon: discount shown as a line item; total recalculated
- Invalid/expired coupon: error "Invalid or expired coupon code"
- Only one coupon can be applied at a time

### REQ-005: Checkout (Registered Users Only)
- Guest clicking "Checkout" is redirected to login/register, then back to cart
- Checkout flow: Review → Shipping Address → Payment → Confirm
- On order confirmation: order ID shown; confirmation email sent; cart cleared
- Stock levels decremented atomically on order placement

### REQ-006: Cart Merge on Login
- When a guest logs in with items in their local cart:
  - If the same item exists in their account cart: quantities are summed (capped at max)
  - New items are added to their account cart
  - User is notified: "Your cart has been updated with items from your previous session."

## Non-Functional Requirements
- Cart operations (add/remove/update) must respond within 500ms
- Cart must handle up to 50 distinct line items
- Guest cart cookie must be marked HttpOnly and Secure
