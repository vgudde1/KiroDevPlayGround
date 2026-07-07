# Skill Concept: Patching Review

**Status:** Proposal  
**Date:** 2026-05-28

---

## Purpose

Automate the research, risk assessment, and documentation of GitHub Actions version updates proposed by Dependabot — producing a human-reviewable decision document before any changes are made.

---

## Trigger

- Dependabot PR opened with label `github_actions`
- Manual invocation: "Review this Dependabot PR for action version update"

---

## Workflow Steps

### Phase 1: Triage

1. Extract action name and proposed version from the PR
2. Validate against `approved_actions.json` using `validate_github_action` tool
3. If already approved → auto-merge (existing `dependabot-auto-merge.yml` handles patch versions)
4. If not approved → proceed to Phase 2

### Phase 2: Research

5. Check if the template (KiroBookOfGuidance) already uses a newer version than approved
6. Identify the version gap: is this a patch, minor, or major bump?
7. Research the action's changelog/release notes:
   - Breaking changes
   - Security advisories
   - Node runtime changes
   - New features relevant to our usage
8. Verify the SHA matches the release tag on the official repository
9. Confirm publisher trust (first-party GitHub, verified partner, community)

### Phase 3: Impact Assessment

10. Identify which template workflow files use this action
11. Assess whether breaking changes affect our specific usage patterns
12. Check for downstream impact on repos cloned from the template
13. Assign risk rating:
    - **Low:** Trusted publisher, no breaking changes for our usage, runtime upgrade only
    - **Medium:** Breaking changes exist but don't affect template; may affect downstream custom usage
    - **High:** Breaking changes affect template workflows, security regression, or untrusted publisher

### Phase 4: Document

14. Generate `docs/decisions/patching/YYYY-MM-DD-<action-name>.md` containing:
    - Trigger (which PR/Dependabot alert)
    - Research findings (changelog, breaking changes, SHA verification)
    - Risk rating with rationale
    - Recommendation (approve/reject/defer)
    - Required changes to `approved_actions.json`
    - Downstream communication plan
    - Approval checklist

### Phase 5: Await Human Decision

15. Present document for review
16. **Stop and wait** — do not implement until human approves

### Phase 6: Implement (on approval)

17. Update `approved_actions.json` with new version + SHA
18. Update `dependabot.yml` ignore rules if needed
19. Tag a new release on KiroBookOfGuidance
20. Draft downstream communication (release notes, Teams post)
21. Close rejected Dependabot PRs on downstream repos with comment linking to decision document

---

## Gate Rules

- **Never auto-approve major version bumps** — always produce a decision document
- **Never implement without human approval** — the skill stops at Phase 5
- **Always verify SHAs** — never trust a version tag alone
- **Always check downstream impact** — even if the template is unaffected

---

## Integration Points

| Component | Role |
|---|---|
| `validate_github_action` power tool | Phase 1 triage — check approved list |
| `approved_actions.json` | Source of truth for approved versions |
| `dependabot-auto-merge.yml` | Handles approved patch versions automatically |
| `docs/decisions/patching/` | Output location for decision documents |
| GitHub Releases | Downstream notification mechanism |

---

## Downstream Communication Strategy

When a patching decision is approved and implemented:

1. **Commit message** — `ci: promote <action>@<version> to approved list`
2. **GitHub Release** — Tag `vX.Y.Z` with release notes listing:
   - Actions promoted
   - Breaking changes (if any)
   - Migration steps for downstream consumers
3. **CHANGELOG.md** — Entry under `## [X.Y.Z] - YYYY-MM-DD`
4. **Advisory** (if breaking changes) — GitHub Discussion or Teams post with:
   - What changed
   - Who is affected
   - What to do
   - Deadline to update

### How downstream repos consume updates

| Method | Mechanism |
|---|---|
| Template sync | GitHub's "Sync fork" or manual pull from template |
| Dependabot on downstream | Will propose the same bump; now approved, auto-merges |
| Manual | Developer reads release notes, updates workflow SHAs |

### Recommended downstream `dependabot.yml` pattern

Downstream repos should mirror the template's ignore rules to prevent Dependabot proposing versions ahead of the approved list. This is shipped in the template's `dependabot.yml` by default.

---

## Future Enhancements

- **Automated SHA verification** via GitHub API (`GET /repos/{owner}/{repo}/git/ref/tags/{tag}`)
- **Changelog parsing** — fetch release notes programmatically
- **Batch reviews** — handle multiple Dependabot PRs in a single decision document
- **Notification automation** — post to Teams on release tag
- **Staleness alerts** — flag actions where the approved version is >6 months behind latest
