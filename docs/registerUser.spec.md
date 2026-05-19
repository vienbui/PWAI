# Create Account Page - UI Specification

## 1. Overview
This screen allows a new user to create an account for the EventHub sandbox application.

---

# 2. Page Information

| Item | Value |
|---|---|
| Page Name | Create Account |
| Feature | Authentication |
| Platform | Web |
| Type | Registration Form |

---

# 3. Layout Structure

## Main Container
- Center aligned card layout
- Rounded corners
- Light gray background outside card
- White card background
- Vertical form layout

---

# 4. Header Section

## App Icon
| Property | Value |
|---|---|
| Position | Top center |
| Shape | Rounded square |
| Background Color | Purple |
| Icon Color | White |

---

## Title

| Property | Value |
|---|---|
| Text | Create your account |
| Font Weight | Bold |
| Alignment | Center |

---

## Subtitle

| Property | Value |
|---|---|
| Text | Get your own EventHub sandbox |
| Alignment | Center |
| Color | Gray |

---

# 5. Form Section

The form contains 3 input fields:

1. Email
2. Password
3. Confirm Password

---

# 6. Email Field

## Label
| Property | Value |
|---|---|
| Text | Email |

## Input Placeholder
| Property | Value |
|---|---|
| Text | you@email.com |

## Validation Rules
| Rule | Description |
|---|---|
| Required | User must enter email |
| Format Validation | Must be valid email format |

## Validation Error Examples
- Email is required
- Invalid email address

---

# 7. Password Field

## Label
| Property | Value |
|---|---|
| Text | Password |

## Input Placeholder
| Property | Value |
|---|---|
| Text | Min 8 chars, uppercase, number & symbol |

---

## Password Requirements

| Requirement | Description |
|---|---|
| Minimum Length | At least 8 characters |
| Uppercase Letter | At least 1 uppercase letter (A-Z) |
| Number | At least 1 numeric character (0-9) |
| Special Character | At least 1 special character |

---

## Validation Error Examples
- Password is required
- Password must contain at least 8 characters
- Password must include an uppercase letter
- Password must include a number
- Password must include a special character

---

# 8. Confirm Password Field

## Label
| Property | Value |
|---|---|
| Text | Confirm Password |

## Input Placeholder
| Property | Value |
|---|---|
| Text | Repeat your password |

---

## Validation Rules

| Rule | Description |
|---|---|
| Required | User must confirm password |
| Match Validation | Must match Password field |

---

## Validation Error Examples
- Confirm password is required
- Passwords do not match

---

# 9. CTA Button

| Property | Value |
|---|---|
| Text | Create Account |
| Style | Primary |
| Background | Purple |
| Text Color | White |
| Width | Full width |

---

# 10. Footer Section

| Property | Value |
|---|---|
| Text | Already have an account? |
| Action Link | Sign in |

---

# 11. User Interactions

## Create Account Button
When user clicks:
1. Validate all fields
2. Show inline validation errors if invalid
3. Submit registration request if valid
4. Redirect user after successful registration

---

## Sign In Link
- Redirect user to Login page

---

# 12. Accessibility Requirements

| Requirement | Description |
|---|---|
| Labels | All inputs must have labels |
| Keyboard Navigation | Tab navigation supported |
| Screen Reader | Inputs must support accessible naming |
| Error Messages | Must be readable by screen readers |

---

# 13. Suggested Test Scenarios

## Positive Cases
- Create account with valid email and password
- Password meets all requirements
- Confirm password matches password

---

## Negative Cases
- Empty email
- Invalid email format
- Password less than 8 characters
- Password without uppercase letter
- Password without number
- Password without special character
- Confirm password does not match
- Submit empty form

---

# 14. Suggested Automation IDs

| Element | Suggested Test ID |
|---|---|
| Email Input | email-input |
| Password Input | password-input |
| Confirm Password Input | confirm-password-input |
| Create Account Button | create-account-btn |
| Sign In Link | sign-in-link |

---

# 15. Visual Notes

| Item | Description |
|---|---|
| Primary Color | Purple |
| Form Style | Clean minimal form |
| Input Style | Rounded border inputs |
| Spacing | Large vertical spacing |
| Alignment | Centered layout |