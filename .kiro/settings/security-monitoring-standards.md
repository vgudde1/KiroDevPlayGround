# Security Monitoring Standards

**Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Security Team

---

## Overview

This document defines mandatory security monitoring, threat detection, and SIEM requirements for all AWS and Azure workloads. MS Sentinel is the central SIEM for both clouds. AWS-native and Azure-native services provide cloud-layer detection. Zscaler provides web/proxy-layer visibility. All security telemetry must flow into Sentinel for correlation.

---

## Cross-Cloud Service Mapping

The same security capabilities are required on both clouds. Use the appropriate service for each provider:

| Capability | AWS Service | Azure Service | Notes |
|---|---|---|---|
| **Threat detection** | GuardDuty | Defender for Cloud | Both feed into Sentinel |
| **Compliance scoring** | Security Hub | Defender for Cloud (Secure Score) | CIS Benchmarks on both |
| **Configuration compliance** | AWS Config | Azure Policy | Conformance packs / policy sets |
| **API audit logging** | CloudTrail | Activity Log | Management plane events |
| **Vulnerability scanning** | Amazon Inspector | Defender for Cloud (Vulnerability Assessment) | EC2/Lambda/ECR ↔ VMs/App Services/Containers |
| **Sensitive data discovery** | Amazon Macie | Microsoft Purview (Information Protection) | S3 ↔ Storage Accounts |
| **Key management** | AWS KMS (CMKs) | Azure Key Vault | Per-classification-level keys on both |
| **Secrets management** | AWS Secrets Manager | Azure Key Vault (Secrets) | Rotation on both |
| **Network flow logs** | VPC Flow Logs | NSG Flow Logs | Both forwarded to Sentinel |
| **Web application firewall** | AWS WAF | Azure Front Door WAF / App Gateway WAF | Managed rule sets |
| **DDoS protection** | AWS Shield | Azure DDoS Protection | Standard tier for public-facing |
| **SIEM** | → Sentinel (via S3 connector) | → Sentinel (native) | Single pane of glass |
| **Alerting** | EventBridge → SNS → PagerDuty | Azure Monitor → Action Group → PagerDuty | Same PagerDuty destination |
| **Identity** | IAM + Cognito | Entra ID | Entra ID is primary IdP for Azure |
| **PAM** | BeyondTrust | BeyondTrust | Same tool, both clouds |
| **Proxy/DLP** | Zscaler ZIA/ZPA | Zscaler ZIA/ZPA | Same tool, both clouds |

### Key Difference: Sentinel Integration

- **AWS → Sentinel:** Requires S3 connector. Logs flow via Security Hub → EventBridge → S3 → Sentinel data connector.
- **Azure → Sentinel:** Native. Sentinel is built on Log Analytics. Defender, Entra ID, and Activity Log connect directly with one click.

This means Azure security monitoring is simpler to set up but the same Sentinel analytics rules, workbooks, and alert routing apply to both clouds.

---

## Mandatory AWS Security Services

### Every AWS Account Must Have

| Service | Purpose | Configuration |
|---|---|---|
| AWS CloudTrail | API audit logging | ✅ Organisation trail, all regions, management + data events for S3/Lambda |
| AWS GuardDuty | Threat detection | ✅ Enabled in all regions, all protection types (S3, EKS, Lambda, RDS, Malware, Runtime Monitoring, ECS Runtime) |
| AWS Security Hub | Centralised findings | ✅ MANDATORY — CIS AWS Foundations Benchmark, AWS Foundational Security Best Practices. Cannot be disabled. |
| AWS Config | Configuration compliance | ✅ All resource types, conformance packs for CIS Benchmarks |
| Amazon Inspector | Vulnerability scanning | ✅ EC2, Lambda, ECR scanning enabled |
| VPC Flow Logs | Network traffic logging | ✅ All VPCs, sent to CloudWatch Logs and S3 |

**Prohibited:**
- ❌ Disabling any of the above services
- ❌ Excluding regions from CloudTrail or GuardDuty
- ❌ Suppressing Security Hub findings without documented exception

### Security Hub — Non-Negotiable

Security Hub is the central findings aggregator. It:
1. Aggregates findings from GuardDuty, Inspector, Config, Macie, and third-party tools
2. Provides compliance scoring (CIS, AWS Foundational Security Best Practices)
3. Feeds MS Sentinel via EventBridge → S3 connector
4. Enables automated remediation via EventBridge rules

The Terraform security-baseline module deploys Security Hub unconditionally — there is no toggle. If the cyber team's existing controls show "SecurityHub not in use", this must be remediated as part of onboarding to this standard.

### GuardDuty — All Protections Enabled

All GuardDuty sub-features are enabled unconditionally:

| Protection | What It Detects | Why Always-On |
|---|---|---|
| S3 Protection | Anomalous S3 access patterns | $0 cost when no suspicious activity |
| EKS Audit Logs | Kubernetes API anomalies | $0 when no EKS clusters |
| Lambda Protection | Suspicious Lambda network activity | $0 when no Lambda functions |
| RDS Protection | Anomalous database login attempts | $0 when no RDS instances |
| Malware Protection | EBS volume malware scanning | Complementary to endpoint AV (different layer) |
| Runtime Monitoring | Container/EC2 runtime behaviour | Detects post-exploitation activity |
| ECS Runtime | ECS-specific runtime threats | $0 when no ECS tasks |

**Rationale:** Sub-features cost $0 when no matching resources exist. Enabling after resource deployment creates a detection gap. The "enable when needed" approach creates a race condition where the resource exists before protection does.

### Deploy via IaC

All security services must be deployed via Terraform as part of the account baseline. No manual enablement.

- **Per-account controls:** `modules/security-baseline/` — deploys detective and responsive services (GuardDuty, Security Hub, Config, CloudTrail, Inspector, Macie, EventBridge, declarative policies)
- **Organisation-level controls:** `modules/org-policies/` — deploys preventive guardrails (SCPs, RCPs) at the OU level. Deployed once by the platform team.

---

## Mandatory Azure Security Services

### Every Azure Subscription Must Have

| Service | Purpose | Configuration |
|---|---|---|
| Microsoft Defender for Cloud | Threat detection + vulnerability assessment | ✅ Standard tier for VMs, App Services, Storage, SQL, Key Vaults, ARM, Containers |
| Azure Policy | Configuration compliance | ✅ CIS Azure Foundations Benchmark + Azure Security Benchmark assigned |
| Activity Log | API audit logging | ✅ Diagnostic settings forwarding Administrative, Security, Alert, Policy categories to Log Analytics |
| Azure Key Vault | Key/secret management | ✅ Per-classification-level vaults, RBAC auth, purge protection, audit logging to Log Analytics |
| NSG Flow Logs | Network traffic logging | ✅ All NSGs, sent to Log Analytics and Storage Account |
| Microsoft Sentinel | SIEM (native) | ✅ Enabled on Log Analytics workspace, Entra ID + Defender data connectors |

**Prohibited:**
- ❌ Disabling Defender for Cloud on any resource type
- ❌ Removing CIS or ASB policy assignments
- ❌ Key Vaults without purge protection or audit logging

### Deploy via IaC

All Azure security services must be deployed via Terraform as part of the subscription baseline using `modules/azure-security-baseline/`. No manual enablement.

---

## SIEM — MS Sentinel

### Architecture

```
AWS Security Services → Security Hub → EventBridge → S3/Kinesis → Sentinel Data Connector → MS Sentinel
Zscaler → Zscaler Sentinel Connector → MS Sentinel
BeyondTrust → BeyondTrust Syslog/API → MS Sentinel
Application Logs → CloudWatch → S3 → Sentinel Data Connector → MS Sentinel
```

### Data Sources (Mandatory)

| Source | Connector | Log Type |
|---|---|---|
| CloudTrail | Sentinel AWS S3 connector | Management events, data events |
| GuardDuty | Via Security Hub → EventBridge → S3 | Threat findings |
| Security Hub | Sentinel AWS S3 connector | Aggregated findings |
| VPC Flow Logs | Sentinel AWS S3 connector | Network flows |
| WAF Logs | Sentinel AWS S3 connector | Web application firewall |
| Zscaler ZIA | Zscaler Sentinel connector (native) | Web proxy, firewall, DNS, DLP |
| Zscaler ZPA | Zscaler Sentinel connector (native) | Private access logs |
| BeyondTrust | BeyondTrust Sentinel connector or Syslog | Privileged session logs, credential checkout |
| Entra ID | Native Sentinel connector | Sign-in logs, audit logs, risky users |
| GitHub | Sentinel GitHub connector | Audit logs, secret scanning alerts |

### Sentinel Analytics Rules (Minimum)

| Rule Category | Examples | Severity |
|---|---|---|
| Credential compromise | Impossible travel, brute force, credential stuffing | High |
| Privilege escalation | IAM policy changes, new admin users, role assumption anomalies | High |
| Data exfiltration | Unusual S3 downloads, large data transfers, DLP alerts from Zscaler | Critical |
| Lateral movement | Cross-account role assumption, unusual API calls | High |
| Malware/C2 | GuardDuty trojan findings, Zscaler malware blocks, DNS anomalies | Critical |
| Configuration drift | Security group changes, public S3 buckets, encryption disabled | Medium |
| Privileged access anomaly | BeyondTrust off-hours access, unusual credential checkout patterns | High |
| Application security | WAF blocks, authentication failures, API abuse | Medium |

### Sentinel Workbooks (Dashboards)

- ✅ AWS Security Overview (GuardDuty, Security Hub, Config compliance)
- ✅ Identity & Access (Entra ID sign-ins, IAM changes, BeyondTrust sessions)
- ✅ Network Security (VPC Flow Logs, Zscaler blocks, WAF events)
- ✅ Vulnerability Posture (Inspector findings, Security Hub scores)
- ✅ Incident Response (open incidents, MTTD/MTTR trends)

### Retention

| Log Type | Hot Storage (Sentinel) | Cold Storage (S3/Archive) |
|---|---|---|
| Security findings | 90 days | 1 year |
| CloudTrail | 90 days | 3 years |
| VPC Flow Logs | 30 days | 1 year |
| Application logs | 30 days | 90 days |
| BeyondTrust sessions | 90 days | 1 year |
| Zscaler logs | 90 days | 1 year |

---

## Zscaler — Web & Network Security

### Requirements

- ✅ All internet-bound traffic routed through Zscaler ZIA (Zero Trust Internet Access)
- ✅ Zscaler ZPA (Zero Trust Private Access) for internal application access
- ✅ SSL inspection enabled (with exceptions for certificate-pinned services)
- ✅ URL filtering policies enforced (block malicious, phishing, C2 categories)
- ✅ Cloud firewall rules for egress control
- ✅ DLP policies for sensitive data in transit (PII, credentials, source code)
- ✅ Bandwidth control for non-business traffic
- ✅ All Zscaler logs forwarded to MS Sentinel

### Zscaler Policies (Minimum)

| Policy | Action | Scope |
|---|---|---|
| Malware/phishing URLs | Block | All users |
| Uncategorised URLs | Caution page | All users |
| Cloud storage upload (personal) | Block | All users |
| Source code upload (non-GitHub) | Block | All users |
| SSL inspection bypass | Allow (no inspect) | Certificate-pinned services only |

---

## BeyondTrust — Privileged Access Management

### Requirements

- ✅ All privileged access to production systems via BeyondTrust
- ✅ Session recording enabled for all privileged sessions
- ✅ Credential checkout with approval workflow for production
- ✅ Just-in-time access (time-limited credential checkout)
- ✅ Automatic credential rotation after checkout expiry
- ✅ All BeyondTrust events forwarded to MS Sentinel

### Privileged Access Rules

| Access Type | Approval | Session Recording | Max Duration |
|---|---|---|---|
| Production AWS console | Manager + Security | ✅ Yes | 4 hours |
| Production database | Manager + Security | ✅ Yes | 2 hours |
| Production SSH/RDP | Manager + Security | ✅ Yes | 2 hours |
| Staging/Dev AWS console | Self-service | ✅ Yes | 8 hours |
| Break-glass (emergency) | Post-approval (CISO within 24h) | ✅ Yes | 1 hour |

**Prohibited:**
- ❌ Direct SSH/RDP to production without BeyondTrust
- ❌ Shared credentials for privileged access
- ❌ Permanent standing access to production (must be just-in-time)
- ❌ Disabling session recording

---

## Application Security Event Logging

All applications must emit structured security events to their Log Analytics workspace. These supplement infrastructure-level logging (CloudTrail, Activity Log, NSG Flow Logs) with application-layer visibility.

### Mandatory Security Event Categories

| Category | What to Log |
|---|---|
| Authentication | All login attempts (success + failure), MFA challenges, token refresh, session creation/destruction |
| Authorization | All access denied events, privilege escalation attempts, RBAC changes |
| Input Validation | All validation failures, malformed requests, schema violations |
| Suspicious Activity | Anomalous request patterns, brute force indicators, credential stuffing patterns |
| Configuration | Security setting changes, key rotation events, certificate changes |
| Data Access | Bulk data access, export operations, cross-boundary data movement |

### Required Log Fields

Every security event must include:
- ✅ Timestamp (ISO 8601 UTC)
- ✅ User identity (authenticated principal or `anonymous`)
- ✅ Source IP address
- ✅ Correlation ID (for request tracing across services)
- ✅ Action performed
- ✅ Outcome (success / failure / denied)
- ✅ Resource affected

### Log Sanitization

- ✅ Sanitize all user-provided content before logging (prevent log injection via newlines, control characters)
- ✅ Use parameterized/structured logging (structured fields, not string concatenation)
- ✅ Strip or encode special characters in user input before including in log messages
- ✅ Azure: use Application Insights custom events with typed properties
- ✅ AWS: use Lambda Powertools structured logging or equivalent

### Prohibited in Application Logs

- ❌ Passwords, API keys, session tokens, bearer tokens
- ❌ Credit card numbers (mask to last 4 digits if business-required)
- ❌ PII unless absolutely necessary and encrypted
- ❌ Connection strings, secrets, encryption keys
- ❌ Full request/response bodies containing sensitive data
- ❌ Stack traces containing secrets or internal paths (in production — sanitize before logging)

---

## Alerting & Escalation

### Alert Routing

| Source | Severity | Route |
|---|---|---|
| Sentinel — Critical rule | Critical | PagerDuty → On-call engineer → Incident Commander (15 min) |
| Sentinel — High rule | High | PagerDuty → On-call engineer (1 hour) |
| Sentinel — Medium rule | Medium | Teams #security-alerts → Security team (next business day) |
| GuardDuty — High/Critical | High/Critical | PagerDuty (via EventBridge → SNS) |
| Security Hub — Critical finding | Critical | PagerDuty (via EventBridge → SNS) |
| Zscaler — Malware/DLP | High | PagerDuty + Teams #security-alerts |
| BeyondTrust — Policy violation | High | PagerDuty + Teams #security-alerts |

### Alert Tuning

- ✅ Review false positive rate monthly
- ✅ Tune Sentinel analytics rules quarterly
- ✅ Document suppression rules with justification
- ✅ Target: < 10% false positive rate for high/critical alerts

---

## Automated Response

### EventBridge Rules (Minimum)

| Trigger | Automated Action |
|---|---|
| Public S3 bucket detected | Auto-remediate: set `BlockPublicAccess` to true |
| Security group allows 0.0.0.0/0 on SSH/RDP | Auto-remediate: remove rule, notify team |
| IAM user created with console access | Alert + require MFA within 24 hours |
| Root account login | Immediate PagerDuty alert to CISO |
| GuardDuty critical finding | Create Sentinel incident + PagerDuty alert |

---

## Metrics

| Metric | Target | Source |
|---|---|---|
| Security Hub score | > 90% | Security Hub |
| Config compliance | > 95% | AWS Config |
| GuardDuty findings (critical/high) | 0 unresolved > 7 days | GuardDuty |
| Sentinel alert false positive rate | < 10% | Sentinel analytics |
| Mean time to detect (MTTD) | < 15 min (critical) | Sentinel incidents |
| Log ingestion coverage | 100% of mandatory sources | Sentinel data connectors |

---

## Exception Process

Exceptions to mandatory security services require CISO approval. Document:
- Service and account affected
- Business justification
- Compensating controls
- Maximum exception duration (90 days)

---

## Review & Updates

- **Monthly:** Alert tuning, false positive review
- **Quarterly:** Sentinel rule review, data source coverage audit
- **Annually:** Full monitoring architecture review

---

## Related Documents

- `~/.kiro/settings/incident-response-standards.md`
- `~/.kiro/settings/security-governance-standards.md`
- `~/.kiro/settings/technical-steering-standards.md`
- `~/.kiro/settings/vulnerability-management-standards.md`

---

**Document Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Security Team  
**Next Review:** August 2026  
**Changes:** v1.3 — Added Application Security Event Logging section (mandatory event categories, required log fields, log sanitization, prohibited items) from Azure PaaS Guardrails review.
