---
name: compliance-assessment
description: Assess a project's compliance against updated steering standards and produce a Steering Change Impact Assessment document for Architecture Review Board submission.
---

# Skill: Compliance Assessment

Assess a project's compliance against updated steering standards and produce a Steering Change Impact Assessment document for Architecture Review Board submission.

## When to Use

- A steering file has been updated in the central template repo
- The Architecture team has notified project teams of a change
- Before a quarterly compliance review
- When onboarding an existing project to the SecureByDesign framework

## Inputs Required

- The updated steering file(s) or a summary of what changed
- Access to the current project repo

## Steps

### Step 1: Identify Steering Changes

Read the updated steering file(s) and identify what has changed compared to the project's current `.kiro/settings/` copy. For each change, categorise as:

- **New requirement** — something not previously required
- **Strengthened requirement** — existing requirement made stricter
- **Relaxed requirement** — existing requirement loosened (no action needed)
- **Clarification** — wording change with no material impact

**Gate:** List of material changes (new + strengthened) identified before proceeding.

### Step 2: Assess Current State

For each material change, assess the project's current compliance:

1. Read relevant project files (Terraform, application code, CI workflows, design docs)
2. Call Power tools where applicable:
   - `get_security_requirements` — check if new mandatory services are deployed
   - `validate_github_action` — check if new action requirements are met
   - `classify_field` — check if data classification meets new rules
   - `get_placement_recommendation` — check if hosting aligns with updated placement rules
3. Categorise each change as:
   - ✅ **Already compliant** — project already meets the new requirement
   - ⚠️ **Gap identified** — project does not meet the new requirement
   - ➖ **Not applicable** — requirement doesn't apply to this project (document why)

**Gate:** Every material change has a compliance status before proceeding.

### Step 3: Estimate Impact

For each gap identified, assess:

1. **Effort** — T-shirt size (S/M/L/XL) with detail:
   - S: < 1 day, single file/config change
   - M: 1–3 days, multiple files, no architecture change
   - L: 1–2 weeks, architecture change or new infrastructure
   - XL: > 2 weeks, significant rework or new capability
2. **Cost** — monthly/one-time cost implications (infrastructure, licensing, tooling)
3. **Risk of not complying** — what exposure remains if this is deferred
4. **Dependencies** — other work that must happen first

**Gate:** Every gap has effort, cost, and risk assessed before proceeding.

### Step 4: Propose Response

For each gap, propose one of:

- **Comply** — implement the change, with proposed timeline
- **Comply with delay** — implement but request extended timeline (document reason)
- **Exception** — request formal exception (document justification, compensating controls, sunset date)
- **Not applicable** — document why this doesn't apply (for ARB confirmation)

**Gate:** Every gap has a proposed response before proceeding.

### Step 5: Generate Impact Assessment Document

Produce the Steering Change Impact Assessment using the template at `docs/requirements/STEERING-CHANGE-IMPACT-TEMPLATE.md`. The document must include:

1. Executive summary (1 paragraph: how many changes, how many gaps, total effort)
2. Change-by-change assessment table
3. Effort and cost summary
4. Proposed timeline
5. Exception requests (if any)
6. Sign-off section for ARB

Save to: `docs/decisions/STEERING-IMPACT-[date]-[steering-file].md`

**Gate:** Document is complete with all sections populated.

### Step 6: Submit for Review

Advise the developer to:
1. Commit the impact assessment document
2. Create a PR tagged with `steering-change` label
3. Assign to the Architecture Review Board reviewers (from `project-config.yaml` → `approvals.architecture_review`)
4. Link to the central steering change PR/notification

**Complete.**
