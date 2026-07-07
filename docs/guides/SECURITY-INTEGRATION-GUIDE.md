# How Security Standards Integrate Into Design & Build

**Version:** 1.0  
**Last Updated:** May 2, 2026  
**Owner:** Architecture Team + Security Team

---

## Purpose

This document maps exactly where each security steering file activates during the design, build, test, and operate lifecycle. It identifies what already works, what needs changing in the existing design-phase-automation and full-stack-build-order standards, and what's new.

**Short answer:** The existing design and build process needs minor updates, not a rewrite. The security standards mostly layer on top of what's already there.

---

## Lifecycle Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                        DESIGN PHASE                                     │
│  design-phase-automation.md                                             │
│                                                                         │
│  Requirements → ADD → STRIDE/DREAD → C4 → Data Model           │
│                    │              │                    │                 │
│                    ▼              ▼                    ▼                 │
│  ┌─────────────────────────────────────────────────────────────┐       │
│  │ SECURITY STANDARDS ACTIVATE HERE (Design)                    │       │
│  │                                                               │       │
│  │ • security-governance-standards.md → Risk classification,     │       │
│  │   data classification, compliance requirements                │       │
│  │ • ai-ml-security-standards.md → AI threat categories added    │       │
│  │   to STRIDE, Agent Job Spec security review                   │       │
│  │ • data-protection-standards.md → Encryption requirements      │       │
│  │   per classification level in ADD                             │       │
│  │ • incident-response-standards.md → IR procedures in           │       │
│  │   Operations & Recovery Guide                                 │       │
│  └─────────────────────────────────────────────────────────────┘       │
│                                                                         │
│  Review → Approval → Go/No-Go                                          │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                        BUILD PHASE                                      │
│  full-stack-build-order-standards.md                                    │
│                                                                         │
│  Phase 1: Data Contract                                                 │
│  Phase 2: Infrastructure ◄── technical-steering-standards.md v1.1       │
│  │                            (mandatory security services, Zero Trust, │
│  │                             VPC endpoints, KMS keys)                 │
│  │                                                                      │
│  │  ┌─────────────────────────────────────────────────────────────┐    │
│  │  │ SECURITY STANDARDS ACTIVATE HERE (Infrastructure)            │    │
│  │  │                                                               │    │
│  │  │ • security-monitoring-standards.md → Deploy GuardDuty,        │    │
│  │  │   Security Hub, Config, CloudTrail, Inspector, Macie          │    │
│  │  │ • data-protection-standards.md → KMS keys per classification, │    │
│  │  │   S3 BlockPublicAccess, VPC endpoints, Macie jobs             │    │
│  │  │ • technical-steering-standards.md → Zero Trust network,       │    │
│  │  │   machine identity (IAM roles per function), NIST 800-207    │    │
│  │  └─────────────────────────────────────────────────────────────┘    │
│  │                                                                      │
│  Phase 3: Backend                                                       │
│  Phase 3b: Backend Tests                                                │
│  Phase 4: Frontend                                                      │
│  Phase 4b: Frontend Tests                                               │
│  Phase 5: Seed Data                                                     │
│  Phase 6: Integration Deploy & Smoke Test                               │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     CI/CD PIPELINE (every commit)                       │
│  secure-pipeline-standards.md + vulnerability-management-standards.md   │
│                                                                         │
│  PR opened:                                                             │
│  ├── SAST (CodeQL)                          ← blocks on critical/high  │
│  ├── SCA (Dependabot/Trivy)                 ← blocks on critical/high  │
│  ├── IaC scan (Checkov + tfsec)             ← blocks on critical/high  │
│  ├── Secrets scan (gitleaks + push protect) ← blocks always            │
│  ├── Licence compliance (Trivy)             ← warns on GPL             │
│  └── CODEOWNERS review                      ← security team for        │
│                                                IAM/KMS/WAF/Dockerfile  │
│  Build:                                                                 │
│  ├── Container image scan (Trivy)           ← blocks on critical/high  │
│  ├── SBOM generation (Syft/CycloneDX)       ← must succeed             │
│  └── ECR push (immutable tags, SHA-tagged)                              │
│                                                                         │
│  Deploy to staging:                                                     │
│  ├── DAST baseline (OWASP ZAP)              ← warns, triage 48h       │
│  └── API security test (Schemathesis)       ← warns, triage 48h       │
│                                                                         │
│  Deploy to production:                                                  │
│  ├── Required reviewer (security team or tech lead)                     │
│  ├── All security gates passed                                          │
│  ├── Wait timer (5 min)                                                 │
│  └── Automated rollback on health check failure                         │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                     OPERATE (continuous)                                 │
│  security-monitoring-standards.md + incident-response-standards.md      │
│                                                                         │
│  Continuous:                                                            │
│  ├── GuardDuty threat detection → Sentinel → PagerDuty                 │
│  ├── Security Hub compliance scoring → Sentinel dashboards             │
│  ├── Config conformance monitoring → auto-remediation                  │
│  ├── Inspector runtime scanning → vulnerability management             │
│  ├── Macie sensitive data discovery → triage within 48h                │
│  ├── Zscaler web/DLP monitoring → Sentinel correlation                 │
│  ├── BeyondTrust session monitoring → Sentinel alerts                  │
│  └── Dependabot alerts → auto-merge patches, manual for major          │
│                                                                         │
│  Weekly: DAST full scan (ZAP)                                           │
│  Monthly: Alert tuning, false positive review                           │
│  Quarterly: Threat model review, tabletop exercise, access review       │
│  Annually: Pen test, full standards refresh                             │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## What Needs Changing in Existing Standards

### design-phase-automation.md — Minor Updates Needed

The design phase automation is **mostly fine**. It already mandates STRIDE/DREAD, security review, and Operations & Recovery Guide. The new security standards enrich what goes into those deliverables rather than changing the process.

| Section | Change Needed | Detail |
|---|---|---|
| STRIDE Threat Model | **Add AI threat categories** | For agentic solutions, STRIDE must now include: prompt injection, data leakage, model poisoning, denial of wallet, output manipulation, tool abuse (per ai-ml-security-standards.md) |
| ADD — Section 5 (Security) | **Add data classification** | Must now specify classification level per data store and encryption requirements per level (per data-protection-standards.md) |
| ADD — Section 5 (Security) | **Add mandatory security services** | Must list which account-level security services apply (GuardDuty, Security Hub, Config, etc.) and any project-specific Config rules |
| Operations & Recovery Guide | **Reference org IR plan** | Per-project IR procedures must align with incident-response-standards.md severity levels and escalation paths |
| Agent Job Specification | **Add security controls section** | Must reference Bedrock Guardrails config, input/output filtering, kill switch, and tool access restrictions (per ai-ml-security-standards.md) |
| Review — Security Review | **Add compliance check** | Security reviewer must verify data classification, encryption requirements, and applicable compliance standards (per security-governance-standards.md) |
| Quality Checklist | **Add security items** | Add: data classification documented, encryption per level specified, mandatory security services listed, IR alignment confirmed, NIST 800-207 ZTA tenets documented |

**No structural changes needed.** The 12-deliverable structure, review process, and timeline remain the same.

### full-stack-build-order-standards.md — Minor Updates Needed

The build order is **mostly fine**. Security standards add requirements to Phase 2 (Infrastructure) but don't change the phase sequence.

| Phase | Change Needed | Detail |
|---|---|---|
| Phase 1: Data Contract | **Add privacy classification column** | Entity field mapping table should include a `Classification` column (public/internal/confidential/restricted) per field, identifying PII (per data-protection-standards.md) |
| Phase 2: Infrastructure | **Add security baseline resources** | Infrastructure must now include: GuardDuty, Security Hub, Config, CloudTrail, Inspector, VPC endpoints, KMS keys per classification level. Deploy as a shared module. |
| Phase 2: Infrastructure | **Add pipeline security** | GitHub Actions workflows must include security gates from secure-pipeline-standards.md. Add CODEOWNERS file. Configure environment protection rules. |
| Phase 2: Verification | **Add security verification** | Add to checklist: security services deployed, VPC endpoints configured, KMS keys created, CODEOWNERS in place, pipeline gates active, NIST 800-207 ZTA verified (no implicit trust, micro-segmentation, per-session auth) |
| Phase 6: Smoke Test | **Add security smoke test** | Add to checklist: Security Hub score > 90%, no critical Config violations, GuardDuty enabled, secrets scanning active on repo |

**No phase reordering needed.** The data-contract-first sequence remains correct.

### technical-steering-standards.md — Already Updated

Version 1.1 already includes mandatory security services, Zero Trust, PAM (BeyondTrust), and machine identity. **No further changes needed.**

---

## What's Entirely New (No Changes to Existing Standards)

These standards operate independently — they don't require changes to design-phase-automation or full-stack-build-order:

| Standard | When It Activates | How |
|---|---|---|
| **secure-pipeline-standards.md** | Every PR, every build, every deploy | GitHub Actions workflows. Configure once per repo (or use reusable workflows). Runs automatically. |
| **vulnerability-management-standards.md** | Continuously + every PR | Scanning tools in pipeline + Inspector/Macie in runtime. Findings enter triage process with SLAs. |
| **security-monitoring-standards.md** | Continuously after deploy | AWS services + Sentinel. Deploy once per account as baseline IaC module. Runs automatically. |
| **incident-response-standards.md** | On security events | Triggered by Sentinel alerts. Process is organisational, not embedded in build pipeline. |
| **security-governance-standards.md** | Project initiation + quarterly reviews | Informs design decisions (classification, risk appetite). Not a build-time gate. |

---

## Recommended Implementation Approach

### Step 1: Create Reusable IaC Module (do once)

Create a Terraform module for the account security baseline:

```
modules/security-baseline/
├── guardduty.tf
├── securityhub.tf
├── config.tf
├── cloudtrail.tf
├── inspector.tf
├── macie.tf
├── kms.tf              # Keys per classification level
├── vpc-endpoints.tf    # Zero Trust network
├── eventbridge.tf      # Auto-remediation rules
└── variables.tf
```

Every new account includes `module "security_baseline" { source = "./modules/security-baseline" }`.

### Step 2: Create Reusable GitHub Actions Workflows (do once)

Create reusable workflows for the security pipeline gates:

```
.github/workflows/
├── security-scan.yml        # SAST + SCA + IaC scan + secrets scan (called on PR)
├── container-scan.yml       # Trivy + SBOM generation (called on build)
├── dast-scan.yml            # OWASP ZAP baseline (called post-deploy to staging)
└── security-scan-full.yml   # Weekly full DAST + API security
```

Every new repo references these with `uses: org/.github/workflows/security-scan.yml@sha`.

### Step 3: Update Design Templates (do once)

Add to the design-phase-automation templates:
- Data classification column in ADD security section
- AI threat categories in STRIDE template
- Security services checklist in ADD
- Compliance requirements from security-governance-standards.md

### Step 4: Update Build Order Checklist (do once)

Add the items listed above to the Phase 1, 2, and 6 verification checklists.

### Step 5: Deploy Account Baselines (per account)

Run the security baseline module against each existing AWS account.

### Step 6: Configure Sentinel Connectors (do once)

Set up the AWS → Sentinel data connectors, analytics rules, and workbooks per security-monitoring-standards.md.

---

## What Kiro Does Automatically

When these steering files are in `.kiro/settings/`, Kiro will automatically:

- **During design:** Include data classification, encryption requirements, mandatory security services, AI threat categories, and control IDs (from `docs/compliance/control-standard-mapping.md`) in generated design documents
- **During build:** Generate IaC with security services, VPC endpoints, KMS keys, and least-privilege IAM roles
- **During code review:** Flag security-sensitive changes, suggest CODEOWNERS entries
- **During testing:** Suggest security test cases (auth bypass, injection, role-based access)

Kiro does **not** automatically:
- Configure GitHub Actions workflows (you create these once)
- Deploy account baselines (you run Terraform)
- Set up Sentinel connectors (you configure these once)
- Run tabletop exercises or access reviews (organisational activities)

---

## Summary

| Question | Answer |
|---|---|
| Do I need to rewrite design-phase-automation.md? | **No.** Add ~7 items to existing sections. |
| Do I need to rewrite full-stack-build-order-standards.md? | **No.** Add ~5 items to existing checklists. |
| Do I need to change the build phase order? | **No.** Data-contract-first sequence is correct. |
| What's the biggest new effort? | Creating the reusable IaC security baseline module and GitHub Actions workflows (one-time). |
| What runs automatically after setup? | Pipeline security gates (every PR/build/deploy), AWS security services (continuous), Sentinel correlation (continuous). |
| What stays manual? | Tabletop exercises, access reviews, pen testing, threat model reviews, security training. |

---

**Document Version:** 1.0  
**Last Updated:** May 2, 2026  
**Owner:** Architecture Team + Security Team
