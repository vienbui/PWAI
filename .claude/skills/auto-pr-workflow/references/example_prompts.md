# Example Prompts

Prompts that should trigger the `auto-pr-workflow` skill, grouped by task type.
Useful for testing the skill, training new team members, or copy-pasting when
kicking off a real task.

## Bug fixes (`fix`)

```
auto pr: the login endpoint returns 500 when the password contains a `+` — fix it
auto pr: fix the timezone bug in /reports where UTC dates are off by one
auto pr: the discount calculator double-applies percentage when paired with a coupon, fix it
ship this: rate limiter is counting failed auth attempts twice
auto pr — checkout fails for carts with exactly one item, edge case in CartService.totalize
```

## New features (`feat`)

```
auto pr: add ?page and ?limit pagination to GET /users with default behavior preserved
ship a new POST /users/:id/avatar endpoint that accepts a multipart upload, max 2MB
auto pr — add idempotency key support to /payments (header: Idempotency-Key)
create a PR: webhook signing — accept X-Signature header and verify against HMAC-SHA256
auto pr: add structured logging to OrderService using the existing logger module
```

## Chores (`chore`)

```
auto pr: upgrade eslint to v9 and migrate to flat config
ship: bump zod to 3.x and update any breaking usages
auto pr — extract the duplicated retry helper in services/* into common/retry.ts
chore PR: remove the unused `legacyAuth` module and its config flag
auto pr: reformat src/ with the new prettier rules
```

## Performance (`perf`)

```
auto pr: batch the N+1 user lookup in CheckoutService.resolveUsers
perf PR: replace JSON.parse(JSON.stringify(x)) deep-clone with structuredClone in CacheService
auto pr — memoize the permission check in AuthMiddleware (per request)
ship: index user_email on the users table, update queries to use it
```

## Tests (`test`)

```
auto pr: add unit tests for the new pagination helper in common/pagination.ts
test PR: cover the discount-stacking edge cases in CheckoutService.applyDiscounts
auto pr — add integration test for /webhooks/payment-completed with signature verification
ship: add a flaky-test guard for the rate-limit test that uses fake timers
```

## What should NOT trigger this skill

Use a different skill (or no skill) for these:

```
review PR 142                                       → pr-comments
explain how the auth middleware works               → casual Q&A
write a test plan for the new pagination feature    → test-plan
analyze this requirements doc                       → analyze-requirement
just edit src/foo.ts to add a comment, no PR        → casual edit
```

## Tips for writing good auto-pr prompts

1. **State the outcome, not the implementation.** "Add pagination to /users"
   beats "Refactor UsersController.list() to call a new paginate() helper".
   The model can figure out the *how*; you need to nail the *what*.
2. **Include the entry point if you know it.** "fix the bug in OrderService"
   is faster than "fix the bug" — the model spends less time hunting.
3. **Constrain when it matters.** "...without changing the response shape"
   or "...keep backwards compat with v1 clients" steers the design.
4. **Mention the test story when relevant.** "Add a test for the empty-cart
   case" is a useful hint even if the model would have added one anyway.
5. **One PR per prompt.** If you list five unrelated bug fixes, the model
   will either bundle them into one ugly PR or get confused. Split them.
