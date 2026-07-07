# Dependency & Actions Management Runbook

**Version:** 1.0  
**Last Updated:** June 4, 2026  
**Audience:** Platform Team, Developers, Security Architects

---

## Purpose

This runbook defines how dependencies (libraries, packages, GitHub Actions, container base images) are managed across all projects created from the SecureByDesign template. It covers who does what, when, and how compliance is checked.

---

## 1. Roles & Responsibilities

| Role | Responsibilities |
|------|-----------------|
| **Developer** | Review Dependabot PRs, document new dependency justification, fix vulnerabilities within SLA, keep lock files committed |
| **Tech Lead** | Ensure Dependabot enabled, dependency freshness met (<30 days), accountable for vulnerability remediation |
| **Platform Team** | Maintain template workflows, manage `approved_actions.json`, deploy security baselines, create `manual-merge-required` label, review workflow file PRs |
| **Security Architect** | Approve exceptions to pipeline gates, approve Medium/Low vulnerability exceptions, review major action version bumps |
| **CISO** | Approve High vulnerability exceptions, approve production deployment with known Critical/High vulnerabilities |
| **Security Team (`@security-team`)** | Required reviewer for `.github/workflows/` changes (CODEOWNERS), alert tuning, tooling review |

---

## 2. What Gets Auto-Merged vs Manual Review

| Change Type | Behaviour | Who Acts |
|-------------|-----------|----------|
| Patch version bump (application deps) | **Auto-merged** after CI passes | Nobody — fully automated |
| Patch version bump (workflow files) | **Blocked** — issue created | Platform Team runs `patching-review` |
| Patch version bump (Dockerfile digests) | **Blocked** — issue created | Platform Team runs `patching-review` |
| Minor version bump | **PR created, manual review** | Developer + Tech Lead |
| Major version bump | **PR created, full review** | Platform Team + Security Architect |
| New dependency added | **Manual** — developer proposes in PR | Developer + Tech Lead review |
| Container base image update (critical CVE) | **Immediate rebuild** | Developer + Platform Team |

---

## 3. Executable Infrastructure — Manual Review Path

When Dependabot proposes a change that touches **executable infrastructure** (`.github/workflows/` files or `Dockerfile`s):

### What counts as executable infrastructure?

| File type | Why manual review? |
|-----------|-------------------|
| `.github/workflows/*.yml` | Contains pinned Action SHAs — executable pipeline code |
| `Dockerfile*` | Contains pinned base image digests — executable runtime code |

Application dependency files (`requirements.txt`, `package-lock.json`, `pom.xml`) are **not** executable infrastructure — they are safe to auto-merge.

### What happens automatically
1. Dependabot opens a PR
2. `dependabot-auto-merge.yml` detects workflow file or Dockerfile changes
3. Workflow posts a comment explaining auto-merge is skipped
4. Workflow creates an issue labelled `dependencies, manual-merge-required`

### What the Platform Team does
1. Pick up the issue
2. Open Kiro CLI in the repo
3. Run: `Review the Dependabot PR at <PR_URL> using patching-review`
4. Kiro verifies the SHA, assesses breaking changes, produces a decision document
5. Review the decision document in `docs/decisions/patching/`
6. Get Security Architect approval (for minor/major bumps)
7. Merge manually: `gh pr merge --squash <PR_URL>`
8. Update `approved_actions.json` and `project-rules.md` if version changed

### Why auto-merge can't work for executable infrastructure
- **Workflow files:** GitHub does not grant the `workflows` permission to `GITHUB_TOKEN` in automated contexts.
- **Dockerfiles:** Digest changes alter what code runs in production containers — a compromised base image is a supply chain attack.
- **Principle:** Per Secure by Design, any change to *what code executes* must be human-verified.

### Fallback process (when Kiro CLI is unavailable)

If the `patching-review` skill cannot be run (Kiro CLI not installed, new joiner, CI-only context):

1. **Verify the SHA manually:**
   ```bash
   # For GitHub Actions:
   curl -s https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag} | jq '.object'
   # Compare .sha with what Dependabot proposes in the PR diff
   ```
2. **Check the changelog:** Visit the action/image release page, review changes between current and proposed version
3. **Confirm no breaking changes** affect your usage pattern
4. **Document in PR comment:** "SHA verified manually: [tag] resolves to [sha]. Changelog reviewed, no breaking changes."
5. **Get Security Architect approval** (for minor/major bumps)
6. **Merge:** `gh pr merge --squash <PR_URL>`
7. **Update `approved_actions.json`** and `project-rules.md` if an action version changed

---

## 4. SHA Pinning & Verification

### Rule
All GitHub Actions must be pinned to full commit SHA. Never use `@v1`, `@main`, or `@latest`.

### Verification process
```bash
# 1. Query the tag
curl -s https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}

# 2. If type is "commit" → use object.sha directly
# 3. If type is "tag" (annotated) → dereference:
curl -s https://api.github.com/repos/{owner}/{repo}/git/tags/{sha}
# Use the inner object.sha
```

### CI enforcement
The CI pipeline validates:
- Zero unpinned actions (`grep` check)
- All SHAs match approved list (`validate_github_action` tool)
- All workflows have explicit `permissions:` blocks

---

## 5. Approved Actions List

The source of truth is `.kiro/powers/enterprise-governance/server/data/approved_actions.json`.

A mirror exists in `.kiro/settings/project-rules.md` for Kiro steering context.

### Updating the approved list
1. Produce a patching decision document (via `patching-review` skill)
2. Get human approval
3. Update `approved_actions.json` with new version + SHA
4. Update `project-rules.md` table
5. Run `validate_github_action` to confirm
6. Commit: `ci: promote <action>@<version> to approved list`

### Governance check
The `validate_github_action` MCP tool checks any action/version against the approved list. It returns:
- Whether the action is approved
- Whether there's a version mismatch
- The correct SHA to use

---

## 6. Adding a New Dependency

Before adding any new library or package:

| Check | Criteria | Reject if |
|-------|----------|-----------|
| Maintenance | Last commit < 6 months, >1 maintainer | Archived, abandoned, single maintainer with no succession |
| Security history | No unpatched critical CVEs | Open critical CVE with no fix timeline |
| Licence | Compatible with proprietary use | GPL in proprietary code (without exception) |
| Popularity | Well-known, actively used | <100 stars, no documentation |
| Alternatives | No better-maintained alternative exists | Niche package duplicating stdlib functionality |

Document justification in the PR description. Tech Lead must approve.

---

## 7. Vulnerability Remediation SLAs

| CVSS | Severity | SLA | Pipeline | Escalation at 50%/75%/100% |
|------|----------|-----|----------|---------------------------|
| 9.0–10.0 | Critical | **24 hours** | ❌ Blocks deployment | Tech Lead → Security Architect → CISO |
| 7.0–8.9 | High | **7 days** | ❌ Blocks deployment | Tech Lead → Security Architect → CISO |
| 4.0–6.9 | Medium | **30 days** | ⚠️ Warn | Tech Lead → Security Architect → CISO |
| 0.1–3.9 | Low | **90 days** | ✅ Allow | Tech Lead → Security Architect → CISO |

At 100% SLA breach: automated CISO notification, blocks next production deployment.

---

## 8. Container Image Patching

| Requirement | Target |
|-------------|--------|
| Base image freshness | Rebuild if >30 days old |
| Critical/High CVE in base image | Rebuild **immediately** |
| Routine rebuild cadence | **Monthly** minimum |
| Image pinning | Pin by **digest**, not tag |
| Image tagging | Git SHA (never `latest`) |
| Image tag immutability | Enabled (ECR/ACR) |
| Build location | CI pipeline only (not developer workstations) |

---

## 9. Pipeline Security Gates

Every PR and deployment passes through these gates:

| Stage | Check | Tool | Blocks? |
|-------|-------|------|---------|
| PR | SAST | GitHub CodeQL | Critical/High block merge |
| PR | Secrets scanning | GitHub push protection + gitleaks | Block merge |
| PR | SCA (dependency vulnerabilities) | Dependabot / Trivy | Critical/High block merge |
| PR | IaC scanning | Checkov + tfsec | Critical/High block merge |
| PR | Licence compliance | Trivy licence scan | Warn on GPL |
| Build | Container scan | Trivy / ECR scanning | Critical/High block build |
| Build | SBOM generation | Syft (CycloneDX) | Must succeed |
| Post-deploy | DAST baseline | OWASP ZAP | Warn, triage within 48h |

### Bypassing a gate (exception process)
1. Document: which gate, why, compensating controls, remediation timeline
2. Approval: Security Architect (pipeline gates), CISO (production with known vulns)
3. Maximum exception duration: **90 days** (renewable once)
4. Quarterly review of active exceptions

---

## 10. Supply Chain Security

### How application dependencies are protected — end to end

Supply chain protection operates across three layers: developer actions, automated workflows, and governance checks.

#### Layer 1: Developer responsibilities (at dependency "add" time)

| What | Why | Enforced by |
|------|-----|-------------|
| Check maintenance status (last commit, bus factor) | Prevents abandoned/single-maintainer risk | Tech Lead PR review |
| Check security history (past CVEs, response time) | Identifies poorly-maintained packages | Tech Lead PR review |
| Check licence compatibility (reject GPL in proprietary) | Prevents legal exposure | Trivy licence scan (warns) |
| Commit lock files (`poetry.lock`, `package-lock.json`, `pom.xml` with pinned versions) | Pins exact versions including all transitives | CI fails without lock file |
| Document justification in PR description | Audit trail for why dep was chosen | PR template |
| Get Tech Lead approval | Human gate on new attack surface | Branch protection rules |

Developers do NOT need to do anything special for Dependabot patch updates — those flow through automated gates.

#### Layer 2: Automated workflow gates (on every PR)

These run automatically. No developer action needed.

| Workflow → Job | What it does | Supply chain risk mitigated | Blocks merge? |
|----------------|-------------|----------------------------|---------------|
| `security-scan.yml` → `sca-scan` | Trivy scans all dependencies (direct + transitive) for known CVEs | Known vulnerable versions | ❌ Critical/High block merge |
| `security-scan.yml` → `licence-scan` | Trivy checks all dependency licences | Licence change (MIT → GPL) | ⚠️ Warns |
| `security-scan.yml` → `secrets-scan` | gitleaks scans full repo history | Malicious package leaking credentials | ❌ Blocks merge |
| `codeql.yml` → `analyze` | CodeQL SAST on application code | Suspicious code patterns from malicious deps | ❌ Critical/High block merge |
| `container-scan.yml` → `image-scan` | Trivy scans built container image | Vulnerabilities in the final deployable artifact | ❌ Critical/High block build |
| `container-scan.yml` → `sbom` | Syft generates CycloneDX SBOM | Provides full dependency inventory for audit/incident response | Must succeed |
| `dependabot-auto-merge.yml` | Merges patches for app deps; blocks executable infrastructure (workflows/Dockerfiles) | Separates safe auto-merge from high-risk changes | N/A |

#### Layer 3: Governance (ongoing verification)

| Check | How | Frequency | Owner |
|-------|-----|-----------|-------|
| Dependency freshness (<30 days behind) | Dependabot version update PRs | Weekly | Automated + Developer merge |
| Security patch freshness (<7 days) | Dependabot security update PRs (immediate) | Continuous | Automated + auto-merge |
| Vulnerability SLA compliance | Dependabot alerts dashboard + Security Hub | Continuous | Tech Lead |
| SBOM coverage (100% of releases) | Build pipeline — sbom job must succeed | Every build | Automated |
| Lock file committed and current | CI build uses lock file (`pip install -r`, `npm ci`, `mvn -B`) | Every PR | Automated |
| Open vulnerability backlog | Manual review of un-remediated Dependabot alerts | Monthly | Security Team |
| Exception review (suppressed vulns) | Audit of ignore rules and accepted risks | Quarterly | Security Architect |
| Full programme review | Tooling effectiveness, gap analysis | Annually | Security Team |

#### How governance knows everyone is doing the right thing

| Governance question | How it's answered |
|---|---|
| "Are all repos scanning dependencies?" | Security Hub aggregates findings across accounts; repos without Dependabot alerts enabled show as non-compliant |
| "Are developers actually merging security patches?" | Dependabot alert age metrics — alerts open >7 days breach SLA, escalation triggers |
| "Are lock files being committed?" | CI fails if lock file is missing or out of sync — no deployment possible |
| "Do we know what's deployed?" | SBOM generated every build, stored as artifact (90-day retention), available for audit |
| "Are new deps being reviewed?" | Branch protection requires Tech Lead approval; PR without justification gets rejected |
| "Is anyone bypassing gates?" | Security team is CODEOWNERS for workflow files — can't modify gates without their review |
| "What's the current vulnerability exposure?" | Security Hub score (>90% target), Dependabot dashboard, Trivy CI results |

### Supply chain artefacts produced

| Artefact | When generated | Where stored | Retention |
|----------|---------------|--------------|-----------|
| SBOM (CycloneDX JSON) | Every container build | GitHub Actions artifact + S3 | 90 days (artifact), permanent (S3) |
| Trivy scan results | Every PR | CI logs | 90 days |
| Dependabot alerts | Continuous | GitHub Security tab | Until resolved |
| Lock files | Developer commit | Git repository | Permanent (version controlled) |

### Lock file integrity verification (automated in CI)

The `ci.yml` pipeline includes a `lockfile-integrity` job that verifies lock files are present and in sync:

| Ecosystem | What CI checks | Fails if |
|-----------|---------------|----------|
| Python | `uv.lock`, `poetry.lock`, or `requirements.txt` exists | Python project detected with no lock/pin file |
| npm | Runs `npm ci` to verify `package-lock.json` matches `package.json` | Lock file out of sync |
| Terraform | `.terraform.lock.hcl` present | Warning only (not blocking) |

This prevents developers from modifying manifests without updating lock files — which would allow non-deterministic dependency resolution in production.

### Application dependency auto-merge — risk acceptance rationale

Patch-level application dependency updates (pip, npm, maven, gradle) are auto-merged after CI passes. This is a deliberate risk trade-off.

#### What CI catches before auto-merge

| Gate | Supply chain risk mitigated |
|------|----------------------------|
| SCA (Trivy / Dependabot) | Known CVEs in the new version |
| Licence scan | Licence change (e.g. MIT → GPL) |
| Secrets scanning (gitleaks) | Malicious package injecting credentials |
| SAST (CodeQL) | Suspicious code patterns |
| Lock file committed | Ensures deterministic, reproducible resolution |
| SBOM generated | Provides audit trail and rollback reference |

#### Residual risks accepted

| Risk | Likelihood | Impact | Why accepted |
|------|-----------|--------|--------------|
| Compromised maintainer publishes malicious patch | Low | High | SCA/SAST provide partial detection; Dependabot only bumps existing deps from the same registry; lock files enable instant rollback; manual review of every patch is operationally impractical and creates greater risk from unpatched vulnerabilities |
| Package registry compromise (PyPI, npm, Maven Central) | Very low | Critical | Registry-level compromise is beyond individual org control; lock file pinning + checksums limit blast radius; SBOM enables rapid response |
| Dependency confusion (internal name shadowed) | Low | High | Mitigated by registry scoping (pip `--index-url`, npm `@scope`, maven `<repositories>`); Dependabot only bumps packages already in the lock file |
| Transitive dependency hijack | Low | Medium | Lock files pin exact transitive versions; SCA scans all transitives; SBOM records full dependency tree |

#### Why auto-merge is the correct trade-off

1. **Patching SLA compliance** — standards require <30 days freshness and <7 days for security patches. Manual review of every patch across all transitive dependencies would breach SLAs.
2. **Rollback capability** — lock files capture the exact previous state. If a malicious patch is detected post-merge, `git revert` restores the known-good state immediately.
3. **Detection layering** — SCA, SAST, secrets scanning, and SBOM provide defence-in-depth. A malicious patch must evade all gates simultaneously.
4. **Scope limitation** — auto-merge only fires for semver patch versions. Minor and major bumps always require human review.

#### When this changes

Escalate to manual review if:
- A critical supply chain advisory is issued for a package in your dependency tree
- A package maintainer account compromise is reported (even if no malicious release confirmed)
- Your SBOM audit reveals unexpected transitive dependencies

Add Dependabot `ignore` rules for the affected package until the situation is resolved.

---

## 11. Secrets in Pipelines

### Required
- GitHub Actions OIDC for cloud authentication (no long-lived credentials)
- AWS: `aws-actions/configure-aws-credentials` with OIDC
- Azure: `azure/login` with OIDC (Workload Identity Federation)
- Secrets in GitHub repository/organisation secrets (encrypted)
- Environment-scoped secrets for production

### Prohibited
- ❌ Long-lived AWS access keys or Azure client secrets in GitHub secrets
- ❌ Secrets in workflow files or repository code
- ❌ Passing secrets as command-line arguments
- ❌ Certificate or password credentials for CI/CD

---

## 12. Scanning Tool Assignment

| Workload | Required Scanner | Deployed By |
|----------|-----------------|-------------|
| EC2 instances | Rapid7 agent | Platform Team |
| Container images (ECR) | AWS Inspector | Terraform security-baseline |
| Lambda functions | AWS Inspector | Terraform security-baseline |
| Infrastructure-as-Code | Checkov + tfsec | GitHub Actions CI |
| Azure VMs | Defender for Cloud | Terraform azure-security-baseline |
| Azure Containers | Defender for Containers | Terraform azure-security-baseline |

**Key rule:** Rapid7 does NOT cover containers/Lambda (Inspector required). Inspector does NOT replace Rapid7 for EC2 (both required).

---

## 13. Review Cadence

| Activity | Frequency | Owner |
|----------|-----------|-------|
| Dependency freshness check | Weekly (Dependabot) | Automated |
| Alert tuning, false positive review | Monthly | Security Team |
| Open vulnerability backlog | Monthly | Security Team |
| Pipeline gate effectiveness | Monthly | Architecture + Security |
| SLA review, metrics | Quarterly | Security Team |
| Exception review (renew or remediate) | Quarterly | Security Team |
| Access reviews | Quarterly | Security Team |
| Full pipeline security review | Annually | Architecture + Security |
| Penetration testing (external, CREST) | Annually | Security Team |

---

## 14. Dependabot Configuration

Every repo must have `.github/dependabot.yml`. The `github-actions` ecosystem is pre-enabled. **Developers must uncomment at least one application ecosystem during project setup.**

### Available ecosystems (uncomment what you use)

| Ecosystem | Language/Tool | Lock file |
|-----------|--------------|-----------|
| `github-actions` | CI workflows | N/A (always enabled) |
| `pip` | Python | `requirements.txt`, `Pipfile.lock`, `poetry.lock` |
| `npm` | JavaScript/TypeScript | `package-lock.json` |
| `maven` | Java (Maven) | `pom.xml` |
| `gradle` | Java (Gradle) | `build.gradle`, `build.gradle.kts` |
| `terraform` | Terraform | `.terraform.lock.hcl` |
| `docker` | Container base images | `Dockerfile` |

### Why not enable all ecosystems by default?

Enabling an ecosystem for a language the project doesn't use causes Dependabot errors (missing manifest files) or noise (empty PRs). The template provides all common options commented out — developers enable what applies.

### Java-specific notes

- **Maven:** Dependabot updates versions in `pom.xml`. Ensure `<dependencyManagement>` is used for transitive version control.
- **Gradle:** Dependabot supports `build.gradle` and `build.gradle.kts`. For version catalogs (`libs.versions.toml`), Dependabot support is available via the `gradle` ecosystem.
- **Both:** Lock files are recommended (`mvn dependency:resolve` / `gradle dependencies --write-locks`) for deterministic CI builds.

### Template-sync drift detection
The `template-sync.yml` workflow runs weekly in downstream repos and checks whether their action versions match `approved_actions.json` in the template. Drift is flagged as an issue.

---

## 15. Governance & Compliance Checks

| Check | How | Target |
|-------|-----|--------|
| All actions SHA-pinned | CI grep check | 100% |
| All actions on approved list | `validate_github_action` tool | 100% |
| All workflows have `permissions:` | CI grep check | 100% |
| Dependency freshness | Dependabot + metrics | <30 days behind |
| Security patch freshness | Dependabot + SLA tracking | <7 days |
| Security Hub compliance score | Continuous | >90% |
| AWS Config compliance | Continuous | >95% |
| EC2 patch compliance | Systems Manager | >98% |
| SBOM coverage | Build pipeline | 100% |
| Active exceptions documented | Quarterly review | All current |

---

## 16. Licence Compliance

| Rule | Enforcement |
|------|-------------|
| No GPL in proprietary code | Trivy licence scan (warns in CI) |
| Licence check before adding dependency | Developer responsibility, Tech Lead review |
| Licence info in SBOM | Automatic (Syft includes licence data) |
| Exception process | Architecture decision in ADD + Security Architect approval |

---

## 17. Quick Reference — "What do I do when..."

| Scenario | Action |
|----------|--------|
| Dependabot patch PR (non-workflow) merged automatically | Nothing — working as designed |
| Dependabot patch PR (workflow file) — issue created | Run `patching-review`, approve, merge manually |
| Dependabot minor/major PR opened | Run `patching-review`, produce decision document, get Security Architect approval |
| New dependency needed | Check maintenance/security/licence, document in PR, Tech Lead approves |
| Critical CVE found in dependency | Fix within 24 hours, escalate if blocked |
| Critical CVE in container base image | Rebuild and redeploy immediately |
| Action not on approved list | Reject — requires separate onboarding via `patching-review` |
| Need to bypass a pipeline gate | Document exception, get Security Architect approval, max 90 days |
| Template-sync detects drift | Update repo to match template or document exception |

---

## 18. Related Documents

| Document | Location |
|----------|----------|
| Platform Team Guide | `docs/guides/PLATFORM-TEAM-GUIDE.md` |
| Developer Guide | `docs/guides/DEVELOPER-GUIDE.md` |
| Patching Review Skill | `.kiro/skills/patching-review/SKILL.md` |
| Approved Actions List | `.kiro/powers/enterprise-governance/server/data/approved_actions.json` |
| Project Rules (steering) | `.kiro/settings/project-rules.md` |
| Secure Pipeline Standards | `.kiro/settings/secure-pipeline-standards.md` |
| Vulnerability Management Standards | `.kiro/settings/vulnerability-management-standards.md` |
| Control-Standard Mapping | `docs/compliance/control-standard-mapping.csv` |
| Patching Decision Documents | `docs/decisions/patching/` |

---

**Document Version:** 1.0  
**Last Updated:** June 4, 2026
