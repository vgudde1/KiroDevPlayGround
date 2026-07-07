# Decision: Checkov IaC Scan Suppressions

**Date:** May 27, 2026  
**Status:** Proposed — awaiting cyber team review  
**Author:** Platform Team  
**Reviewers:** Security Architect, Cyber Team

---

## Context

The SecureByDesign template repo runs Checkov IaC scanning on every PR. The security-baseline Terraform modules (AWS and Azure) intentionally make certain design trade-offs that Checkov flags as findings. These are not misconfigurations — they are deliberate architectural decisions documented below.

The Checkov scan produces **152 passes and 29 failures** against the Terraform modules, plus **1 failure** against GitHub Actions workflows.

---

## Suppressed Findings

### Auto-Remediation Lambda Functions

These are account-level utility functions triggered by EventBridge when security events occur (e.g., public S3 bucket detected → auto-block). They are not application workloads.

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV_AWS_117 | Lambda not in VPC | These functions call AWS APIs (S3, EC2) which are public endpoints. VPC adds NAT Gateway cost (~$32/month) with zero security benefit for API-only calls. |
| CKV_AWS_116 | Lambda no Dead Letter Queue | EventBridge retries failed invocations (built-in retry policy). A DLQ would receive events that already failed 3 times — at which point manual investigation is needed anyway (via the SNS alert). |
| CKV_AWS_115 | Lambda no concurrency limit | During a security incident, multiple remediation functions may fire simultaneously. A concurrency limit could prevent remediation when it's most needed. |
| CKV_AWS_50 | Lambda no X-Ray tracing | Single-purpose utility functions with 5-10 lines of code. Tracing adds cost per invocation with no diagnostic value. CloudWatch Logs provide sufficient visibility. |
| CKV_AWS_272 | Lambda no code-signing | The module deploys inline Python code via zip archive (source in the Terraform repo). Code-signing protects against supply chain attacks on external packages — not applicable to inline code managed in version control. |
| CKV_AWS_173 | Lambda env var encryption | These functions have no environment variables containing secrets. They use IAM role permissions, not credentials. |

**Risk acceptance:** Low. These functions have minimal attack surface (no inbound triggers except EventBridge, no secrets, no network exposure). The controls Checkov recommends are designed for application workloads, not infrastructure utilities.

---

### Azure Key Vault — No Private Endpoint / Public Access

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV_AZURE_189 | Key Vault public network access not disabled | The security-baseline module creates Key Vaults but does not create networking (VNets, subnets, Private Endpoints). The consuming project's networking module adds Private Endpoints. Disabling public access in the baseline would break projects that haven't deployed networking yet. |
| CKV2_AZURE_32 | Key Vault no private endpoint configured | Same as above — Private Endpoints are a networking concern, not a Key Vault concern. The baseline creates the vault; the project creates the endpoint. |

**Risk acceptance:** Medium. Key Vaults are protected by RBAC (no access without explicit role assignment) and firewall rules (added by project). The window between vault creation and Private Endpoint attachment is typically minutes during initial deployment. Production deployments must have Private Endpoints — enforced by Azure Policy (CIS benchmark assignment in the same module).

**Compensating control:** Azure Policy assignment `CIS Azure Foundations Benchmark` flags Key Vaults without Private Endpoints at runtime. This catches any project that forgets to add networking.

---

### Azure Storage Account — NSG Flow Logs

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV2_AZURE_38 | Storage soft-delete not enabled | Flow logs are ephemeral network telemetry, not business data. They're retained for 90 days then deleted. Soft-delete adds cost for data that has no recovery value. |
| CKV2_AZURE_33 | Storage no private endpoint | Internal infrastructure storage for flow logs. Not accessed by applications. Network-level access restricted by storage firewall rules. |
| CKV2_AZURE_47 | Storage blob anonymous access | Default is already denied (`allow_blob_public_access = false` is the Azure default since 2023). Checkov flags the absence of an explicit setting. |
| CKV2_AZURE_40 | Storage shared key not disabled | Flow log writer (Azure Network Watcher) uses managed identity. No shared keys are distributed. Disabling shared key auth would require testing Network Watcher compatibility. |
| CKV2_AZURE_1 | Storage not encrypted with CMK | Flow logs contain IP addresses and port numbers — classified as Unclassified per data-protection-standards.md. AWS-managed/Microsoft-managed encryption is sufficient per the encryption-at-rest table. |
| CKV2_AZURE_41 | Storage no SAS expiration policy | No SAS tokens are generated for this storage account. Policy is irrelevant. |

**Risk acceptance:** Low. Flow log storage contains network metadata (source/dest IPs, ports, bytes). It's not PII, not commercially sensitive, and is retained short-term for security investigation purposes only.

---

### AWS GuardDuty — Not Organisation-Level

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV2_AWS_3 | GuardDuty not enabled at org level | The `security-baseline` module enables GuardDuty per-account. Organisation-level enablement is handled separately by `modules/org-policies/` deployed from the management account. Both are correct — they serve different deployment contexts. |

**Risk acceptance:** None. GuardDuty IS enabled — just via a different module than Checkov expects.

---

### AWS CloudTrail — No SNS Topic / No CloudWatch Logs

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV_AWS_252 | CloudTrail no SNS topic | Alerting architecture uses EventBridge → SNS, not CloudTrail → SNS. CloudTrail delivers to S3; EventBridge rules match Security Hub findings and route to SNS → PagerDuty. Direct CloudTrail → SNS would create duplicate, unfiltered alerts. |
| CKV2_AWS_10 | CloudTrail not integrated with CloudWatch Logs | Intentionally environment-gated. Production enables CloudWatch Logs integration; dev/test does not (saves ~$0.50/GB ingestion cost, reduces noise). See README "Environment-Specific Security Controls" table. |

**Risk acceptance:** Low. CloudTrail logs are delivered to S3 and forwarded to Sentinel via the S3 connector. The detection pipeline is: CloudTrail → S3 → Sentinel → analytics rules → PagerDuty. CloudWatch Logs would be a redundant path.

---

### AWS SNS — Not Encrypted

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV_AWS_26 | SNS topic not encrypted | The security alerts SNS topic carries finding metadata (severity, resource ARN, finding type). It does not carry PII, secrets, or customer data. Encrypting with KMS adds ~$1/month per key plus $0.03 per 10,000 API calls. The data in transit is already protected by TLS (SNS enforces HTTPS). |

**Risk acceptance:** Low. Alert metadata is Unclassified per data-protection-standards.md. If the cyber team requires encryption regardless of classification, we can add KMS encryption with minimal effort.

---

### GitHub Actions — workflow_dispatch Inputs

| Check ID | Finding | Rationale for Suppression |
|---|---|---|
| CKV_GHA_7 | workflow_dispatch inputs not empty | The `design-automation.yml` workflow accepts `workflow_dispatch` inputs to allow manual triggering with parameters (e.g., specifying which design documents to validate). This is intentional — the workflow is triggered both automatically (on PR) and manually (by architects). Checkov's concern is about build reproducibility, which doesn't apply to a notification/validation workflow. |

**Risk acceptance:** None. The workflow does not produce build artifacts. It creates GitHub Issues and validates documents.

---

## Alternatives Considered

1. **Fix all findings** — Would require VPC for utility Lambdas ($32/month NAT Gateway per account), CMK for flow log storage ($1/month + API costs), and removing workflow_dispatch inputs (breaking manual trigger capability). Cost and functionality impact outweighs security benefit.

2. **Inline skip comments** — Checkov supports `#checkov:skip=CKV_AWS_117:reason` inline. This clutters the Terraform code and makes suppressions harder to audit. A central `.checkov.yml` is more reviewable.

3. **Separate Checkov config per module** — More granular but harder to maintain. A single file with clear documentation is preferred for a template repo.

---

## Decision

Suppress the 29 Terraform findings and 1 GitHub Actions finding via `.checkov.yml` with this decision document as the audit trail. Review annually or when the cyber team requests changes.

---

## Review Schedule

- **Next review:** August 2026 (quarterly)
- **Trigger for earlier review:** New Checkov version adds relevant checks, or cyber team raises concerns
- **Owner:** Security Architect

---

**Document Version:** 1.0  
**Last Updated:** May 27, 2026
