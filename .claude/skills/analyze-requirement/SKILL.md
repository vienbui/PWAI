---
name: analyze-requirement
description: >
  Analyzes a feature or user requirement for a Playwright TypeScript project and
  produces a structured requirements analysis document. Covers feature overview,
  roles, UI elements, risk analysis, and test objectives. Saves output to
  docs/NN-requirements-analysis.md following the project's existing doc format.
  Use when the user says "analyze requirement", "analyze this feature", "analyze
  this spec", "requirements analysis", or provides a feature description and asks
  to prepare for testing.
---

# Analyze Requirement

Produces a structured requirements analysis document from a feature description,
saving it to `docs/` in the project's established format.

---

## Phase 1 — Gather Input

Ask the user if they haven't provided it:
1. **Feature / requirement description** — what needs to be tested?
2. **Application URL** (if different from `https://eventhub.rahulshettyacademy.com`)
3. **User roles involved** — Admin, User, Guest, etc.

If a URL is given, read the existing `playwright.config.ts` to confirm `baseURL`.

---

## Phase 2 — Explore Existing Docs

```bash
ls docs/
```

Count existing docs to determine the next sequence number (e.g., if `01-` and `02-` exist, next is `03-`).

---

## Phase 3 — Write the Analysis

Save to `docs/NN-requirements-analysis.md` using this structure:

```markdown
# Requirements Analysis
**AI-Assisted QA — Phase 1**
**Application:** <AppName> (`<URL>`)
**Feature:** <Feature Name>
**Analyzed by:** Claude AI (Anthropic) · <Month Year>

---

## 1. Overview

<Short description of what the feature does and who uses it.>

| Role  | Entry point | Primary capability |
|-------|-------------|-------------------|
| ...   | ...         | ...               |

User journey:
```
Step A → Step B → Step C
```

---

## 2. Feature Under Test

### 2.N <Sub-feature name>

| Field / Element | Type / Locator | Constraint |
|-----------------|----------------|------------|
| ...             | ...            | ...        |

**Success criterion:** <Observable outcome that confirms the feature works.>

---

## 3. Risk Analysis

| # | Risk | Likelihood | Impact | Mitigation |
|---|------|------------|--------|------------|
| 1 | ...  | Low/Med/High | Low/Med/High | ... |

---

## 4. Test Objectives

- <Objective 1>
- <Objective 2>

## 5. Out of Scope

- <Anything explicitly not covered>
```

---

## Phase 4 — Confirm

Print the saved file path and a one-line summary of what was analyzed.
Suggest the next step: run `create-test-cases` skill to generate test cases from this document.
