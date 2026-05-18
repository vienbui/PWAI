# Severity Guideline

Severity describes the **impact of the bug on the user/business**, independent
of the test case priority. The skill asks the tester to choose one of the
four values below.

| Severity     | Use when                                                                  |
|--------------|---------------------------------------------------------------------------|
| **Critical** | Core flow is completely blocked. Data loss, security vulnerability, app crash, or no workaround for many users. Release blocker. |
| **High**     | Important feature is broken or unusable for a primary use case. Workaround is awkward or unavailable. Should be fixed before release. |
| **Medium**   | Defect affects a secondary flow or edge case. Workaround exists. Visible but not blocking. |
| **Low**      | Cosmetic, minor wording, alignment, or rare-edge issue. No functional impact. |

---

## Severity vs. Priority

These two attributes are independent. The skill captures both.

- **Priority** = how soon should we fix this? (often set by PM/triage)
- **Severity** = how bad is the impact? (set by the tester at observation
  time)

A `Critical` bug found in a `P2` test case can still be a release blocker.
Always record severity from the user/business impact, not from the test case
label.

---

## Tester quick-prompt heuristic

When the tester is unsure, ask three follow-up questions:

1. *Can the user finish the primary task another way?* → if **no**, lean
   toward Critical/High.
2. *Does this affect every user or just a niche flow?* → all users → escalate.
3. *Could the user lose data, money, or be locked out?* → if **yes**, this
   is at minimum **High**, usually **Critical**.

If after these three the tester is still unsure, default to **Medium** and
note the uncertainty.
