# Design Decision: Template Sync Check Workflow

**Date:** 2026-05-28  
**Status:** Accepted  
**Author:** Platform Team

---

## Context

The KiroBookOfGuidance is a GitHub template repository. When a team creates a project from it, they get a point-in-time snapshot. GitHub template repos have no built-in mechanism to push updates downstream — unlike forks, there is no "sync from upstream" button.

This creates a governance gap: when the platform team promotes a new action version (via the patching-review skill), downstream repos have no way to know unless they manually watch the template repo's releases.

## Problem Statement

How do we communicate approved action version updates to downstream repos in a way that:

1. Notifies teams automatically (no reliance on watching releases)
2. Respects team autonomy (they choose when to update)
3. Provides full context (why the version was promoted, what changed)
4. Creates visibility for the platform team (who is behind)
5. Doesn't break anything (informational, not forced)
6. Self-resolves when teams act (no stale noise)

## Decision

Ship a **scheduled workflow** (`template-sync.yml`) in the template that every downstream repo inherits. It runs weekly, compares the repo's action versions against the template's `approved_actions.json`, and opens a single GitHub Issue if drift is detected.

## Design

### Mechanism

```
Weekly schedule (Tuesday 8am UTC)
    │
    ├── Fetch approved_actions.json from template repo (via GitHub API)
    │
    ├── Scan all .github/workflows/*.yml for SHA-pinned actions
    │
    ├── Compare each action's SHA against approved list
    │
    ├── If drift found:
    │   └── Open or update a single issue (label: template-sync)
    │       ├── Table of actions behind approved versions
    │       ├── Exact SHA + version to use
    │       └── Link to patching decision document
    │
    └── If no drift:
        └── Auto-close the issue (if one exists)
```

### Key Design Choices

| Choice | Rationale |
|---|---|
| **Issue, not PR** | A PR that modifies workflow files would bypass conscious SHA verification. An issue tells the team what to do; they make the change. |
| **Single issue, updated weekly** | Avoids issue spam. One living issue per repo until resolved. |
| **Auto-close on resolution** | No manual housekeeping. When the team updates, next week's run closes the issue. |
| **Links to decision document** | Teams get full context — why the version was promoted, what breaking changes exist, migration steps. |
| **`workflow_dispatch` trigger** | Teams can run it on-demand after they've updated, to verify they're clean. |
| **Repo variable for template source** | `TEMPLATE_REPO` variable allows flexibility if the template moves or teams use a fork. |
| **Read-only on code** | `permissions: contents: read, issues: write` — cannot modify workflow files, only report. |

### What Teams See

A GitHub Issue titled "🔄 Action versions behind approved template" containing:

- Table of actions with current version, approved version, and SHA
- Step-by-step instructions to update
- Link to the patching decision document explaining the change
- Clear statement that deferral is acceptable (with trade-offs noted)

### What the Platform Team Gets

- Org-wide visibility: search for open issues with label `template-sync` across all repos
- Adoption metrics: track how quickly teams pick up approved versions
- No enforcement burden: the workflow does the communication automatically

## Alternatives Considered

| Alternative | Why rejected |
|---|---|
| **GitHub Releases + manual sync** | Relies on teams watching the repo; no visibility into who's behind |
| **Auto-PR with version bumps** | Modifies workflow files without team review; bypasses SHA verification step |
| **Dependabot alone** | Proposes versions beyond approved list; creates noise and rejected PRs |
| **Fork-based model** | GitHub forks expose the repo publicly; template repos are the correct pattern for private orgs |
| **Renovate with custom datasource** | Over-engineered; requires Renovate setup on every repo |
| **Teams notification only** | No tracking, no auto-resolution, easy to miss |

## Consequences

### Positive

- Every downstream repo gets automatic, low-noise notification of approved updates
- Platform team has org-wide visibility into version adoption
- Teams retain full control over when they update
- Decision documents provide audit trail and context
- Self-healing: issues auto-close when drift is resolved

### Negative

- Requires a GitHub App and org-level secrets (one-time setup by platform team)
- Adds one scheduled workflow run per repo per week (~30 seconds, negligible cost)
- Teams must still manually edit workflow files (by design — conscious SHA verification)

### Risks

| Risk | Mitigation |
|---|---|
| Teams ignore the issue indefinitely | Platform team can query open `template-sync` issues org-wide; escalate if critical security fix is being ignored |
| Template repo is unavailable when workflow runs | curl fails gracefully; no false-positive issue created |
| GitHub App private key compromised | Revoke and regenerate in org settings; only grants read access to one repo |
| Repo created outside the org (fork) | Workflow skips gracefully via `continue-on-error` — no failure, no issue created |
| Org secrets not yet configured | Same graceful skip — workflow is inert until platform team completes one-time setup |

## Implementation

The workflow is implemented at `.github/workflows/template-sync.yml` and ships with the template.

### Authentication

The workflow needs read access to the template repo's `approved_actions.json`. Since `GITHUB_TOKEN` is scoped to the current repo only, a cross-repo token is required.

**Chosen approach: GitHub App with org-level secrets**

| Decision | Rationale |
|---|---|
| GitHub App over PAT | Short-lived tokens (1hr), not tied to a person, survives team changes, clear audit trail |
| Org-level secrets | Every repo created from the template inherits access automatically — zero per-repo setup |
| `continue-on-error` on token step | Graceful degradation if secrets aren't available (e.g. external forks) |

**Setup (one-time, org-level):**

1. Create GitHub App `template-sync-reader` at org level
   - Permissions: Repository contents → Read-only
   - Install on KiroBookOfGuidance only
2. Add org-level Actions secrets (Settings → Secrets → Actions):
   - `TEMPLATE_APP_ID` — the numeric app ID
   - `TEMPLATE_APP_PRIVATE_KEY` — the `.pem` private key contents
   - Visibility: All repositories (or selected repos using the template)

**Workflow token flow:**

```
Scheduled run triggers
    │
    ├── actions/create-github-app-token mints a 1-hour token
    │   (using org secrets TEMPLATE_APP_ID + TEMPLATE_APP_PRIVATE_KEY)
    │
    ├── curl fetches approved_actions.json from KiroBookOfGuidance
    │   (authenticated with the short-lived app token)
    │
    └── Token expires automatically after the run
```

**Failure modes:**

| Scenario | Behaviour |
|---|---|
| Org secrets not configured | Token step fails with `continue-on-error`, remaining steps skip, workflow passes |
| KiroBookOfGuidance unavailable | curl fails, no issue created, workflow passes |
| App uninstalled from template repo | Token mints but curl 404s, no issue created |
| Repo outside the org (fork) | No org secrets available, workflow skips gracefully |

**Security scan impact:** None. Secrets are in GitHub's encrypted store, not in code. gitleaks, Checkov, actionlint, and `validate_controls.py` are unaffected.

### Alternatives considered for authentication

| Alternative | Why rejected |
|---|---|
| Fine-grained PAT as repo secret | Tied to a person, requires manual rotation, doesn't scale |
| Classic PAT with `repo` scope | Over-privileged, tied to a person |
| Make approved_actions.json public | Exposes internal governance data |
| Copy approved_actions.json into each repo | Second copy to maintain, defeats single source of truth |
| `GITHUB_TOKEN` with org-wide read | Not possible — GITHUB_TOKEN is always scoped to current repo |

---

**Approved by:** Platform Team  
**Implemented:** 2026-05-28
