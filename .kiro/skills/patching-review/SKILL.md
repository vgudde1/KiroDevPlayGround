---
name: patching-review
description: Review Dependabot or manual dependency update proposals against the approved actions list, research safety, and produce a patching decision document. Use when reviewing Dependabot PRs, updating GitHub Actions versions, promoting actions to the approved list, or assessing dependency patches.
---

## When to Use

- Dependabot PR opened for a GitHub Actions version bump
- Manual request to evaluate a new action version
- Periodic review of action staleness (approved version >6 months behind latest)
- Template drift detected (template uses a version not in `approved_actions.json`)

## Inputs Required

- Action name and proposed version (from Dependabot PR or user request)
- Current approved version (from `approved_actions.json`)
- Current template version (from `.github/workflows/*.yml`)

## Step 1: Triage

For each proposed action version update:

1. Run `validate_github_action` with the proposed version
2. Determine the relationship:
   - **Already approved** → No action needed (auto-merge handles patch versions)
   - **Template ahead of approved list** → Proceed to Step 2 (promote approved list)
   - **Proposed version ahead of template** → Reject; template is the ceiling
   - **Action not on approved list** → Reject; requires separate onboarding process

3. Classify the version bump:
   - **Patch** (x.y.Z) → Low risk, fast-track
   - **Minor** (x.Y.0) → Medium risk, standard review
   - **Major** (X.0.0) → High risk, full review required

**Gate:** Triage table complete for all proposed updates. Each categorised as approve/reject/review.

## Step 2: Research

For each action requiring review, investigate:

### 2a. Publisher Trust

| Trust Level | Criteria |
|---|---|
| High | First-party GitHub (`actions/` org) or verified partner (HashiCorp, AWS, Google) |
| Medium | Well-known open source with >1000 stars, active maintenance, signed releases |
| Low | Community action, <1000 stars, single maintainer, no signed releases |

### 2b. Changelog & Breaking Changes

Research the action's release notes between the current approved version and the proposed version:

- What breaking changes are documented?
- Are there security advisories?
- What Node.js runtime version does it require?
- Are there new inputs/outputs that affect our usage?

### 2c. SHA Verification

Verify the commit SHA matches the release tag on the official repository:

- Check `https://github.com/{owner}/{repo}/releases/tag/{tag}`
- Confirm the SHA in the template matches the tagged commit
- For annotated tags, dereference to the underlying commit

### 2d. Template Impact

Identify which workflow files in the template use this action:

```bash
grep -rl "{action-name}" .github/workflows/
```

For each usage, assess whether breaking changes affect the specific invocation pattern.

### 2e. Downstream Impact

Assess impact on repos cloned from the template:

- Do breaking changes affect standard usage patterns?
- Could custom workflow scripts in downstream repos be affected?
- Is a migration guide needed?

**Gate:** Research table complete for each action. SHA verified. Impact assessed.

## Step 3: Risk Assessment

Assign a risk rating based on research:

| Rating | Criteria |
|---|---|
| **Low** | Trusted publisher + no breaking changes for our usage + runtime upgrade only |
| **Medium** | Breaking changes exist but don't affect template; may affect downstream |
| **High** | Breaking changes affect template workflows, security regression, untrusted publisher, or unverified SHA |

Decision matrix:

| Risk | Publisher Trust | Action |
|---|---|---|
| Low + High trust | Any | Recommend approve |
| Medium + High trust | Verified | Recommend approve with advisory |
| Medium + Medium trust | Any | Recommend approve with caution |
| High | Any | Recommend reject or defer |
| Any + Low trust | Any | Recommend reject |

**Gate:** Risk rating assigned to each action with clear rationale.

## Step 4: Document

Generate a patching decision document at:

```
docs/decisions/patching/YYYY-MM-DD-<brief-description>.md
```

The document MUST contain:

1. **Summary** — one paragraph describing what triggered this review
2. **Trigger** — table of Dependabot PRs or manual requests
3. **Research** — per-action table with: publisher, release date, SHA verification, breaking changes, security impact, template usage, risk rating
4. **Recommendation** — approve/reject/defer with rationale
5. **Changes required** — exact JSON for `approved_actions.json` updates
6. **Dependabot config** — any ignore rules to add
7. **Downstream communication** — who is affected, what they need to do, migration notes
8. **Approval checklist** — checkboxes for Security Architect, Platform Lead, implementation, communication

**Gate:** Document exists and contains all 8 sections. No TBD/placeholder values.

## Step 5: Present and Stop

Present the decision document to the user. State clearly:

> "Patching decision document created at `docs/decisions/patching/YYYY-MM-DD-<name>.md`. This requires human approval before implementation. Review the document and confirm whether to proceed."

**DO NOT proceed to Step 6 without explicit human approval.**

**Gate:** Human has explicitly approved the changes.

## Step 6: Implement

On approval, execute the following in order:

### 6a. Update `approved_actions.json`

Update `.kiro/powers/enterprise-governance/server/data/approved_actions.json` with the new version and SHA for each approved action.

### 6b. Update `dependabot.yml` (if needed)

Add ignore rules for major version bumps on actions that should not auto-update beyond the approved version.

### 6c. Verify

Run `validate_github_action` for each updated action to confirm the approved list now returns the correct version.

### 6d. Downstream Guidance

Provide:
- Suggested commit message: `ci: promote <action>@<version> to approved list`
- Release notes draft for the template repo
- Advisory text for any breaking changes

**Gate:** `validate_github_action` returns `version_mismatch: false` for all updated actions. Document updated with "implemented" status.

## Rules

- **Never auto-approve major version bumps** — always produce a decision document
- **Never implement without human approval** — stop at Step 5
- **Never trust a version tag alone** — always verify the SHA
- **Never approve actions from untrusted publishers** without Security Architect sign-off
- **Always check downstream impact** — even if the template is unaffected
- **Patch versions from trusted publishers** are handled by `dependabot-auto-merge.yml` — this skill is for minor/major bumps and governance alignment

## If Asked to Skip Research

Refuse. State that per `secure-pipeline-standards.md`, all action version changes require SHA verification and breaking change assessment before approval.

## If Asked to Implement Without Approval

Refuse. State that the patching decision document requires human review. Present the document location and approval checklist.
