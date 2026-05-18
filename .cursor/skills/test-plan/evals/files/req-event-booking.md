# Requirements: EventHub — Event Booking Module

## Overview
EventHub is a web platform that allows users to discover events, book tickets, and manage their bookings. Admins can create and manage events.

## User Roles
- **Guest**: Can browse events; cannot book
- **Registered User**: Can browse and book events; can view past bookings
- **Admin**: Can create, edit, and delete events; can view all bookings

## Functional Requirements

### REQ-001: User Registration
- Users must provide: full name, email address, password (min 8 chars, at least one number)
- Email must be unique across the system
- On success: confirmation email is sent; user is redirected to dashboard
- On failure: inline validation messages shown

### REQ-002: User Login
- Login via email + password
- On success: redirect to dashboard; "Browse Events" link visible in nav
- On failure: generic error message (do not reveal whether email or password is wrong)
- After 5 failed attempts: account locked for 15 minutes

### REQ-003: Event Creation (Admin)
- Required fields: Title, Description, City, Venue, Date & Time (must be in the future), Price, Total Seats
- Title must be unique per admin account
- On success: toast notification "Event created!" appears
- Event is immediately visible in the public catalogue

### REQ-004: Event Browsing
- All published events shown as cards on /events
- Each card shows: title, date, city, price, available seats
- Users can search by city or keyword (title/description)
- Events with 0 available seats show "Sold Out" badge

### REQ-005: Ticket Booking
- Only registered users can book
- Default quantity is 1 ticket; user can increase (max: remaining seats)
- Booking form requires: Full Name, Email, Phone
- On success: booking reference number displayed; confirmation email sent
- Seat count on event card decreases by the number of tickets booked

### REQ-006: My Bookings
- Registered users can view all their past and upcoming bookings at /bookings
- Each booking card shows: event title, date, venue, booking reference, ticket quantity
- Users can cancel a booking up to 24 hours before the event start time
- Cancellation restores the seat count

### REQ-007: Seat Inventory Integrity
- Seat count must never go below 0
- Concurrent booking requests for the last ticket must be handled — only one succeeds
- Seat count is updated atomically on each booking/cancellation

## Non-Functional Requirements
- Page load time < 2 seconds on a standard connection
- The platform must support 500 concurrent users
- All user passwords stored with bcrypt (cost factor ≥ 12)
- HTTPS enforced across all pages
