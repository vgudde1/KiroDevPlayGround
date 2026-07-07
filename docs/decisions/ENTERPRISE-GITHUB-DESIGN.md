# Enterprise GitHub Design Document

**Version:** 1.0  
**Date:** 12 May 2026  
**Author:** Architecture Team  
**Status:** Draft  
**Audience:** ~80 users

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [Organisation Structure](#organisation-structure)
3. [Repository Strategy](#repository-strategy)
4. [Access Control & Permissions](#access-control--permissions)
5. [Branch Protection & Merge Strategy](#branch-protection--merge-strategy)
6. [CI/CD Pipeline Standards](#cicd-pipeline-standards)
7. [Security Controls](#security-controls)
8. [Secret Management](#secret-management)
9. [Dependency Management](#dependency-management)
10. [Inner Source & Collaboration](#inner-source--collaboration)
11. [Audit, Compliance & Monitoring](#audit-compliance--monitoring)
12. [Template Repositories](#template-repositories)
13. [GitHub Actions Standards](#github-actions-standards)
14. [Environment Strategy](#environment-strategy)
15. [Onboarding & Offboarding](#onboarding--offboarding)
16. [GitHub Copilot Strategy](#github-copilot-strategy)
17. [Governance & Review Cadence](#governance--review-cadence)
18. [Licensing & Cost Management](#licensing--cost-management)
19. [Disaster Recovery](#disaster-recovery)
20. [Appendices](#appendices)

---

## 1. Executive Summary

This document defines the enterprise approach to GitHub for an organisation of approximately 80 developers, architects, and supporting roles. It establishes standards for organisation structure, repository governance, security controls, CI/CD pipelines, and operational practices that align with our SecureByDesign framework (see `~/BookOfGuidance/`).

### Goals

- Provide a secure, governed platform for source code management and CI/CD
- Enable developer productivity while maintaining security and compliance posture
- Establish consistent patterns across all teams via template repositories and reusable workflows
- Integrate with existing security tooling (Sentinel, PagerDuty, cloud-native security services)
- Support multi-cloud deployments (AWS and Azure) with OIDC-based authentication

### Platform Choice

**GitHub Enterprise Cloud** — selected for:
- No infrastructure to manage (vs GitHub Enterprise Server)
- Native integration with GitHub Actions, Dependabot, CodeQL, and Advanced Security
- SAML SSO integration with existing identity provider
- Audit log streaming to SIEM
- Enterprise Managed Users (EMU) option for strict identity control

---

## 2. Organisation Structure

### GitHub Organisation Hierarchy

```
Enterprise Account
└── Organisation: [ORG_NAME]
    ├── Teams (mapped to functional roles)
    ├── Repositories (grouped by team ownership)
    └── Projects (for cross-team coordination)
```

### Team Structure

| Team | Members (approx.) | Purpose |
|---|---|---|
| `@org/platform-engineering` | 8 | Shared infrastructure, templates, reusable workflows |
| `@org/security-team` | 4 | Security reviews, CODEOWNERS for sensitive paths |
| `@org/architecture` | 5 | Standards, architecture decisions, design reviews |
| `@org/delivery-team-1` | 12 | Product delivery |
| `@org/delivery-team-2` | 12 | Product delivery |
| `@org/delivery-team-3` | 12 | Product delivery |
| `@org/delivery-team-4` | 12 | Product delivery |
| `@org/tech-leads` | 8 | Cross-cutting technical decisions, production approvals |
| `@org/contractors` | 7 | External contributors with restricted access |

**Nested teams** are used for hierarchical permissions:
- `@org/engineering` (parent) → contains all delivery teams
- `@org/approvers` → `@org/tech-leads` + `@org/security-team` (production deployment approval)

### Naming Conventions

| Entity | Pattern | Example |
|---|---|---|
| Organisation | `[company]-[division]` | `acme-digital` |
| Teams | `kebab-case` | `delivery-team-1` |
| Repositories | `kebab-case` | `customer-portal-api` |
| Environments | `lowercase` | `dev`, `staging`, `production` |

---

## 3. Repository Strategy

### Repository Classification

| Classification | Visibility | Examples |
|---|---|---|
| **Platform** | Internal | SecureByDesign template, reusable workflows, Terraform modules |
| **Product** | Private | Application repositories, microservices |
| **Documentation** | Internal | Architecture decisions, runbooks, standards |
| **Sandbox/POC** | Private | Proof of concepts, spikes (auto-archived after 90 days) |

### Visibility Policy

- **Default visibility:** Private
- **Internal repositories:** Used for inner-source libraries and shared documentation
- **Public repositories:** Prohibited without CISO and Legal approval
- **Forks of external repos:** Private forks only; upstream sync via Dependabot or manual PR

### Repository Naming Standards

```
[team]-[service]-[type]
```

| Component | Values | Example |
|---|---|---|
| team | delivery team or domain | `payments`, `platform`, `identity` |
| service | descriptive name | `checkout-api`, `user-portal` |
| type (optional) | `infra`, `docs`, `lib` | `payments-infra` |

### Repository Lifecycle

| Stage | Action | Automation |
|---|---|---|
| Creation | From template repo only (enforced via org policy) | GitHub App / org ruleset |
| Active | Normal development | CI/CD active |
| Maintenance | Security patches only | Dependabot active, no feature work |
| Deprecated | Read-only, archived | Auto-archive after 6 months inactivity warning |
| Deleted | Removed after archive period | 90-day grace period post-archive |

### Monorepo vs Polyrepo Decision

**Default:** Polyrepo (one service = one repository)

**Monorepo permitted when:**
- Tightly coupled services sharing a data contract
- Frontend + BFF (Backend for Frontend) with shared types
- Infrastructure modules owned by a single team

**Monorepo requirements:**
- CODEOWNERS per directory
- Path-filtered CI (only build what changed)
- Clear directory structure documented in README

---

## 4. Access Control & Permissions

### Identity & Authentication

| Requirement | Implementation |
|---|---|
| SSO | SAML 2.0 via corporate IdP (Entra ID / Okta) |
| MFA | Enforced for all members (org-level setting) |
| User provisioning | SCIM from IdP (automated join/leave) |
| Session timeout | 12 hours (GitHub default with SSO) |
| Personal accounts | Prohibited for org work — Enterprise Managed Users (EMU) preferred |

### Permission Model

GitHub's built-in roles, applied via team membership:

| Role | Who | Capabilities |
|---|---|---|
| **Owner** | Platform Engineering Lead + CTO (max 3) | Full org admin, billing, security settings |
| **Admin** | Team leads (per their repos only) | Repo settings, branch protection, secrets |
| **Maintain** | Senior developers | Manage issues/PRs, no destructive settings |
| **Write** | Developers | Push to branches, create PRs |
| **Read** | Contractors, stakeholders | View code, clone, comment |

### Team-Based Access (RBAC)

```
Repository: customer-portal-api
├── @org/delivery-team-1     → Write (owns this repo)
├── @org/platform-engineering → Maintain (shared infra support)
├── @org/security-team        → Write (security fixes) + CODEOWNERS
├── @org/tech-leads           → Maintain
└── @org/contractors          → Read (unless explicitly granted Write)
```

### Contractor & External Collaborator Policy

- Contractors added to `@org/contractors` team with **Read** by default
- Write access granted per-repository only, with Tech Lead approval
- Access reviewed monthly (automated via GitHub API script)
- Removed within 24 hours of contract end (SCIM deprovisioning)
- Cannot create repositories, teams, or organisation-level resources
- Cannot access organisation secrets or environment secrets

### Personal Access Token (PAT) Policy

- **Fine-grained PATs only** (classic PATs disabled at org level)
- Maximum expiry: 90 days
- Scoped to specific repositories (no org-wide PATs)
- Require admin approval for PAT creation (org setting)
- Audit PAT usage quarterly

---

## 5. Branch Protection & Merge Strategy

### Branch Protection Rules (Organisation Rulesets)

Applied via **organisation-level rulesets** (not per-repo settings) for consistency:

#### Ruleset: `production-branches`
**Target:** `main` branch on all repositories

| Rule | Setting |
|---|---|
| Require pull request | ✅ Enabled |
| Required approvals | 1 minimum (2 for platform/security repos) |
| Dismiss stale reviews | ✅ On new commits |
| Require review from CODEOWNERS | ✅ Enabled |
| Require status checks | ✅ `security-scan`, `tests` must pass |
| Require conversation resolution | ✅ All threads resolved |
| Require linear history | ✅ Squash or rebase only |
| Block force pushes | ✅ No exceptions |
| Block deletions | ✅ No exceptions |
| Require signed commits | ⚠️ Recommended (enforced for platform repos) |
| Restrict who can push | Only via PR merge |

#### Break-Glass Emergency Access

A dedicated `@org/emergency-admins` team (max 3 members: CTO, Head of Platform, Security Architect) can bypass rulesets in genuine emergencies (e.g., critical production hotfix when CI is down):

| Control | Detail |
|---|---|
| Team | `@org/emergency-admins` — bypass actor in org rulesets |
| Membership | Max 3 named individuals, reviewed quarterly |
| Monitoring | Sentinel analytics rule fires on ANY bypass event |
| Alert | PagerDuty Critical alert (immediate) to CISO + Security team |
| Post-use | Mandatory incident report within 24 hours documenting justification |
| Audit | All bypass events logged in GitHub audit log → Sentinel |

**This team should never be used in normal operations.** Any bypass triggers the same investigation workflow as a security incident.

#### Ruleset: `release-branches`
**Target:** `release/*` branches

| Rule | Setting |
|---|---|
| Require pull request | ✅ From `main` only |
| Required approvals | 1 from `@org/tech-leads` |
| Block force pushes | ✅ |

### Branching Strategy

**Standard:** Trunk-based development with short-lived feature branches

```
main (protected, always deployable)
├── feature/JIRA-123-add-payment-flow   (max 2 days)
├── fix/JIRA-456-null-pointer           (max 1 day)
└── release/v1.2.0                      (cut from main for hotfixes)
```

**Rules:**
- Feature branches live maximum 2 working days
- No long-lived development branches
- Release branches only for hotfix scenarios
- Delete branches after merge (automated)

### Merge Strategy

| Repository Type | Merge Method | Rationale |
|---|---|---|
| Application repos | **Squash merge** | Clean linear history, one commit per feature |
| Library/SDK repos | **Rebase and merge** | Preserves distinct atomic commits for changelogs |
| Documentation repos | **Merge commit** | Preserve individual doc changes |

### Commit Message Convention

```
type(scope): description [JIRA-123]

Types: feat, fix, docs, style, refactor, test, ci, chore
Scope: component or module name
```

**Enforced via:** PR title validation in CI (commit message derived from squash merge title)

---

## 6. CI/CD Pipeline Standards

### Pipeline Architecture

All repositories use GitHub Actions with a layered approach:

```
Project Repository
├── .github/workflows/ci.yml          ← Starter (calls reusable workflows)
├── .github/workflows/deploy.yml      ← Deployment pipeline
└── .github/workflows/codeql.yml      ← SAST scanning

SecureByDesign Template Repository (centralised)
├── .github/workflows/security-scan.yml      ← Reusable: secrets + SCA + IaC
├── .github/workflows/container-scan.yml     ← Reusable: image scan + SBOM
├── .github/workflows/dast-scan.yml          ← Reusable: OWASP ZAP
└── .github/workflows/dependabot-auto-merge.yml ← Reusable: patch auto-merge
```

> **Reference:** Reusable workflows defined in `~/BookOfGuidance/.github/workflows/`

### Pipeline Security Gates

Per `secure-pipeline-standards.md` from SecureByDesign:

| Stage | Gate | Tool | Blocking? |
|---|---|---|---|
| PR | Secrets scanning | GitHub Push Protection + gitleaks | ✅ Blocks merge |
| PR | SAST | GitHub CodeQL | ✅ Critical/High block |
| PR | SCA (dependencies) | Trivy | ✅ Critical/High block |
| PR | IaC scanning | Checkov | ✅ Critical/High block |
| PR | Licence compliance | Trivy licence | ⚠️ Warn on GPL |
| Build | Container scan | Trivy / ECR scanning | ✅ Critical/High block |
| Build | SBOM generation | Syft (CycloneDX) | ✅ Must succeed |
| Staging | DAST baseline | OWASP ZAP | ⚠️ Triage within 48h |
| Weekly | DAST full scan | OWASP ZAP | ⚠️ Enters vuln management |

### Required Status Checks (Org-Wide)

These checks must pass before any PR can merge:

1. `security-scan` — secrets, SCA, IaC
2. `codeql` — SAST analysis
3. `tests` — unit and integration tests
4. `control-validation` — verifies security controls match implementation

### Workflow Permissions Standard

```yaml
# Every workflow MUST declare minimal permissions
permissions: {}

jobs:
  build:
    permissions:
      contents: read
      id-token: write  # Only if OIDC needed
```

### Self-Hosted Runners

| Use Case | Runner Type | Location |
|---|---|---|
| Standard CI/CD | GitHub-hosted (ubuntu-latest) | GitHub cloud |
| VPC-access required | Self-hosted (ephemeral) | Dedicated AWS account |
| GPU/specialised | Self-hosted (ephemeral) | Dedicated AWS account |

**Self-hosted runner requirements:**
- Ephemeral (fresh VM per job, no state persistence)
- Dedicated AWS account with restricted network
- No internet egress beyond required endpoints
- Monitored via CloudWatch + Sentinel

---

## 7. Security Controls

### GitHub Advanced Security Features

| Feature | Status | Scope |
|---|---|---|
| **Secret scanning** | ✅ Enabled org-wide | All repos |
| **Push protection** | ✅ Enabled org-wide | Blocks commits containing secrets |
| **Code scanning (CodeQL)** | ✅ Enabled | All repos with supported languages |
| **Dependabot alerts** | ✅ Enabled org-wide | All repos |
| **Dependabot security updates** | ✅ Enabled org-wide | Auto-PRs for vulnerable deps |
| **Dependency review** | ✅ Enabled | PR checks for new vulnerable deps |
| **Private vulnerability reporting** | ✅ Enabled | Security researchers can report privately |

### CODEOWNERS Enforcement

Every repository must have a `CODEOWNERS` file. Security-sensitive paths require `@org/security-team` review:

```
# Per SecureByDesign template (~/BookOfGuidance/CODEOWNERS)
.github/workflows/          @org/security-team
**/iam*.tf                  @org/security-team
**/security*.tf             @org/security-team
**/kms*.tf                  @org/security-team
**/waf*.tf                  @org/security-team
**/guardduty*.tf            @org/security-team
Dockerfile*                 @org/security-team
docker-compose*.yml         @org/security-team
package-lock.json           @org/security-team
poetry.lock                 @org/security-team
```

### Supply Chain Security

| Control | Implementation |
|---|---|
| Actions pinned to SHA | ✅ Required (not tags) — enforced via CI lint |
| Verified Actions mirror | ✅ Internal `ORG/verified-actions` repo (see below) |
| Allowed Actions list | ✅ Org setting: only verified creators + explicit allowlist |
| Fork pull request restrictions | ✅ Require approval for first-time contributors |
| SBOM on every release | ✅ CycloneDX via Syft |
| Dependency review on PRs | ✅ GitHub native dependency review action |
| Lock file integrity | ✅ Lock files committed, `--frozen-lockfile` in CI |

### Verified Actions Mirror Repository

A dedicated **internal** repository (`ORG/verified-actions`) acts as the curated, audited source for all third-party Actions consumed across the organisation:

| Aspect | Detail |
|---|---|
| Visibility | Internal |
| Ownership | `@org/platform-engineering` + `@org/security-team` |
| Contents | Forked/vendored copies of approved Actions, pinned to audited SHA |
| Update process | Platform team reviews upstream release → updates mirror → teams consume |
| Consumption | `uses: ORG/verified-actions/checkout@audited-sha` |
| Benefit | Single point of audit; immune to upstream tag mutation; org-wide update via one PR |

**Process for adding a new Action:**
1. Developer requests via issue on `ORG/verified-actions`
2. Security team reviews source, permissions required, and maintenance status
3. If approved: fork/vendor into mirror, pin to specific commit
4. Add to org Actions allowlist
5. Announce availability to teams

### GitHub Actions Allowlist

Only these Action sources are permitted:

| Source | Examples |
|---|---|
| `actions/*` | checkout, setup-node, setup-python, cache |
| `github/*` | codeql-action |
| `aws-actions/*` | configure-aws-credentials, amazon-ecr-login |
| `azure/*` | login, webapps-deploy |
| `hashicorp/*` | setup-terraform |
| `org/SecureByDesign` | Internal reusable workflows |

All others require Security Team approval and must be pinned to full commit SHA.

### NIST SP 800-207 Zero Trust Alignment

GitHub platform controls satisfy the following ZTA tenets:

| 800-207 Tenet | GitHub Implementation |
|---|---|
| 3. Per-session access | SSO with session timeout; OIDC tokens per workflow run (no persistent credentials) |
| 4. Dynamic policy | Org rulesets, CODEOWNERS, environment protection rules, team-based RBAC |
| 6. Strict auth enforcement | MFA enforced, EMU, SAML SSO, fine-grained PATs with expiry |
| 7. Asset state for trust evaluation | Audit logs → Sentinel, quarterly access reviews, Security Overview dashboard |

---

## 8. Secret Management

### Hierarchy of Secrets

| Level | Use Case | Who Can Manage |
|---|---|---|
| **Organisation secrets** | Shared across repos (e.g., OIDC role ARNs, Sentinel keys) | Org owners only |
| **Repository secrets** | Repo-specific (e.g., API keys for that service) | Repo admins |
| **Environment secrets** | Environment-scoped (e.g., prod DB credentials) | Repo admins + environment protection |

### Cloud Authentication (OIDC)

**No long-lived credentials stored in GitHub.** All cloud authentication uses OIDC federation:

| Cloud | Method | Reference |
|---|---|---|
| AWS | `aws-actions/configure-aws-credentials` with OIDC | IAM Identity Provider + Role |
| Azure | `azure/login` with Workload Identity Federation | Entra ID App Registration + Federated Credential |

**OIDC trust policy pattern (AWS):**
```json
{
  "Condition": {
    "StringEquals": {
      "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
    },
    "StringLike": {
      "token.actions.githubusercontent.com:sub": "repo:ORG_NAME/REPO_NAME:environment:production"
    }
  }
}
```

**Scoping:** Each environment (dev/staging/production) has its own IAM role with least-privilege permissions. The OIDC subject claim is scoped to `repo:org/repo:environment:env-name`.

### Prohibited Practices

- ❌ Long-lived AWS access keys or Azure client secrets in GitHub secrets
- ❌ Secrets in workflow files, code, or comments
- ❌ Org-wide secrets accessible to all repositories (scope to specific repos)
- ❌ Secrets passed as command-line arguments
- ❌ Classic PATs for automation (use GitHub Apps or fine-grained PATs)

---

## 9. Dependency Management

### Dependabot Configuration

All repositories must include `.github/dependabot.yml` (provided by SecureByDesign template):

```yaml
version: 2
updates:
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
    commit-message:
      prefix: "ci"
    groups:
      actions-minor-patch:
        update-types: ["minor", "patch"]

  # Plus ecosystems relevant to the project (pip, npm, terraform, docker)
  # Each ecosystem should use grouped updates to reduce PR noise:
  #
  # - package-ecosystem: "npm"
  #   directory: "/frontend"
  #   schedule:
  #     interval: "weekly"
  #   commit-message:
  #     prefix: "deps"
  #   groups:
  #     npm-minor-patch:
  #       update-types: ["minor", "patch"]
```

### Grouped Updates Strategy

Dependabot groups bundle multiple minor/patch updates into a single weekly PR per ecosystem:

| Benefit | Detail |
|---|---|
| Reduced CI costs | One CI run per group instead of per-dependency |
| Less reviewer fatigue | One PR to review instead of 10-20 |
| Atomic compatibility | Grouped deps tested together, catching interaction issues |
| Major versions excluded | Major bumps remain individual PRs for focused review |

### Auto-Merge Policy

Per `~/BookOfGuidance/.github/workflows/dependabot-auto-merge.yml`:

| Update Type | Action | Rationale |
|---|---|---|
| Patch version (e.g., 1.2.3 → 1.2.4) | Auto-merge after CI passes | Low risk, security fixes |
| Minor version (e.g., 1.2.0 → 1.3.0) | Manual review required | May contain breaking changes |
| Major version (e.g., 1.x → 2.x) | Manual review + Tech Lead approval | Breaking changes expected |

**Prerequisites for auto-merge:**
- Branch protection with required status checks enabled
- All CI checks (security scan, tests) must pass
- Only applies to Dependabot PRs (not human PRs)

### New Dependency Approval

Before adding a new dependency to any project:

1. Check maintenance status (last commit < 6 months, active maintainers)
2. Check security history (past CVEs, response time to reports)
3. Check licence compatibility (no GPL in proprietary code)
4. Prefer well-known packages over niche alternatives
5. Document justification in PR description
6. Pin to exact version (no open ranges)

**Blocked ecosystems:** Any package from a single-maintainer with no organisational backing requires Tech Lead approval.

---

## 10. Inner Source & Collaboration

### Inner Source Model

Internal repositories visible to all org members enable code reuse and knowledge sharing:

| Repository Type | Visibility | Contribution Model |
|---|---|---|
| Shared libraries | Internal | PR from any team, review by owning team |
| Platform tooling | Internal | PR from any team, review by platform team |
| Documentation | Internal | PR from anyone, lightweight review |
| Product repos | Private | Only assigned team members |

### Contribution Guidelines

Every internal repository must include:
- `CONTRIBUTING.md` — how to contribute, PR process, coding standards
- `README.md` — purpose, quick start, architecture overview
- `CODEOWNERS` — who reviews what
- Issue templates — bug report, feature request, security vulnerability

### Code Reuse Strategy

| Pattern | Implementation |
|---|---|
| Shared Terraform modules | `git::https://github.com/ORG/SecureByDesign.git//modules/` |
| Reusable GitHub Actions workflows | `uses: ORG/SecureByDesign/.github/workflows/security-scan.yml@SHA` |
| Shared libraries (npm/pip) | GitHub Packages (org-scoped registry) |
| API specifications | Dedicated `api-specs` repository |

### GitHub Packages

- ✅ Enabled for npm and Python packages
- ✅ Scoped to organisation (not public)
- ✅ Versioned with semantic versioning
- ✅ Published via CI only (not developer workstations)
- ✅ Vulnerability scanning via Dependabot

---

## 11. Audit, Compliance & Monitoring

### Audit Log Streaming

GitHub audit logs streamed to Microsoft Sentinel for correlation with cloud security events:

```
GitHub Audit Log → Sentinel (via GitHub connector)
    ├── Organisation events (member add/remove, repo create/delete)
    ├── Repository events (visibility change, branch protection change)
    ├── Authentication events (SSO login, PAT creation, SSH key add)
    ├── Actions events (workflow run, secret access)
    └── Security events (alert dismiss, vulnerability found)
```

> **Reference:** `~/BookOfGuidance/.kiro/settings/security-monitoring-standards.md`

### Sentinel Analytics Rules for GitHub

| Rule | Severity | Action |
|---|---|---|
| Branch protection disabled | Critical | PagerDuty alert (15 min) |
| Repository made public | Critical | PagerDuty alert (15 min) |
| Org owner added | High | PagerDuty alert (1 hour) |
| Secret scanning alert dismissed | High | Security team notification |
| Bulk repository deletion (>3 in 1 hour) | Critical | PagerDuty + auto-investigation |
| PAT created with broad scope | Medium | Weekly review queue |
| Failed SSO login (>5 in 10 min) | Medium | Security team notification |
| Workflow modified outside PR | High | PagerDuty alert (1 hour) |

### Compliance Reporting

| Requirement | Evidence Source | Frequency |
|---|---|---|
| Access reviews | GitHub API → team membership report | Quarterly |
| MFA enforcement | Org security settings audit | Monthly (automated) |
| Branch protection compliance | Org rulesets audit | Continuous (rulesets enforce) |
| Secret rotation | PAT expiry report | Monthly |
| Dependency vulnerability status | Dependabot alerts dashboard | Weekly |
| SBOM inventory | Build artifacts (S3/GitHub Releases) | Per release |

### GitHub Security Overview Dashboard

Use GitHub's built-in Security Overview (Enterprise level) to track:
- Open Dependabot alerts by severity across all repos
- Code scanning alerts by severity
- Secret scanning alerts (open vs resolved)
- Coverage gaps (repos without scanning enabled)

---

## 12. Template Repositories

### Template Strategy

All new repositories must be created from an approved template:

| Template | Use Case | Contents |
|---|---|---|
| **SecureByDesign** | Full-stack applications | Steering files, CI workflows, CODEOWNERS, Dependabot config, security baseline modules |
| **service-template** | Backend microservice | Dockerfile, CI/CD, health check, OpenAPI stub |
| **frontend-template** | React SPA | Vite config, CI/CD, accessibility testing |
| **terraform-module** | Shared IaC modules | Module structure, validation CI, documentation template |
| **documentation** | Docs-only repos | MkDocs/Docusaurus config, CI for link checking |

> **Primary template:** `~/BookOfGuidance/` (SecureByDesign) — provides the security foundation for all project types.

### What Templates Provide

From SecureByDesign template (day-one security):
- `.kiro/settings/` — 14 steering files for AI-assisted development
- `.github/workflows/ci.yml` — security scanning on every PR
- `.github/workflows/codeql.yml` — SAST scanning
- `.github/workflows/dependabot-auto-merge.yml` — patch auto-merge
- `.github/dependabot.yml` — dependency update configuration
- `CODEOWNERS` — security-sensitive path reviews
- `docs/compliance/control-standard-mapping.csv` — compliance evidence framework

### Template Maintenance

- Templates owned by `@org/platform-engineering`
- Changes require review from `@org/security-team`
- Versioned via tags (repos reference specific template version)
- Quarterly review for currency (new tools, updated standards)
- Breaking changes communicated via internal tech newsletter
- **Downstream drift detection:** `template-sync.yml` workflow runs weekly in every downstream repo, compares action versions against `approved_actions.json`, and opens an issue if behind

### Template-to-Downstream Communication

The template ships a `template-sync.yml` workflow that automatically notifies downstream repos when the approved actions list is updated. This requires a GitHub App for cross-repo read access:

| Component | Purpose |
|---|---|
| GitHub App `template-sync-reader` | Grants read-only access to KiroBookOfGuidance contents |
| Org secret `TEMPLATE_APP_ID` | App identifier, available to all repos |
| Org secret `TEMPLATE_APP_PRIVATE_KEY` | App private key for token minting |
| `template-sync.yml` | Ships with template, runs weekly, opens issues on drift |

See `docs/decisions/template-sync-design.md` for full design rationale.

### SecureByDesign Repository Protection

The `ORG/SecureByDesign` template is the most security-critical repository in the organisation — any change propagates to the entire fleet. It has the strictest CODEOWNERS and protection:

```
# CODEOWNERS for SecureByDesign itself (strictest in the org)
*                           @org/platform-engineering @org/security-team
.github/workflows/          @org/security-team @org/architecture
.kiro/settings/             @org/architecture @org/security-team
modules/                    @org/security-team @org/platform-engineering
```

| Protection | Setting |
|---|---|
| Required approvals | **2** (one from platform, one from security) |
| CODEOWNERS review | ✅ Mandatory for all paths |
| Signed commits | ✅ Required |
| Dismiss stale reviews | ✅ On any new commit |
| Restrict who can merge | `@org/platform-engineering` + `@org/security-team` only |
| No bypass actors | Even `@org/emergency-admins` cannot bypass (requires manual org owner intervention) |

---

## 13. GitHub Actions Standards

### Workflow Authoring Rules

| Rule | Rationale |
|---|---|
| Pin all third-party Actions to full commit SHA | Prevent supply chain attacks via tag mutation |
| Declare `permissions: {}` at workflow level | Least privilege by default |
| Grant permissions per-job only | Minimise blast radius |
| Use reusable workflows for shared logic | Single source of truth, easier updates |
| No `pull_request_target` with PR head checkout | Prevents pwn request attacks |
| Secrets via OIDC, not stored credentials | No long-lived credentials |
| Timeout on all jobs (`timeout-minutes`) | Prevent runaway billing |

### Reusable Workflow Consumption

```yaml
# Correct: pin to SHA, minimal permissions
jobs:
  security:
    uses: ORG/SecureByDesign/.github/workflows/security-scan.yml@abc123def456
    permissions:
      contents: read
      security-events: write
```

### GitHub Actions Billing Controls

| Control | Setting |
|---|---|
| Spending limit | Set monthly cap (alert at 80%) |
| Included minutes | GitHub Enterprise: 50,000 min/month |
| Concurrency limits | Max 20 concurrent jobs per org |
| Job timeout | Default 60 min, max 360 min |
| Artifact retention | 30 days (reduced from 90 default) |
| Log retention | 90 days |

### Custom Actions (Internal)

Internal composite actions stored in `ORG/github-actions` repository:
- `setup-project` — language detection, dependency install, cache setup
- `deploy-aws` — OIDC login, deploy to environment
- `deploy-azure` — OIDC login, deploy to environment
- `notify-teams` — standardised deployment notifications

---

## 14. Environment Strategy

### GitHub Environments per Repository

| Environment | Protection | Deployment Source | Secrets Scope |
|---|---|---|---|
| `dev` | None — auto-deploy | Any branch | Dev AWS/Azure role |
| `staging` | Security gates must pass | `main` branch | Staging AWS/Azure role |
| `production` | Required reviewers + 5 min wait | `main` branch only | Prod AWS/Azure role |

### Environment-Specific OIDC Roles

Each environment maps to a dedicated cloud IAM role with least-privilege:

```
dev        → arn:aws:iam::DEV_ACCOUNT:role/github-actions-dev
staging    → arn:aws:iam::STAGING_ACCOUNT:role/github-actions-staging
production → arn:aws:iam::PROD_ACCOUNT:role/github-actions-prod
```

OIDC subject claims scoped per environment prevent cross-environment access.

### Deployment Flow

```
PR merged to main
  → Deploy to dev (automatic)
  → Deploy to staging (automatic, security gates pass)
  → Deploy to production (manual approval from @org/approvers, 5 min wait)
  → Health check → auto-rollback on failure
```

---

## 15. Onboarding & Offboarding

### New Joiner (Day 1)

| Step | Method | Owner |
|---|---|---|
| IdP account created | HR process | IT |
| SCIM provisions GitHub EMU account | Automated via IdP | IT |
| Added to appropriate team(s) | Team lead request via IdP group | Line manager |
| Completes security awareness training | LMS | New joiner |
| Receives onboarding guide (branching, PR process, CI) | Automated email/wiki link | Platform team |
| MFA verified | Enforced at org level | New joiner |

### Offboarding (Same Day)

| Step | Method | Owner |
|---|---|---|
| IdP account disabled | HR process | IT |
| SCIM removes GitHub access | Automated | IT |
| PATs revoked | Automated via API | Platform team |
| SSH keys removed | Automated via API | Platform team |
| Active PRs reassigned | Manual check | Team lead |
| Verify removal in audit log | Sentinel alert | Security team |

### Role Change

When a team member moves teams:
- IdP group membership updated → SCIM syncs team membership
- Old team access removed automatically
- New team access granted automatically
- No manual GitHub configuration required

---

## 16. GitHub Copilot Strategy

### Tier Selection

| Tier | Price (per user/month) | Key Differentiator | Recommendation |
|---|---|---|---|
| Copilot Individual | $10 | No org controls, no content exclusions | ❌ Prohibited |
| Copilot Business | $19 | Org-level policy, content exclusions, no data retention by GitHub | ✅ Default for developers |
| Copilot Enterprise | $39 | + Knowledge bases from internal repos, Bing search, PR summaries | ⚠️ Consider for senior/architecture roles |

**Recommendation:** Copilot Business for all developers (est. 60 seats), Copilot Enterprise for architecture/platform team (est. 12 seats) if internal knowledge base features justify the uplift.

### Data Governance & Privacy

| Concern | Copilot Business/Enterprise Control |
|---|---|
| Code snippets sent to GitHub | Prompts processed, **not retained** for model training |
| Suggestions matching public code | ✅ Block — enable "Suggestions matching public code" filter |
| Telemetry/code snippet collection | ✅ Opt out at org level |
| Content exclusions | ✅ Exclude sensitive repos/paths from Copilot context |
| Data residency | Processed in GitHub's infrastructure (US/EU based on Enterprise agreement) |
| IP indemnity | ✅ Included with Copilot Business/Enterprise |

### Content Exclusion Policy

Copilot must be excluded from reading/suggesting based on these paths:

```yaml
# In org-level Copilot settings → Content exclusions
- "ORG/SecureByDesign"                    # Security templates propagate org-wide
- "ORG/verified-actions"                  # Curated supply chain
- "ORG/*/modules/security-baseline/**"    # Security infrastructure
- "ORG/*/.github/workflows/**"            # CI/CD pipeline definitions
- "ORG/*/terraform/**/iam*.tf"            # IAM policies
- "ORG/*/terraform/**/kms*.tf"            # Encryption keys
- "ORG/*/**/*secret*"                     # Anything with 'secret' in path
- "ORG/*/**/.env*"                        # Environment files
```

### Acceptable Use Policy

All Copilot users must acknowledge:

| Rule | Rationale |
|---|---|
| Review all suggestions before accepting | Copilot can produce insecure or incorrect code |
| Do not paste secrets/credentials into Copilot Chat | Prompts are transmitted to GitHub's API |
| Do not use Copilot to generate security controls without review | Security team must validate |
| Report any suggestion containing internal/proprietary code from other repos | Potential context leakage |
| Do not disable content exclusions locally | Org policy overrides individual settings |
| Copilot output is not a substitute for code review | Normal PR process still applies |

### Productivity Metrics

Track adoption and value to justify ongoing spend:

| Metric | Source | Target |
|---|---|---|
| Acceptance rate | Copilot usage dashboard | > 25% (industry average ~30%) |
| Active users / licensed seats | Copilot admin dashboard | > 80% (remove unused seats quarterly) |
| PR cycle time (before/after) | GitHub Insights | Measurable reduction |
| Lines of code suggested vs written | Copilot dashboard | Informational |
| Security findings in Copilot-assisted PRs | CodeQL + Trivy | No increase vs baseline |

### Rollout Plan

| Phase | Scope | Duration | Gate to Next |
|---|---|---|---|
| 1. Pilot | Platform team + 1 delivery team (20 seats) | 4 weeks | Acceptable use policy signed, no data incidents |
| 2. Expand | All developers (60 seats) | 4 weeks | Productivity metrics positive, security findings stable |
| 3. Enterprise features | Architecture + platform (12 seats Enterprise tier) | Ongoing | Knowledge base value demonstrated |

### Copilot for PRs (Enterprise Only)

If Copilot Enterprise is adopted:
- ✅ PR summaries — auto-generated descriptions (reviewer still required)
- ✅ Code review suggestions — Copilot comments on PRs (advisory, not blocking)
- ❌ Auto-merge based on Copilot review — prohibited (human review mandatory)

---

## 17. Governance & Review Cadence

| Activity | Frequency | Owner | Deliverable |
|---|---|---|---|
| Access review (team membership, PATs) | Quarterly | Security team | Audit report |
| Template repository update | Quarterly | Platform engineering | Release notes |
| Org ruleset review | Quarterly | Architecture team | Change log |
| Security scanning effectiveness | Monthly | Security team | Metrics dashboard |
| Dependabot alert triage | Weekly | Tech leads | Resolved/suppressed alerts |
| Stale repository review | Quarterly | Platform engineering | Archive candidates |
| Actions spending review | Monthly | Platform engineering | Cost report |
| GitHub Advanced Security coverage | Monthly | Security team | Coverage gaps report |

### Decision Authority

| Decision | Approver |
|---|---|
| New repository creation | Team lead |
| Repository visibility change | CISO + Architecture |
| New team creation | Architecture team |
| Org owner addition | CTO |
| Template change (security-impacting) | Security team |
| Exception to branch protection | Security Architect |
| New third-party Action approval | Security team |
| Self-hosted runner deployment | Platform engineering + Security |

---

## 18. Licensing & Cost Management

### GitHub Enterprise Cloud — Monthly Cost Estimate (80 users)

| Line Item | Unit Cost | Qty | Monthly Cost |
|---|---|---|---|
| Enterprise Cloud seats | $21/user/month | 80 | $1,680 |
| GitHub Advanced Security (GHAS) | $49/committer/month | 60 (active committers) | $2,940 |
| Copilot Business | $19/user/month | 60 | $1,140 |
| Copilot Enterprise (optional) | $39/user/month | 12 | $468 |
| Actions minutes (included: 50,000) | Overage: $0.008/min (Linux) | — | $0 (within included) |
| Packages storage (included: 50 GB) | Overage: $0.25/GB | — | $0 (within included) |
| LFS storage | $5/50GB pack | As needed | ~$5 |
| **Total (with Copilot Business only)** | | | **~$5,765/month** |
| **Total (with Copilot Enterprise for 12)** | | | **~$6,233/month** |

> **Note:** GHAS is charged per unique committer (not per seat). If only 60 of 80 users commit code, you pay for 60. Prices are list price as of May 2026 — negotiate with GitHub sales for enterprise discounts (typically 10-20% on annual commitment).

### Annual Budget Summary

| Scenario | Annual Cost |
|---|---|
| Minimum (Enterprise Cloud + GHAS, no Copilot) | ~$55,440 |
| Recommended (+ Copilot Business for devs) | ~$69,180 |
| Full (+ Copilot Enterprise for architects) | ~$74,796 |

### Cost Optimisation Controls

| Control | Saving |
|---|---|
| Remove inactive Copilot seats quarterly | ~$19-39/seat/month recovered |
| GHAS charged on active committers only | Read-only users don't count |
| Artifact retention reduced to 30 days | Storage savings |
| Grouped Dependabot PRs | Fewer CI runs per week |
| Concurrency limits on Actions | Prevent runaway parallel jobs |
| Self-hosted runners for heavy workloads | Cheaper than GitHub-hosted at scale |
| Annual commitment discount | Negotiate 10-20% with GitHub sales |

### Copilot ROI Justification

| Metric | Conservative Estimate |
|---|---|
| Developer time saved | 20-30 min/day per developer |
| At average loaded cost of £500/day | £166-250/day saved per developer |
| For 60 developers | £10,000-15,000/day potential |
| Copilot cost for 60 users | ~£900/month ($1,140) |
| **Break-even** | **< 1 hour of collective productivity gain per month** |

### What's NOT Included (Separate Budgets)

- Self-hosted runner infrastructure (AWS compute costs)
- DAST scanning tool licences (if not using ZAP open source)
- PagerDuty integration costs
- Sentinel ingestion costs for audit log streaming
- Training and onboarding time

---

## 18. Disaster Recovery

### GitHub Availability

GitHub Enterprise Cloud SLA: 99.9% uptime. GitHub manages infrastructure DR.

### Our Responsibilities

| Risk | Mitigation |
|---|---|
| Accidental repository deletion | 90-day recovery window (GitHub support) + org ruleset blocks deletion |
| Accidental branch deletion | Branch protection blocks `main` deletion; reflog for others |
| Compromised org owner account | Max 3 owners, MFA enforced, Sentinel alerts on owner changes |
| GitHub outage (extended) | Local clones are full copies; CI pauses but code is safe |
| Supply chain attack via Actions | Allowlist + SHA pinning + CODEOWNERS on workflow files |
| Secrets exposure | Push protection blocks; rotation runbook; Sentinel alert |

### Backup Strategy

- All repositories are distributed (every clone is a full backup)
- Critical repos: nightly mirror to secondary location (AWS CodeCommit or Azure DevOps) via scheduled Action
- GitHub Packages: critical internal packages mirrored to private registry
- Audit logs: streamed to Sentinel (retained per Sentinel retention policy)

### Incident Response for GitHub Security Events

Per `~/BookOfGuidance/.kiro/settings/incident-response-standards.md`:

1. Sentinel detects anomaly (e.g., branch protection disabled, repo made public)
2. PagerDuty alerts on-call engineer
3. Containment: revert change via API, suspend compromised account
4. Investigation: audit log review in Sentinel
5. Recovery: restore settings, rotate affected credentials
6. Post-incident review within 5 business days

---

## 19. Appendices

### Appendix A: Organisation Settings Checklist

- [ ] SAML SSO configured and enforced
- [ ] SCIM provisioning enabled
- [ ] MFA required for all members
- [ ] Default repository visibility: Private
- [ ] Base permissions: Read (not Write)
- [ ] Fork policy: Internal forks only
- [ ] Actions: Restricted to allowlisted sources
- [ ] Actions: Fork PR workflows require approval
- [ ] Classic PATs: Disabled
- [ ] Fine-grained PATs: Require admin approval
- [ ] Secret scanning: Enabled org-wide
- [ ] Push protection: Enabled org-wide
- [ ] Dependabot alerts: Enabled org-wide
- [ ] Dependabot security updates: Enabled org-wide
- [ ] Dependency graph: Enabled org-wide
- [ ] Organisation rulesets: Deployed (production-branches, release-branches)
- [ ] Audit log streaming: Configured to Sentinel
- [ ] GitHub Advanced Security: Enabled for all repos
- [ ] Member privileges: Cannot create public repos
- [ ] Member privileges: Cannot invite outside collaborators (admin only)

### Appendix B: Repository Creation Checklist

- [ ] Created from approved template (SecureByDesign or derivative)
- [ ] Team ownership assigned
- [ ] CODEOWNERS file present and correct
- [ ] Branch protection inherited from org rulesets
- [ ] Environments configured (dev, staging, production)
- [ ] OIDC roles created in target cloud accounts
- [ ] Dependabot ecosystems uncommented for project languages
- [ ] CodeQL language matrix updated
- [ ] README with purpose, architecture, and quick start
- [ ] First security scan passes cleanly

### Appendix C: Related Documents

| Document | Location |
|---|---|
| SecureByDesign Template | `~/BookOfGuidance/` |
| Secure Pipeline Standards | `~/BookOfGuidance/.kiro/settings/secure-pipeline-standards.md` |
| Technical Steering Standards | `~/BookOfGuidance/.kiro/settings/technical-steering-standards.md` |
| Security Governance Standards | `~/BookOfGuidance/.kiro/settings/security-governance-standards.md` |
| Security Monitoring Standards | `~/BookOfGuidance/.kiro/settings/security-monitoring-standards.md` |
| Vulnerability Management Standards | `~/BookOfGuidance/.kiro/settings/vulnerability-management-standards.md` |
| Incident Response Standards | `~/BookOfGuidance/.kiro/settings/incident-response-standards.md` |
| Control-Standard Mapping | `~/BookOfGuidance/docs/compliance/control-standard-mapping.md` |

### Appendix D: Key Decisions Log

| # | Decision | Rationale | Alternative Considered |
|---|---|---|---|
| 1 | GitHub Enterprise Cloud (not Server) | Zero infrastructure ops, native Advanced Security, EMU support | GitHub Enterprise Server (self-hosted) |
| 2 | Enterprise Managed Users (EMU) | Full identity control via IdP, no personal account mixing | Standard org with SSO |
| 3 | Organisation rulesets (not repo-level) | Consistent enforcement, cannot be bypassed by repo admins | Per-repo branch protection |
| 4 | OIDC for all cloud auth | No long-lived credentials, environment-scoped, auditable | Stored access keys |
| 5 | Trunk-based development | Short feedback loops, always-deployable main, suits CI/CD | Gitflow |
| 6 | Squash merge default | Clean history, one commit per feature, easier revert | Merge commits |
| 7 | Reusable workflows (centralised) | Single update point, consistent security gates | Copy-paste workflows |
| 8 | SHA-pinned Actions only | Prevents tag mutation supply chain attacks | Tag-based pinning |
| 9 | Dependabot auto-merge (patches) | Reduces toil, keeps dependencies current | Manual review for all |
| 10 | Audit logs to Sentinel | Correlate with cloud + network security events | Standalone SIEM |

---

**Document Version:** 1.0  
**Created:** 12 May 2026  
**Next Review:** August 2026  
**Owner:** Architecture Team  
**Approved By:** [Pending]
