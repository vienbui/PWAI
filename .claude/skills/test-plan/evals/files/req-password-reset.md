# Requirements: Password Reset Flow

## Overview
Users who forget their password should be able to securely reset it via a time-limited email link.

## Functional Requirements

### REQ-001: Request Password Reset
- User navigates to /forgot-password
- Enters their registered email address
- System sends a reset link to that email (valid for 60 minutes)
- Response message is always "If that email is registered, you'll receive a link shortly." (prevents email enumeration)

### REQ-002: Reset Link Validation
- Clicking the link opens /reset-password?token=<token>
- If the token is valid and not expired: show the new password form
- If the token is expired (>60 min): show error "This link has expired. Request a new one."
- If the token has already been used: show error "This link has already been used."
- If the token is malformed/missing: redirect to /forgot-password

### REQ-003: Set New Password
- Form requires: New Password + Confirm Password
- Password rules: min 8 characters, at least one uppercase letter, one number, one special character
- Passwords must match
- On success: password updated; user is automatically logged in; redirect to dashboard
- The old password must no longer work after a successful reset
- The reset token is invalidated immediately after use

### REQ-004: Rate Limiting
- Maximum 3 reset requests per email address per hour
- On exceeding the limit: show "Too many attempts. Please try again in 1 hour."
- IP-level rate limiting: max 10 reset requests per IP per hour

## Non-Functional Requirements
- Reset tokens must be cryptographically random (min 128 bits of entropy)
- Tokens must be stored as hashed values (not plaintext) in the database
- Password reset emails must be sent within 30 seconds of the request
