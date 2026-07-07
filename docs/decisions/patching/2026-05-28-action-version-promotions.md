# Patching Decision: GitHub Actions Version Promotions

**Date:** 2026-05-28  
**Status:** Pending Approval  
**Author:** Platform Team (AI-assisted review)  
**Triggered by:** Dependabot PRs #1–#5 on BCPVault/BCPvault

---

## Summary

Dependabot raised 5 PRs proposing GitHub Actions version bumps on a downstream repo (BCPvault). None of the proposed versions were in the approved list, so all were initially blocked.

Investigation revealed two issues:

1. **Template drift** — 3 actions in the KiroBookOfGuidance template are already ahead of `approved_actions.json` (the list was never updated when the template was)
2. **Legitimate upgrades available** — the 5 Dependabot-proposed versions are safe to adopt in the template itself, bringing security improvements and addressing deprecations

This document assesses all 8 version changes and recommends promoting them through the template and approved list together.

---

## Trigger

Dependabot raised 5 PRs against BCPvault:

| PR | Action | Proposed Version | Template Currently Uses |
|---|---|---|---|
| #1 | `zaproxy/action-full-scan` | v0.13.0 | v0.12.0 |
| #2 | `actions/checkout` | v6.0.2 | v4.2.2 |
| #3 | `actions/setup-python` | v6.2.0 | v5.6.0 |
| #4 | `aws-actions/configure-aws-credentials` | v6.1.2 | v4 |
| #5 | `github/codeql-action` | v4.36.0 | v3.28.16 |

Additionally, 3 actions in the template are ahead of the approved list:

| Action | Approved List | Template Uses |
|---|---|---|
| `actions/upload-artifact` | v4.6.2 | v7.0.1 |
| `hashicorp/setup-terraform` | v3.1.2 | v4.0.1 |
| `actions/github-script` | v7 | v9.0.0 |

---

## Research

### Part A: Template Ahead of Approved List (align approved list to template)

#### 1. `actions/upload-artifact` v4.6.2 → v7.0.1

| Attribute | Finding |
|---|---|
| Publisher | GitHub (first-party `actions/` org) |
| Release date | Apr 10, 2026 |
| SHA verified | `043fb46d1a93c77aae656e7c1c64a875d1fc6a0a` ✅ matches v7.0.1 tag |
| Breaking changes | None for our usage |
| Security impact | **Positive** — adds `artifact-digest` output (SHA-256 integrity verification) |
| New features | `archive: false` (unzipped uploads), `compression-level`, `overwrite` |
| Node runtime | Upgraded to Node 20+ |
| Template usage | `container-scan.yml` — SBOM upload only |

**Risk: LOW ✅**

#### 2. `hashicorp/setup-terraform` v3.1.2 → v4.0.1

| Attribute | Finding |
|---|---|
| Publisher | HashiCorp (verified partner, GitHub Marketplace) |
| Release date | May 12, 2026 |
| SHA verified | `dfe3c3f87815947d99a8997f908cb6525fc44e9e` ✅ matches v4.0.1 tag |
| Breaking changes | Node runtime upgrade (Node 20 → Node 24) only |
| Security impact | Neutral — no changes to credential handling or download logic |
| Template usage | `ci.yml` — `terraform init -backend=false` + `terraform validate` only |

**Risk: LOW ✅**

#### 3. `actions/github-script` v7 → v9.0.0

| Attribute | Finding |
|---|---|
| Publisher | GitHub (first-party `actions/` org) |
| Release date | Apr 9, 2026 |
| SHA verified | `3a2844b7e9c422d3c10d287c895573f7108da1b3` ✅ matches v9.0.0 tag |
| Breaking changes | `require('@actions/github')` no longer works (ESM-only migration) |
| Security impact | Neutral |
| New features | `getOctokit` factory injected into script context |
| Template impact | **None** — no scripts use `require('@actions/github')` |
| Downstream impact | Low — custom `github-script` blocks using `require()` will need refactoring |

**Risk: LOW-MEDIUM ⚠️** (downstream breaking change potential)

---

### Part B: Dependabot-Proposed Versions (update template then promote)

#### 4. `actions/checkout` v4.2.2 → v6.0.2

| Attribute | Finding |
|---|---|
| Publisher | GitHub (first-party `actions/` org) |
| Release date | v6.0.2 released Jan 9, 2026 |
| Version path | v4.2.2 → v5.0.0 (Node 24) → v6.0.0 (persist-creds change) → v6.0.2 |
| Breaking changes | **v5:** Node 24 runtime (requires Actions Runner v2.327.1+) |
| | **v6:** Credential persistence moved to separate file under `$RUNNER_TEMP` instead of `.git/config`. Requires Actions Runner v2.329.0+ for Docker container actions. |
| Security impact | **Positive** — credentials no longer stored in `.git/config` where they could be accidentally committed or leaked to subprocesses |
| Functional impact | None for standard usage. No workflow changes required. |
| Template impact | All workflows use basic checkout. Safe to adopt. |
| Downstream impact | Low — only Docker container actions reading `.git/config` directly are affected |

**Risk: LOW ✅ — Security improvement.**

#### 5. `actions/setup-python` v5.6.0 → v6.2.0

| Attribute | Finding |
|---|---|
| Publisher | GitHub (first-party `actions/` org) |
| Version path | v5.6.0 → v6.0.0 → v6.2.0 |
| Breaking changes | Node 24 runtime upgrade only |
| Security impact | Neutral |
| Functional impact | None — same Python version resolution, caching, and setup behaviour |
| Template impact | Used in `ci.yml`, `security-scan.yml`, `design-automation.yml`. No change needed. |

**Risk: LOW ✅**

#### 6. `aws-actions/configure-aws-credentials` v4 → v6.1.2

| Attribute | Finding |
|---|---|
| Publisher | AWS (verified partner org `aws-actions`) |
| Version path | v4.x → v5.0.0 → v6.0.0 → v6.1.2 |
| Breaking changes | **v5/v6:** Removed `aws-access-key-id` / `aws-secret-access-key` inputs. OIDC (`role-to-assume`) is now the only supported auth method. |
| Security impact | **Positive** — enforces OIDC-only auth, aligning with `secure-pipeline-standards.md` |
| Template impact | `design-automation.yml` uses `role-to-assume` exclusively — fully compatible |
| Downstream impact | **Medium** — any project still using long-lived credential inputs will break. Our standards already prohibit this pattern. |

**Risk: LOW-MEDIUM ⚠️ — Enforces existing OIDC-only policy.**

#### 7. `github/codeql-action` v3.28.16 → v4.36.0

| Attribute | Finding |
|---|---|
| Publisher | GitHub (first-party `github/` org) |
| Breaking changes | Node 24 runtime. Removed deprecated `add-snippets` input (not used in template). |
| Security impact | Neutral — same CodeQL engine |
| Template impact | `codeql.yml` uses `init`, `autobuild`, `analyze`, `upload-sarif` — all unchanged in v4 |
| Urgency | **High** — v3 deprecated Apr 30, 2026. No longer receives CodeQL engine updates. Staying on v3 means missing new vulnerability detections. |

**Risk: LOW ✅ — Urgent. v3 is deprecated.**

#### 8. `zaproxy/action-full-scan` v0.12.0 → v0.13.0

| Attribute | Finding |
|---|---|
| Publisher | ZAP (OWASP project, verified partner) |
| Breaking changes | None — minor version bump |
| Security impact | Positive — newer ZAP Docker image with latest vulnerability checks |
| Template impact | `dast-scan.yml` uses basic inputs — unaffected |

**Risk: LOW ✅**

---

## Recommendation

**Approve all 8 version promotions.** No security regressions identified. Two provide active security improvements (checkout v6, configure-aws-credentials v6) and one addresses a deprecation (codeql-action v4).

### Implementation order

1. **Immediate** — Align `approved_actions.json` to template (Part A: 3 actions already in use)
2. **Update template workflows** — Adopt the 5 Dependabot-proposed versions in KiroBookOfGuidance (Part B)
3. **Update `approved_actions.json`** — Promote all 5 new versions once template is updated
4. **Add dependabot ignore rules** — Prevent future unapproved major bumps on downstream repos
5. **Tag release** — Notify downstream consumers

### Changes to `approved_actions.json`

**Part A (align to template — immediate):**

```json
{ "action": "actions/upload-artifact", "version": "v7.0.1", "sha": "043fb46d1a93c77aae656e7c1c64a875d1fc6a0a" }
{ "action": "hashicorp/setup-terraform", "version": "v4.0.1", "sha": "dfe3c3f87815947d99a8997f908cb6525fc44e9e" }
{ "action": "actions/github-script", "version": "v9.0.0", "sha": "3a2844b7e9c422d3c10d287c895573f7108da1b3" }
```

**Part B (after template workflows updated):**

```json
{ "action": "actions/checkout", "version": "v6.0.2", "sha": "<verify from GitHub API>" }
{ "action": "actions/setup-python", "version": "v6.2.0", "sha": "<verify from GitHub API>" }
{ "action": "aws-actions/configure-aws-credentials", "version": "v6.1.2", "sha": "<verify from GitHub API>" }
{ "action": "github/codeql-action", "version": "v4.36.0", "sha": "<verify from GitHub API>" }
{ "action": "zaproxy/action-full-scan", "version": "v0.13.0", "sha": "<verify from GitHub API>" }
```

### Template workflow files to update (Part B)

```
actions/checkout                        → v6.0.2   (all workflow files)
actions/setup-python                    → v6.2.0   (ci.yml, security-scan.yml, design-automation.yml)
aws-actions/configure-aws-credentials   → v6.1.2   (design-automation.yml)
github/codeql-action                    → v4.36.0  (codeql.yml, security-scan.yml)
zaproxy/action-full-scan                → v0.13.0  (dast-scan.yml)
```

### Dependabot configuration

No ignore rules. Dependabot raises PRs for all version bumps (patch, minor, major). The governance process handles them:

- **Patch** → auto-merged by `dependabot-auto-merge.yml`
- **Minor** → human reviews and merges
- **Major** → triggers the `patching-review` skill → decision document → approve/reject

---

## Downstream Communication

### Who is affected

Any team that has cloned or forked from the KiroBookOfGuidance template.

### Communication channels

1. **GitHub Release** — Tag a new release on KiroBookOfGuidance (e.g. `v1.4.0`) with release notes
2. **CHANGELOG.md** — Entry documenting all 8 promotions
3. **Teams advisory** — Post for breaking changes (github-script v9, configure-aws-credentials v6)

### What downstream consumers need to do

| If they... | Action required |
|---|---|
| Use template workflows unmodified | Pull latest from template — no code changes needed |
| Have custom `github-script` blocks using `require('@actions/github')` | Refactor to use injected `getOctokit` (see Advisory 1) |
| Use `aws-access-key-id` / `aws-secret-access-key` in workflows | **Must migrate to OIDC** before updating (see Advisory 2) |
| Have their own `approved_actions.json` copy | Update to match new versions |
| Have open Dependabot PRs for these actions | Close them; pull template update instead |

### Advisory 1: `actions/github-script` v9 (ESM migration)

```yaml
# Before (v7) — if you used require():
- uses: actions/github-script@v7
  with:
    script: |
      const { getOctokit } = require('@actions/github')
      const client = getOctokit('other-token')

# After (v9) — use injected getOctokit:
- uses: actions/github-script@v9
  with:
    script: |
      const client = getOctokit('other-token')
```

Standard usage (`github.rest.*`) is unaffected.

### Advisory 2: `aws-actions/configure-aws-credentials` v6 (OIDC-only)

```yaml
# REMOVED in v6 — will fail:
- uses: aws-actions/configure-aws-credentials@v6
  with:
    aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}

# Required pattern (already mandated by our standards):
- uses: aws-actions/configure-aws-credentials@v6
  with:
    role-to-assume: ${{ secrets.AWS_ROLE_ARN }}
    aws-region: eu-west-2
```

### Advisory 3: `github/codeql-action` v4 (v3 deprecated)

v3 reached end-of-life Apr 30, 2026. It no longer receives CodeQL engine updates. Migration is a version number change only.

### Advisory 4: `actions/checkout` v6 (credential security improvement)

v6 moves persisted credentials from `.git/config` to a separate file under `$RUNNER_TEMP`. Transparent for standard usage. Only Docker container actions reading `.git/config` directly need Actions Runner v2.329.0+.

---

## Approval

- [ ] Security Architect reviewed
- [ ] Platform Team Lead approved
- [ ] Part A implemented (approved_actions.json aligned to template)
- [ ] Part B implemented (template workflows updated + approved_actions.json promoted)
- [ ] Dependabot ignore rules added
- [ ] Release tagged
- [ ] Downstream communication sent

---

**Document Version:** 2.0  
**Next Review:** On next Dependabot major version PR
