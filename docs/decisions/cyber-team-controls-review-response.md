# AWS Controls Review — Response to Cyber Team

**Date:** 18 May 2026  
**From:** Architecture Team  
**To:** Cyber Security Team  
**Subject:** Review of AWS Controls CSV against SecureByDesign Template Standards  
**Status:** Complete — Changes Implemented

---

## 1. Review Process

### What We Did

1. **Ingested** the full AWS Controls CSV (1,219 unique controls across your AWS Organization)
2. **Categorised** controls by enablement status: 331 Enabled (Y), 888 Disabled (N)
3. **Cross-referenced** every control against our SecureByDesign template, which includes:
   - 14 Kiro steering files (security, architecture, and engineering standards)
   - Terraform security-baseline module (per-account detective/responsive controls)
   - GitHub Actions CI/CD security gates
   - Control-standard-mapping (168 controls mapped to NIST CSF 2.0, NIST 800-53 rev5, SOC 2, CIS, NCSC CAF v4)
4. **Identified** conflicts, gaps, and alignment between your existing controls and our template
5. **Made decisions** on each conflict with documented rationale
6. **Implemented** agreed changes to Terraform modules and steering documents

### Review Criteria

Each control was assessed against:
- Does our template already enforce this? (alignment check)
- If disabled, is the justification valid for our standards? (conflict check)
- If enabled, should our template adopt it? (gap check)
- What is the cost/risk trade-off? (pragmatism check)

---

## 2. Summary of Findings

| Category | Count | Outcome |
|---|---|---|
| Controls aligned with our template (no action) | ~280 enabled | ✅ Already covered |
| Controls disabled with valid justification | ~750 disabled | ✅ Accepted |
| Controls disabled that CONFLICT with our standards | ~50 disabled | 🔴 Action required |
| Controls enabled that we should ADOPT | ~12 enabled | 🟢 Added to template |

---

## 3. Decisions Made

### Decision 1: Security Hub Must Be Enabled

| Factor | Detail |
|---|---|
| **Your current state** | Disabled ("SecurityHub not in use") |
| **Our requirement** | Mandatory — it is the central findings aggregator |
| **Impact of gap** | ~50 detective controls non-functional, no compliance scoring, no aggregated feed to Sentinel |
| **Cost** | Free tier covers basic findings; ~$0.0010/finding/month beyond free tier |
| **Decision** | **Security Hub is now mandatory in our template — no toggle** |
| **Action required from cyber team** | Enable Security Hub in all accounts. Our Terraform module will deploy it unconditionally on next apply. |

**Rationale:** Security Hub aggregates findings from GuardDuty, Inspector, Config, and Macie into a single pane. It provides CIS and AWS Foundational Security Best Practices compliance scoring. It is the primary feed mechanism into MS Sentinel via EventBridge → S3 connector. Without it, there is no automated compliance posture visibility and no centralised finding correlation.

---

### Decision 2: GuardDuty — All Protections Remain Always-On

| Factor | Detail |
|---|---|
| **Your current state** | Base GuardDuty enabled, but Malware/Lambda/RDS/Runtime/ECS protections disabled |
| **Your justification** | "Enable once there are lambda functions" / "existing anti-malware" / "not required at this stage" |
| **Our decision** | **Keep all protections enabled unconditionally** |
| **Cost impact** | $0 when no matching resources exist — you only pay when there's something to scan |

**Rationale:**

| Protection | Cost When No Resources | Risk If Disabled |
|---|---|---|
| Lambda Protection | $0 | Detection gap if someone deploys a Lambda function |
| RDS Protection | $0 | No anomalous login detection when RDS is deployed |
| ECS Runtime | $0 | No container runtime threat detection |
| Malware Protection | $0 (until triggered) | Complementary to endpoint AV — different detection layer (EBS volume scanning vs file-level) |
| Runtime Monitoring | $0 | No post-exploitation behavioural detection |

The "enable when needed" approach creates a race condition: the resource exists before the protection does. Pre-enabling costs nothing and eliminates the gap.

**Regarding existing anti-malware:** GuardDuty Malware Protection scans EBS volumes when GuardDuty detects suspicious activity (e.g., C2 communication). This is a different detection layer to endpoint AV (CrowdStrike/Rapid7). Endpoint AV scans files on access; GuardDuty scans volumes on behavioural triggers. They are complementary, not duplicative.

---

### Decision 3: Inspector — Mandatory for Containers and Lambda, Rapid7 for EC2

| Factor | Detail |
|---|---|
| **Your current state** | Inspector disabled ("Rapid7 will continue to provide vulnerability scanning") |
| **Our assessment** | Rapid7 does NOT cover container images or Lambda code — these are gaps |
| **Decision** | **Prescriptive rule: workload type determines scanner** |

**Scanner Assignment (non-negotiable):**

| Workload Type | Required Scanner | Why |
|---|---|---|
| EC2 instances | Rapid7 agent | Your existing investment, covers OS + app vulns |
| Container images (ECR) | AWS Inspector | Native ECR integration, scans on push, Rapid7 cannot do this |
| Lambda functions | AWS Inspector | Only tool that scans Lambda dependencies natively |
| Infrastructure-as-Code | Checkov (CI pipeline) | Pre-deploy misconfiguration detection |

**This is not an either/or.** Both tools are required where their workload types exist. Inspector is enabled by default in our Terraform module. Rapid7 agent installation remains the platform team's responsibility for EC2.

---

### Decision 4: CloudFormation Hook Controls — Accepted as Disabled

| Factor | Detail |
|---|---|
| **Your current state** | ~80 PROACTIVE controls disabled ("CloudFormation not being used") |
| **Our assessment** | Valid — we use Terraform, not CloudFormation |
| **Decision** | **Accepted — no action required** |

**However:** The underlying security requirements (encryption, non-public access, non-root containers, etc.) are still enforced via:
- Terraform module defaults (encryption, private subnets, etc.)
- Checkov/tfsec in CI pipeline (blocks misconfigured IaC)
- AWS Config rules (detective fallback for drift)
- New org-level SCPs/RCPs (preventive guardrails)

The CloudFormation hooks are the *mechanism*; the *requirement* is met through our alternative toolchain.

---

### Decision 5: New Organisation-Level Policies Added

We identified preventive controls in your CSV that operate at the AWS Organizations level. These are now codified in a new Terraform module (`modules/org-policies/`):

**Service Control Policies (SCPs):**

| Policy | What It Prevents | Your Control Reference |
|---|---|---|
| Region deny | Workloads outside eu-west-2/eu-west-1 | CT.MULTISERVICE.PV.1 |
| EBS Direct API deny | Direct EBS snapshot block read/write | CT.EC2.PV.4 |
| Root user deny | All root user actions | AWS-GR_RESTRICT_ROOT_USER |
| Lambda org-only | Lambda public access | CT.LAMBDA.PV.2 |
| KMS grant restriction | KMS grants to non-AWS-services | CT.KMS.PV.1 |

**Resource Control Policies (RCPs):**

| Policy | What It Enforces | Your Control Reference |
|---|---|---|
| S3 require TLS | All S3 connections must use HTTPS | CT.S3.PV.5 |
| S3 require KMS | All S3 uploads must use SSE-KMS | CT.S3.PV.6 |
| KMS org-only | KMS keys accessible only within org | CT.KMS.PV.7 |

**Action required from cyber team:** These policies need to be applied to the appropriate OUs. The Terraform module is ready; we need the target OU IDs and confirmation of allowed regions.

---

### Decision 6: Account-Level Declarative Policies Added

Zero-cost, account-level security defaults now deployed by the security-baseline module:

| Setting | What It Does | Your Control Reference |
|---|---|---|
| Block public EBS snapshots | Prevents sharing EBS snapshots publicly | CT.EC2.PV.7 |
| Block public AMIs | Prevents sharing AMIs publicly | CT.EC2.PV.11 |
| Disable EC2 serial console | Blocks serial console access to all instances | CT.EC2.PV.9 |
| IMDSv2 as default | New instances require IMDSv2 (token-based) | CT.EC2.PR.1 |
| EBS encryption by default | All new EBS volumes encrypted automatically | AWS-GR_ENCRYPTED_VOLUMES |

These are applied automatically on next `terraform apply` of the security-baseline module. No manual action required.

---

## 4. Controls We Reviewed and Accepted Your Justification

These controls are disabled in your CSV and we agree with the justification:

| Category | Example Controls | Your Justification | Our Assessment |
|---|---|---|---|
| Tagging checks (LOW) | ~40 controls checking tags on various resources | "Not required or enforced via other policies" | ✅ Tagging is enforced via our Config required-tags rule, not per-service checks |
| Service-specific HA (LOW) | MQ deployment mode, Neptune deletion protection, etc. | "Dependent on product NFR's" | ✅ Correct — HA decisions are per-workload, not blanket |
| Unused services | Glue logging, CodeDeploy rollback, DataSync verification | "Not in use" | ✅ No point enforcing controls for services not deployed |
| Observability TBD | VPN logging, SNS delivery notifications | "Observability requirements TBD" | ✅ Acceptable to defer until observability strategy defined |
| Shield Advanced | DRT access, auto-renew | "N/A unless AWS Shield Advanced is used" | ✅ Shield Advanced is a commercial decision |

---

## 5. What Changed in the Template

### Terraform Modules

| File | Change |
|---|---|
| `modules/security-baseline/securityhub.tf` | Security Hub now deploys unconditionally (no toggle) |
| `modules/security-baseline/guardduty.tf` | Added RDS Protection + ECS Runtime Monitoring (7 total protections) |
| `modules/security-baseline/declarative-policies.tf` | **NEW** — EBS/AMI/serial console blocks, IMDSv2 default, EBS encryption |
| `modules/security-baseline/variables.tf` | Removed `enable_securityhub` variable |
| `modules/org-policies/` | **NEW MODULE** — 5 SCPs + 3 RCPs for org-level guardrails |

### Steering Documents

| File | Change |
|---|---|
| `.kiro/settings/security-monitoring-standards.md` | Security Hub marked non-negotiable; GuardDuty table expanded to 7 protections with cost rationale |
| `.kiro/settings/vulnerability-management-standards.md` | Added prescriptive "Scanner Assignment by Workload Type" table |

---

## 6. Actions Required from Cyber Team

| # | Action | Priority | Owner | Notes |
|---|---|---|---|---|
| 1 | Enable Security Hub in all AWS accounts | HIGH | Cyber Team | Our Terraform will deploy standards subscriptions on next apply |
| 2 | Confirm target OU IDs for org-policies module | HIGH | Cyber Team | We need the OU IDs to attach SCPs/RCPs |
| 3 | Confirm allowed regions list | MEDIUM | Cyber Team | Currently set to eu-west-2, eu-west-1 — confirm or amend |
| 4 | Review GuardDuty always-on decision | LOW | Cyber Team | For awareness — no action needed unless you disagree |
| 5 | Confirm Rapid7 coverage scope | MEDIUM | Cyber Team | Confirm Rapid7 covers EC2 only, not containers/Lambda |
| 6 | Enable RCPs in AWS Organizations | HIGH | Cyber Team | RCPs must be enabled as a policy type before our module can deploy them |

---

## 7. Anticipated Questions

### "Why can't we keep Security Hub optional?"

Security Hub is the aggregation layer. Without it:
- GuardDuty findings don't reach Sentinel in a structured format
- No CIS compliance scoring exists
- No automated compliance posture for auditors
- Inspector findings have no central dashboard
- EventBridge auto-remediation rules lose their trigger source

It's the equivalent of having CCTV cameras but no monitoring room.

### "Will enabling Security Hub generate noise/cost?"

- **Cost:** Free tier covers 10,000 findings/month. Typical account generates 100-500 findings/month. Cost is negligible.
- **Noise:** Initial enablement will surface existing findings (expected). Medium/low findings in dev environments related to VPC endpoints and CloudWatch Logs integration are expected and can be suppressed with documented exceptions.

### "GuardDuty Malware Protection overlaps with our AV — why both?"

They detect different things:
- **Endpoint AV** (CrowdStrike/Rapid7): Scans files on access, real-time file-level detection
- **GuardDuty Malware**: Scans EBS volumes when GuardDuty detects suspicious *behaviour* (C2 traffic, crypto mining indicators). It's a second-opinion triggered by network anomalies.

If your AV misses something but GuardDuty detects the C2 callback, Malware Protection scans the volume to confirm. They're complementary layers.

### "What about the ~750 controls we have disabled?"

The vast majority fall into categories we agree should be disabled:
- **CloudFormation hooks (~80):** Irrelevant — we use Terraform. The same requirements are enforced via Checkov/tfsec + Config rules.
- **Tagging checks (~40):** Low severity, enforced via a single Config required-tags rule instead.
- **Service-specific controls for unused services (~100):** No point enforcing controls for services not deployed.
- **SecurityHub controls (~50):** Will become active once Security Hub is enabled (action #1 above).
- **HA/resilience controls (~30):** Correctly deferred to per-workload architecture decisions.

### "Does this affect our existing Control Tower guardrails?"

No. The org-policies module deploys *additional* policies alongside Control Tower defaults. It does not modify or conflict with existing `AWS-GR_*` guardrails. The Control Tower protection SCPs (log group protection, Config protection, IAM role protection, etc.) remain untouched.

### "What's the deployment order?"

1. **Cyber team** enables Security Hub + RCPs in Organizations (manual/ClickOps or existing tooling)
2. **Platform team** applies `modules/org-policies/` to management account (one-time)
3. **Platform team** applies updated `modules/security-baseline/` to each workload account (rolling)
4. **No action needed from development teams** — changes are transparent to them

### "How do we track compliance against these new controls?"

The existing `docs/compliance/control-standard-mapping.csv` already maps these requirements to NIST/SOC 2/CIS/NCSC CAF. The Terraform modules are the *evidence* — their state files prove the controls are deployed. Security Hub compliance scores provide continuous validation.

---

## 8. Summary

This review strengthens the alignment between your existing AWS controls and our SecureByDesign template. The key outcomes are:

1. **Security Hub becomes mandatory** — closing the biggest gap in your current posture
2. **Org-level preventive controls are now codified** — SCPs/RCPs move from ClickOps to IaC
3. **GuardDuty coverage is complete** — all 7 protection types, $0 cost when idle
4. **Scanner responsibilities are clear** — no ambiguity about Rapid7 vs Inspector scope
5. **Account-level hardening is automatic** — declarative policies prevent common exposure vectors

The template remains backwards-compatible. Existing projects using the security-baseline module will gain the new controls on their next `terraform apply` without breaking changes.

---

**Document prepared by:** Architecture Team  
**Review date:** 18 May 2026  
**Next review:** Quarterly (per security-governance-standards.md)
