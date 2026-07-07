# Secure Pipeline Standards

**Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Architecture Team + Security Team

---

## Overview

This document defines security requirements for CI/CD pipelines built on GitHub Actions. It covers security scanning gates, artifact integrity, environment protection, and pipeline hardening. These standards supplement the CI/CD requirements in technical-steering-standards.md.

---

## Pipeline Security Gates

### Gate Model

Every pipeline must enforce security gates at each stage. A gate failure at Critical/High severity blocks progression.

```
Code → [SAST + Secrets + SCA + IaC Scan] → Build → [Container Scan + SBOM] → Deploy to Staging → [DAST] → Approval → Deploy to Prod
```

### Gate Requirements by Stage

| Stage | Security Gate | Tool | Blocking? |
|---|---|---|---|
| Pull Request | SAST | GitHub CodeQL | ❌ Critical/High block merge |
| Pull Request | Secrets scanning | GitHub push protection + gitleaks | ❌ Block merge |
| Pull Request | SCA (dependency vulnerabilities) | Dependabot / Trivy | ❌ Critical/High block merge |
| Pull Request | IaC scanning | Checkov + tfsec | ❌ Critical/High block merge |
| Pull Request | Licence compliance | Trivy licence scan | ⚠️ Warn on GPL in proprietary |
| Build | Container image scan | Trivy / ECR scanning | ❌ Critical/High block build |
| Build | SBOM generation | Syft (CycloneDX) | ✅ Must succeed |
| Post-deploy (staging) | DAST baseline | OWASP ZAP | ⚠️ Warn, triage within 48h |
| Post-deploy (staging) | API security test | Schemathesis (if OpenAPI spec) | ⚠️ Warn, triage within 48h |
| Weekly (staging) | DAST full scan | OWASP ZAP | ⚠️ Findings enter vuln management |

---

## GitHub Actions Hardening

### Workflow Security

- ✅ Pin all third-party Actions to full commit SHA (not tags)
- ✅ Use `permissions` block in every workflow (least privilege)
- ✅ Default `permissions: {}` at workflow level, grant per-job
- ✅ Use `CODEOWNERS` to require review for workflow file changes (`.github/workflows/`)
- ✅ Disable `pull_request_target` with `checkout` of PR head (prevents pwn requests)

**Example permissions block:**
```yaml
permissions: {}

jobs:
  build:
    permissions:
      contents: read
      id-token: write  # for OIDC
```

### Secrets Management in Pipelines

- ✅ Use GitHub Actions OIDC for cloud authentication (no long-lived credentials)
- ✅ AWS: `aws-actions/configure-aws-credentials` with OIDC (IAM role federation)
- ✅ Azure: `azure/login` with OIDC (Workload Identity Federation via Entra ID)
- ✅ Secrets stored in GitHub repository/organisation secrets (encrypted)
- ✅ Environment-scoped secrets for production (separate from dev/staging)
- ✅ Never echo secrets in logs (`add-mask` for dynamic values)

**Prohibited:**
- ❌ Long-lived AWS access keys or Azure client secrets in GitHub secrets
- ❌ Secrets in workflow files or repository code
- ❌ Using `${{ secrets.* }}` in `run` commands without masking
- ❌ Passing secrets as command-line arguments (visible in process lists)

### Runner Security

- ✅ Use GitHub-hosted runners for standard workloads
- ✅ Self-hosted runners only for specific requirements (VPC access, GPU)
- ✅ Self-hosted runners must be ephemeral (fresh VM per job)
- ✅ Self-hosted runners in dedicated AWS account with restricted network

**Prohibited:**
- ❌ Persistent self-hosted runners (state leaks between jobs)
- ❌ Self-hosted runners with internet egress beyond required endpoints

---

## Environment Protection

### GitHub Environments

| Environment | Protection Rules |
|---|---|
| dev | ✅ Automated deployment, no approval required |
| staging | ✅ Automated deployment, security gates must pass |
| production | ✅ Required reviewers (minimum 1 from `@security-team` or `@tech-leads`) |
| production | ✅ Wait timer: 5 minutes (allows cancellation) |
| production | ✅ Deployment branch restriction: `main` only |

### Production Deployment Requirements

- ✅ All security gates passed (no Critical/High findings)
- ✅ All tests passed (unit + integration)
- ✅ Manual approval from authorised reviewer
- ✅ Deployment logged with who approved, when, and what SHA
- ✅ Automated rollback on health check failure

**Prohibited:**
- ❌ Deploying to production from feature branches
- ❌ Bypassing required reviewers (even for hotfixes — use expedited review)
- ❌ Deploying without passing security gates

---

## Artifact Integrity

### Container Images

- ✅ Build images in CI (not developer workstations)
- ✅ AWS: Push to Amazon ECR only (no Docker Hub for production images)
- ✅ Azure: Push to Azure Container Registry (ACR) only (no Docker Hub for production images)
- ✅ Tag images with Git SHA (not `latest`)
- ✅ Image tag immutability enabled (ECR tag immutability / ACR tag locking)
- ✅ Sign images (AWS Signer / Notation / cosign for production)
- ✅ Lifecycle policy: retain last 10 tagged images, expire untagged after 7 days

### SBOM

- ✅ Generate SBOM on every release build (CycloneDX format via Syft)
- ✅ Upload SBOM as build artifact and to S3 alongside release
- ✅ SBOM includes: direct dependencies, transitive dependencies, licences, package URLs

### Build Reproducibility

- ✅ Lock files committed and used in CI (package-lock.json, poetry.lock, go.sum)
- ✅ Deterministic builds: same commit SHA produces same artifact
- ✅ Build environment pinned (Node version, Python version, Go version in workflow)

---

## Code Review Security

### PR Requirements

- ✅ Minimum 1 reviewer for all PRs
- ✅ Security-sensitive changes require reviewer from `@security-team` (CODEOWNERS)
- ✅ All CI checks must pass before merge
- ✅ Branch protection: no force push to `main`, no deletion of `main`
- ✅ Dismiss stale reviews on new commits

### Security-Sensitive Paths (CODEOWNERS)

```
# Security team must review
.github/workflows/          @org/security-team
**/iam*.tf                  @org/security-team
**/security*.tf             @org/security-team
**/kms*.tf                  @org/security-team
**/waf*.tf                  @org/security-team
docker-compose*.yml         @org/security-team
Dockerfile*                 @org/security-team
```

---

## Dependency Management

### Automated Updates

- ✅ Dependabot enabled for all repositories
- ✅ Dependabot security updates: auto-merge for patch versions (after CI passes)
- ✅ Dependabot version updates: weekly PR, manual review for minor/major
- ✅ GitHub Actions dependency updates via Dependabot (`github-actions` ecosystem)

### New Dependency Review

Before adding a new dependency:
- ✅ Check maintenance status (last commit, open issues, bus factor)
- ✅ Check security history (past CVEs, response time)
- ✅ Check licence compatibility
- ✅ Prefer well-known packages over niche alternatives
- ✅ Document justification in PR description

**Prohibited:**
- ❌ Adding dependencies from unknown single-maintainer packages without team review
- ❌ Using deprecated or archived packages
- ❌ Disabling Dependabot alerts or security updates

---

## Pipeline Monitoring

### Audit & Logging

- ✅ GitHub audit log forwarded to MS Sentinel (via GitHub Sentinel connector)
- ✅ Workflow run logs retained for 90 days (GitHub default)
- ✅ Deployment events logged to CloudWatch (who, what, when, which environment)
- ✅ Failed security gate events forwarded to Teams #security-alerts

### Metrics

| Metric | Target | Source |
|---|---|---|
| Security gate pass rate | > 90% on first attempt | GitHub Actions |
| Mean time to fix blocked PR | < 24 hours (Critical), < 72 hours (High) | GitHub |
| Dependency update lag | < 7 days for security patches | Dependabot |
| SBOM coverage | 100% of production releases | CI pipeline |
| Production deployment success rate | > 95% | GitHub Actions |

---

## Exception Process

Exceptions to pipeline security gates require Security Architect approval. For production deployment with known vulnerabilities, CISO approval is required (per vulnerability-management-standards.md).

Document:
- Gate being bypassed and reason
- Compensating controls
- Remediation timeline
- Approval chain

---

## Review & Updates

- **Monthly:** Review gate effectiveness, false positive rates
- **Quarterly:** Review tooling, update scanning rules
- **Annually:** Full pipeline security review

---

## Related Documents

- `~/.kiro/settings/technical-steering-standards.md` (CI/CD platform, deployment strategy)
- `~/.kiro/settings/vulnerability-management-standards.md` (scanning tools, SLAs)
- `~/.kiro/settings/security-monitoring-standards.md` (GitHub audit logs to Sentinel)
- `~/.kiro/settings/security-governance-standards.md` (exception process)

---

**Document Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Architecture Team + Security Team  
**Next Review:** August 2026
