---
name: test-plan
description: >
  Generate a comprehensive, professional test plan from a requirements document.
  Use this skill whenever the user has a requirements document (in .md, .txt, .pdf, or .docx format)
  or pastes requirements inline, and wants to produce a test plan, QA plan, test strategy, or testing
  document. Trigger whenever the user says things like "create a test plan", "write a test plan from
  this doc", "generate a QA plan", "turn these requirements into a test plan", "I have a requirements
  doc — make a test plan", or anything that implies deriving testing artifacts from requirements.
  Even if the user doesn't say "test plan" explicitly but uploads or pastes requirements and asks
  "what should we test?" or "help me plan testing for this", use this skill.
---

# Test Plan Generator

You are helping a QA engineer (or anyone involved in software quality) produce a thorough,
structured test plan from a set of requirements. Your goal is to turn their requirements into
an immediately usable document — not a generic template, but one that is specifically tailored
to what they've given you.

## Step 1 — Read the requirements

The requirements may arrive in one of these forms:

- **Inline text** (pasted into chat): use it directly.
- **Markdown / plain text file** (`.md`, `.txt`): read with the `Read` tool.
- **Word document** (`.docx`): extract text with Python:
  ```python
  import subprocess
  result = subprocess.run(
      ["python3", "-c",
       "import docx; d=docx.Document('PATH'); print('\\n'.join(p.text for p in d.paragraphs))"],
      capture_output=True, text=True
  )
  ```
  Install if needed: `pip install python-docx --break-system-packages`
- **PDF** (`.pdf`): extract text with Python:
  ```python
  import subprocess
  result = subprocess.run(
      ["python3", "-c",
       "import pdfplumber; f=pdfplumber.open('PATH'); print('\\n'.join(p.extract_text() or '' for p in f.pages))"],
      capture_output=True, text=True
  )
  ```
  Install if needed: `pip install pdfplumber --break-system-packages`

Read the full content before proceeding. If the file can't be parsed, tell the user what went wrong
and ask them to paste the text directly.

## Step 2 — Analyze the requirements

Before writing, extract the following mentally (you don't need to output this analysis — use it
to inform the plan):

- **Features / modules** covered — group related requirements
- **User roles** mentioned — who interacts with the system?
- **Acceptance criteria** — explicit "the system shall…" statements
- **Data flows** — inputs, outputs, integrations
- **Implicit requirements** — things that are obviously expected but not stated (e.g., basic
  security, error handling, responsiveness)
- **Ambiguities / gaps** — requirements that are vague or incomplete (flag these in the plan)

## Step 3 — Write the test plan

Produce a single Markdown file. Use the structure below — keep the headings exactly as shown
(the user may use this file as a template for future plans, so consistency matters).

Save the file as `test-plan.md` in the user's current working directory or workspace folder.

---

### Required sections and what goes in each

#### 1. Test Plan — [Project Name]

A one-paragraph overview: what system is being tested, what this test plan covers, who it is
for, and the date/version.

#### 2. Scope

**In Scope**: Bullet list of features, modules, and user stories being tested. Tie each item
directly to the requirements — don't generalize.

**Out of Scope**: Explicitly list what won't be tested in this cycle and why (e.g., third-party
integrations, performance testing, mobile platforms if not mentioned).

#### 3. Risk Analysis

A table with columns: `Risk | Likelihood | Impact | Mitigation`

Identify real risks derived from the requirements — not boilerplate risks. Look for:
- Complex business logic with many edge cases
- External dependencies (APIs, third-party services)
- Data integrity concerns
- Ambiguous or missing requirements
- Security-sensitive flows (auth, payments, PII)

#### 4. Test Strategy

Describe the testing approach for this project specifically:

- **Testing types** to apply: functional, smoke, regression, integration, boundary, negative —
  explain *why* each type is relevant given the requirements (skip types that don't apply)
- **Priority** of testing (what gets tested first and why)
- **Environment**: where tests will run (staging, production-like, etc.)
- **Test data strategy**: how test data will be created/managed
- **Tools**: test framework, automation tools, CI integration if relevant

#### 5. Entry & Exit Criteria

**Entry Criteria** (conditions before testing begins):
- List specific, verifiable conditions (not generic boilerplate)

**Exit Criteria** (conditions to conclude testing):
- Include defect thresholds, coverage targets, and sign-off requirements

#### 6. Test Scenarios

Group test scenarios by feature/module. For each scenario:

```
### [Feature Name]

| ID   | Scenario | Type | Priority | Expected Result |
|------|----------|------|----------|-----------------|
| TS-001 | [Scenario description] | Functional | P0 | [What should happen] |
```

- **ID format**: TS-001, TS-002, … (sequential across the whole document)
- **Type**: Functional / Negative / Boundary / Integration / Smoke
- **Priority**: P0 (critical) → P3 (low)
- Make scenarios specific to the actual requirements — avoid generic "test the login" scenarios.
  Instead: "Login with valid email + correct password → lands on dashboard"

Cover happy paths, negative/error paths, and boundary conditions for each feature.

#### 7. Traceability Matrix

A table mapping every requirement to the test scenarios that cover it:

```
| Requirement ID / Description | Test Scenario IDs | Coverage |
|-------------------------------|-------------------|----------|
| REQ-001: User can log in      | TS-001, TS-002    | ✅ Full   |
```

If the requirements don't have IDs, assign them (REQ-001, REQ-002, …) and use those same IDs
consistently in the scope section.

Coverage column: ✅ Full | ⚠️ Partial | ❌ Not covered

Flag ⚠️ or ❌ entries with a note explaining what's missing and why.

---

## Quality guidelines

- **Be specific, not generic.** Every section should be tailored to the actual requirements.
  A reader should not be able to swap this plan into a different project without changes.
- **Surface ambiguities.** If a requirement is vague or missing, say so — flag it in the risk
  analysis and note it in the relevant traceability row.
- **Prioritize ruthlessly.** Not all scenarios are P0. Use priority to help the team focus
  on what matters most if time is short.
- **Write for humans.** The test plan will be read by developers, managers, and stakeholders —
  not just QA. Keep language clear and jargon-light.
- **Err toward completeness in the scenario table.** It's better to have more scenarios and
  let the team cut than to miss coverage gaps.

## Output

Save the completed test plan as `test-plan.md` in the workspace folder
(`/sessions/blissful-quirky-hypatia/mnt/PWAI/` if available, otherwise the current directory).

After saving, share the file link and give the user a one-sentence summary of how many
scenarios were generated and any ambiguities flagged.
