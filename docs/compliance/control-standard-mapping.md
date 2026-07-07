# Control-to-Standard Mapping

**Version:** Auto-generated from CSV
**Last Regenerated:** May 27, 2026
**Owner:** Security Team + Architecture Team
**Source of Truth:** [`control-standard-mapping.csv`](control-standard-mapping.csv)

---

## Overview

This document maps every security and governance control from the SecureByDesign steering files to industry standards. It serves as:

- **Audit evidence** — shows auditors exactly how each standard requirement is met
- **Gap analysis tool** — identifies coverage across NIST CSF 2.0, NIST 800-53 rev5, SOC 2, CIS, NCSC CAF v4, and PCI DSS 4.0
- **Dual-cloud parity check** — ensures AWS and Azure implementations are equivalent
- **Terraform validation reference** — links controls to IaC modules that enforce them

> ⚠️ **This file is auto-generated from `control-standard-mapping.csv`.** Do not edit directly — edit the CSV and run `generate_controls_md.py` or save the CSV to trigger the regeneration hook.

---

## Summary

| Domain | Controls | Steering File(s) |
|---|---|---|
| Governance & Risk (GOV) | 15 | security-governance-standards.md |
| Identity & Access (IAM) | 13 | security-monitoring-standards.md, technical-steering-standards.md |
| Data Protection (DAT) | 19 | data-protection-standards.md |
| Threat Detection (DET) | 10 | security-monitoring-standards.md |
| Logging & Monitoring (LOG) | 12 | security-monitoring-standards.md, technical-steering-standards.md |
| Vulnerability Management (VUL) | 15 | vulnerability-management-standards.md |
| Incident Response (IR) | 10 | incident-response-standards.md |
| Network Security (NET) | 16 | security-monitoring-standards.md, technical-steering-standards.md |
| Secure Pipeline (PIP) | 14 | secure-pipeline-standards.md |
| Configuration Compliance (CFG) | 17 | project-rules-azure.md, security-monitoring-standards.md, technical-steering-standards.md |
| AI/ML Security (AI) | 25 | ai-ml-security-standards.md |
| Supply Chain (SC) | 6 | secure-pipeline-standards.md, vulnerability-management-standards.md |
| Architecture Governance (ARC) | 10 | design-phase-automation.md, full-stack-build-order-standards.md, technical-steering-standards.md, technology-placement-steering-standards.md |
| **Total** | **182** | |

---

## Standards Coverage

| Standard | Controls Mapped | Key Functions |
|---|---|---|
| NIST CSF 2.0 | 182 | Govern, Identify, Protect, Detect, Respond |
| NIST 800-53 rev5 | 182 | AC, AT, AU, CA, CM, CP, IA, IR, MP, PL, PM, RA, SA, SC, SI |
| SOC 2 Trust Service Criteria | 182 | CC1-CC9, availability, confidentiality |
| CIS Benchmarks (AWS + Azure) | 44 | Identity, Logging, Monitoring, Networking, Storage |
| NCSC CAF v4 | 182 | A (Managing risk), B (Protecting), C (Detecting), D (Minimising impact) |
| PCI DSS 4.0 | 182 | Requirements 1-12 (opt-in via project-config.yaml) |

---

## Governance & Risk (GOV)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| GOV-001 | Named Security Architect per project | GV.RR-01 | PM-2 | CC1.2 | A1.a | 12.1.1 | Organisational process | Organisational process |
| GOV-002 | Named Technical Lead accountable for vulnerability remediation | GV.RR-01 | PM-2 | CC1.2 | A1.a | 12.1.1 | Organisational process | Organisational process |
| GOV-003 | Documented escalation path to CISO | GV.RR-01 | PM-1 | CC1.2 | A1.a | 12.1.1 | Organisational process | Organisational process |
| GOV-004 | STRIDE threat model for every new solution | ID.RA-03 | RA-5 | CC3.2 | A2.a | 6.5.1 | Design phase deliverable | Design phase deliverable |
| GOV-005 | DREAD risk scoring for identified threats | ID.RA-04 | RA-5 | CC3.2 | A2.a | 6.5.1 | Design phase deliverable | Design phase deliverable |
| GOV-006 | Annual risk review for all production systems | ID.RA-04 | RA-3 | CC3.2 | A2.b | 12.4.1 | Organisational process | Organisational process |
| GOV-007 | Risk register maintained per project | ID.RA-05 | RA-3 | CC3.2 | A2.b | 12.4.1 | GitHub Issues with risk label | GitHub Issues with risk label |
| GOV-008 | Risk appetite documented per data classification level | GV.RM-02 | RA-3 | CC3.1 | A2.a | 12.4.1 | Documented in governance standards | Documented in governance standards |
| GOV-009 | Security exception process with time-limited approval | GV.PO-01 | PM-1 | CC1.1 | A1.b | 12.3.1 | Exception register with expiry dates | Exception register with expiry dates |
| GOV-010 | Quarterly access reviews | PR.AA-05 | AC-2 | CC6.2 | B2.a | 7.2.4 | IAM Access Analyzer + manual review | Entra ID Access Reviews |
| GOV-011 | Security training - OWASP Top 10 annual for all developers | GV.AT-01 | AT-2 | CC1.4 | B6.a | 6.5.1; 12.6.1 | LMS tracking | LMS tracking |
| GOV-012 | Security onboarding within 30 days for new joiners | GV.AT-01 | AT-2 | CC1.4 | B6.a | 12.6.3 | Onboarding checklist | Onboarding checklist |
| GOV-013 | DataClassification tag on all AWS resources | ID.AM-01 | CM-8 | CC6.1 | A3.a | 12.5.1 | AWS Config rule (required-tags) | Azure Policy (require tag) |
| GOV-014 | Compliance automation - no manual evidence collection | GV.OC-03 | CA-7 | CC4.1 | A1.c | 12.4.2 | AWS Audit Manager + Config + Security Hub | Defender for Cloud + Azure Policy |
| GOV-015 | Continuous compliance monitoring (not point-in-time) | DE.CM-09 | CA-7 | CC4.1 | A1.c | 12.4.2 | Security Hub continuous scoring | Defender Secure Score continuous |

---

## Identity & Access (IAM)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| IAM-001 | IAM roles for all service-to-service auth (no access keys) | PR.AA-01 | IA-2 | CC6.1 | B2.a | 8.6.1 | IAM roles + OIDC federation | Managed Identities |
| IAM-002 | OIDC federation for GitHub Actions (no long-lived credentials) | PR.AA-01 | IA-5 | CC6.1 | B2.a | 8.6.1 | GitHub OIDC provider + IAM role | Workload Identity Federation |
| IAM-003 | IAM role per Lambda function / ECS task (no shared roles) | PR.AA-01 | AC-6 | CC6.3 | B2.a | 7.2.2 | Separate IAM roles per function | Separate Managed Identities per app |
| IAM-004 | Least privilege - no wildcard resource in production IAM policies | PR.AA-01 | AC-6 | CC6.3 | B2.a | 7.2.2 | IAM Access Analyzer | Azure RBAC (no Owner at subscription) |
| IAM-005 | MFA required for admin users | PR.AA-01 | IA-2 | CC6.1 | B2.a | 8.4.2 | Cognito MFA policy / IAM MFA | Entra ID Conditional Access (MFA) |
| IAM-006 | All privileged access to production via BeyondTrust PAM | PR.AA-02 | RA-5 | CC6.1 | B2.a | 8.2.1; 7.2.1 | BeyondTrust integration | BeyondTrust integration |
| IAM-007 | Just-in-time access with time-limited credential checkout | PR.AA-02 | RA-5 | CC6.1 | B2.a | 7.2.5 | BeyondTrust JIT checkout | BeyondTrust JIT checkout |
| IAM-008 | Session recording for all privileged sessions | PR.AA-02 | AU-2 | CC6.1 | B2.a | 8.2.8 | BeyondTrust session recording | BeyondTrust session recording |
| IAM-009 | No direct SSH/RDP to production without BeyondTrust | PR.AA-02 | RA-5 | CC6.1 | B2.a | 8.2.1 | Security group rules (no 22/3389 from 0.0.0.0/0) | NSG rules (no 22/3389 from Any) |
| IAM-010 | No permanent standing access to production | PR.AA-05 | AC-2 | CC6.2 | B2.a | 7.2.5 | BeyondTrust time-limited access | Entra PIM (time-bound assignments) |
| IAM-011 | Unused IAM roles/policies removed within 90 days | PR.AA-05 | AC-2 | CC6.2 | B2.a | 7.2.4 | IAM Access Analyzer | Entra ID Access Reviews |
| IAM-012 | OAuth 2.0 / OIDC for all application authentication | PR.AA-01 | IA-2 | CC6.1 | B2.a | 8.3.1 | Cognito / Auth0 / Entra ID | Entra ID / Auth0 |
| IAM-013 | No custom authentication systems | PR.AA-01 | IA-2 | CC6.1 | B2.a | 8.3.1 | Managed IdP only (Cognito/Auth0/Entra) | Managed IdP only (Entra ID/Auth0) |

---

## Data Protection (DAT)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| DAT-001 | Encryption at rest mandatory for all data (CMK for Restricted/Confidential) | PR.DS-01 | SC-13 | CC6.1 | B3.a | 3.5.1 | KMS CMK per classification level | Key Vault per classification level |
| DAT-002 | TLS 1.3 minimum for all data in transit (TLS 1.2 for legacy) | PR.DS-02 | SC-13 | CC6.1 | B3.a | 4.2.1 | ALB/CloudFront TLS policy | App Gateway/Front Door TLS policy |
| DAT-003 | S3 bucket policies deny non-SSL requests | PR.DS-02 | SC-13 | CC6.1 | B3.a | 4.2.1 | S3 bucket policy (aws:SecureTransport) | Storage Account (HTTPS only) |
| DAT-004 | KMS key rotation enabled (automatic annual) | PR.DS-01 | SC-13 | CC6.1 | B3.a | 3.6.1 | KMS automatic rotation | Key Vault key rotation policy |
| DAT-005 | KMS key access restricted to specific IAM roles (not account-wide) | PR.DS-01 | SC-13 | CC6.1 | B3.a | 3.6.1 | KMS key policy (named principals) | Key Vault RBAC (named principals) |
| DAT-006 | Amazon Macie enabled for sensitive data discovery (weekly scans) | ID.AM-08 | MP-6 | CC6.1 | B3.b | 3.1.1 | Macie automated discovery jobs | Microsoft Purview Information Protection |
| DAT-007 | No PII in application logs (mask or hash) | PR.DS-01 | MP-4 | CC6.5 | B3.b | 3.4.1 | Application code review + log sanitisation | Application code review + log sanitisation |
| DAT-008 | DLP policies in Zscaler for outbound traffic | PR.DS-01 | SC-7 | CC6.5 | B3.b | 3.4.1 | Zscaler ZIA DLP policies | Zscaler ZIA DLP policies |
| DAT-009 | S3 BlockPublicAccess enabled at account level | PR.DS-01 | AC-6 | CC6.1 | B3.a | 3.5.1 | S3 account-level public access block | Storage Account (no public blob access) |
| DAT-010 | Dedicated AWS accounts for Restricted data workloads | PR.DS-01 | SC-7 | CC6.1 | B3.a | 12.5.2 | AWS Organizations account separation | Dedicated subscriptions/resource groups |
| DAT-011 | Cross-account access via IAM roles only (documented and approved) | PR.AA-01 | AC-6 | CC6.3 | B2.a | 7.2.2 | IAM cross-account roles | Azure Lighthouse / cross-tenant RBAC |
| DAT-012 | All backups encrypted with same or higher key as source | PR.DS-01 | SI-12 | CC6.1 | B3.a | 3.5.1 | AWS Backup encryption config | Azure Backup encryption |
| DAT-013 | AWS Backup vault lock for Restricted data (WORM) | PR.DS-01 | SI-12 | CC6.1 | B3.a | 3.5.1 | Backup vault lock policy | Immutable vault (Azure Backup) |
| DAT-014 | Data residency in eu-west-2 (London) by default | GV.OC-02 | AU-6 | CC6.1 | B3.c | N/A | Region restriction (SCP) | Azure Policy (allowed locations: uksouth) |
| DAT-015 | Cross-border transfers require DTIA approved by DPO | GV.OC-02 | AU-6 | CC6.1 | B3.c | N/A | Organisational process | Organisational process |
| DAT-016 | GDPR right-to-erasure processed within 30 days | GV.OC-02 | AU-6 | CC6.5 | B3.c | N/A | Application deletion workflow | Application deletion workflow |
| DAT-017 | S3 lifecycle policies on all buckets | PR.DS-10 | MP-6 | CC6.5 | B3.c | 3.1.1 | S3 lifecycle configuration | Storage lifecycle management |
| DAT-018 | Data classification per field in Data Model Document | ID.AM-08 | RA-3 | CC6.1 | A3.a | 3.2.1 | Design phase deliverable | Design phase deliverable |
| DAT-019 | Data in use: clear sensitive data from memory after use and no long-lived decrypted secret caching | PR.DS-01 | SC-13 | CC6.1 | B3.a | 3.5.1 | Secure coding practices | Secure coding practices |

---

## Threat Detection (DET)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| DET-001 | GuardDuty enabled in all regions with all protection types (S3/EKS/Lambda/RDS/Malware/Runtime/ECS) | DE.CM-01 | SI-4 | CC7.2 | C1.a | 11.5.1 | GuardDuty (all regions all protections) | Defender for Cloud (Standard tier all resource types) |
| DET-002 | Security Hub enabled with CIS + AWS Foundational Best Practices (mandatory — no toggle) | DE.CM-09 | SI-4 | CC7.2 | C1.a | 11.5.1 | Security Hub (CIS + FSBP standards) | Defender Secure Score |
| DET-003 | MS Sentinel as central SIEM for both clouds | DE.AE-02 | SI-4 | CC7.2 | C1.b | 10.4.1 | AWS → S3 connector → Sentinel | Native Sentinel integration |
| DET-004 | Sentinel analytics rules for credential compromise detection | DE.AE-03 | SI-4 | CC7.2 | C1.c | 10.4.1 | Sentinel analytics rules (impossible travel/brute force) | Sentinel analytics rules |
| DET-005 | Sentinel analytics rules for privilege escalation detection | DE.AE-03 | SI-4 | CC7.2 | C1.c | 10.4.1 | Sentinel analytics rules (IAM changes/new admins) | Sentinel analytics rules |
| DET-006 | Sentinel analytics rules for data exfiltration detection | DE.AE-03 | SI-4 | CC7.2 | C1.c | 10.4.1 | Sentinel analytics rules (unusual S3 downloads/DLP) | Sentinel analytics rules |
| DET-007 | Auto-remediate public S3 buckets (block public access) | RS.MI-01 | SI-2 | CC7.3 | C2.a | 11.5.1 | EventBridge → Lambda (PutPublicAccessBlock) + SNS alert | Azure Policy (deny effect) |
| DET-008 | Auto-remediate open security groups (revoke 0.0.0.0/0 on non-80/443) | RS.MI-01 | SI-2 | CC7.3 | C2.a | 11.5.1 | EventBridge → Lambda (RevokeSecurityGroupIngress) + SNS alert | Azure Policy (deny open NSG rules) |
| DET-009 | Root account login triggers immediate CISO alert | DE.AE-06 | SI-4 | CC7.2 | C1.c | 10.2.1 | EventBridge rule → SNS → PagerDuty | Entra ID Global Admin sign-in alert |
| DET-010 | Alert false positive rate target < 10% | DE.AE-07 | SI-4 | CC7.2 | C1.b | 10.4.2 | Monthly Sentinel alert tuning | Monthly Sentinel alert tuning |

---

## Logging & Monitoring (LOG)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| LOG-001 | CloudTrail organisation trail all regions (management + data events) | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.1 | CloudTrail (org trail all regions) | Activity Log diagnostic settings |
| LOG-002 | VPC Flow Logs enabled on all VPCs | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.1 | VPC Flow Logs → CloudWatch + S3 | NSG Flow Logs → Log Analytics + Storage |
| LOG-003 | Security log retention - 90 days hot / 1 year cold | DE.CM-09 | AU-2 | CC7.2 | C1.b | 10.5.1 | S3 lifecycle (90d → Glacier → 1yr delete) | Log Analytics retention (90d) + Storage (1yr) |
| LOG-004 | CloudTrail logs retained 3 years | DE.CM-09 | AU-2 | CC7.2 | C1.b | 10.5.1 | S3 lifecycle (3yr retention) | Activity Log archive (3yr) |
| LOG-005 | All Zscaler logs forwarded to Sentinel | DE.CM-09 | AU-2 | CC7.2 | C1.b | 10.3.1 | Zscaler Sentinel connector | Zscaler Sentinel connector |
| LOG-006 | All BeyondTrust events forwarded to Sentinel | DE.CM-09 | AU-2 | CC7.2 | C1.b | 10.3.1 | BeyondTrust Sentinel connector | BeyondTrust Sentinel connector |
| LOG-007 | GitHub audit logs forwarded to Sentinel | DE.CM-09 | AU-2 | CC7.2 | C1.b | 10.3.1 | GitHub Sentinel connector | GitHub Sentinel connector |
| LOG-008 | Structured JSON logging with correlation IDs | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.2 | CloudWatch Logs (JSON format) | Log Analytics (JSON format) |
| LOG-009 | No sensitive data in application logs | PR.DS-01 | MP-4 | CC6.5 | B3.b | 3.4.1 | Log sanitisation in code | Log sanitisation in code |
| LOG-010 | Application security events logged (auth authz input-validation suspicious-activity) | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.1 | CloudWatch Logs structured events | Application Insights custom events |
| LOG-011 | Log sanitization to prevent log injection | PR.DS-01 | AU-2 | CC6.5 | C1.a | 10.3.4 | Parameterized logging (no string concat) | Parameterized logging (no string concat) |
| LOG-012 | Mandatory log fields: timestamp identity source-IP correlation-ID action outcome | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.2 | Lambda Powertools / structured logging | Application Insights / structured logging |

---

## Vulnerability Management (VUL)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| VUL-001 | Critical vulnerabilities remediated within 24 hours | RS.MI-02 | SI-2 | CC7.4 | B4.b | 6.3.3 | Inspector + Security Hub SLA tracking | Defender Vulnerability Assessment |
| VUL-002 | High vulnerabilities remediated within 7 days | RS.MI-02 | SI-2 | CC7.4 | B4.b | 6.3.3 | Inspector + Security Hub SLA tracking | Defender Vulnerability Assessment |
| VUL-003 | SAST on every pull request (CodeQL + Semgrep) | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.2.4 | GitHub CodeQL + Semgrep in Actions | GitHub CodeQL + Semgrep in Actions |
| VUL-004 | SCA on every pull request (Dependabot/Trivy) | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.3.1 | Dependabot + Trivy in Actions | Dependabot + Trivy in Actions |
| VUL-005 | DAST against staging after deployment (OWASP ZAP) | DE.CM-08 | SA-11 | CC7.1 | C2.a | 11.3.1 | OWASP ZAP baseline scan in Actions | OWASP ZAP baseline scan in Actions |
| VUL-006 | IaC scanning on every PR (Checkov + tfsec) | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.2.4 | Checkov + tfsec in Actions | Checkov + tfsec in Actions |
| VUL-007 | Container image scanning on build and in ECR | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.3.1 | Trivy in Actions + ECR enhanced scanning (Inspector) | Trivy in Actions + Defender for Containers |
| VUL-008 | Block deployment of images with critical/high CVEs | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.3.3 | CI gate (Trivy --exit-code 1) | CI gate (Trivy --exit-code 1) |
| VUL-009 | Runtime vulnerability scanning by workload type (Inspector for containers/Lambda; Rapid7 for EC2) | DE.CM-08 | SI-2 | CC7.1 | C2.a | 11.3.1 | Inspector (ECR/Lambda) + Rapid7 agent (EC2) | Defender Vulnerability Assessment |
| VUL-010 | SBOM generated on every release (CycloneDX format) | ID.AM-02 | CM-8 | CC6.1 | A3.b | 6.3.2 | Syft in CI pipeline | Syft in CI pipeline |
| VUL-011 | Secrets scanning with push protection enabled | PR.DS-06 | AC-3 | CC6.1 | B4.a | 6.2.4 | GitHub secret scanning + push protection | GitHub secret scanning + push protection |
| VUL-012 | Annual external penetration test (CREST-certified) | DE.CM-08 | SA-11 | CC4.1 | C2.b | 11.4.1 | Third-party pen test | Third-party pen test |
| VUL-013 | Base image rebuild if > 30 days old or critical CVE | PR.DS-08 | SI-2 | CC7.1 | B4.b | 6.3.3 | Automated rebuild pipeline | Automated rebuild pipeline |
| VUL-014 | Dependabot enabled for all repositories | PR.DS-08 | SI-2 | CC7.1 | B4.b | 6.3.1 | GitHub Dependabot (alerts + security updates) | GitHub Dependabot (alerts + security updates) |
| VUL-015 | Lock files committed for deterministic builds | PR.DS-08 | SA-11 | CC7.1 | A4.a | 6.3.2 | package-lock.json / poetry.lock in repo | package-lock.json / poetry.lock in repo |

---

## Incident Response (IR)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| IR-001 | Incident severity classification (SEV-1 to SEV-4) with response times | RS.MA-01 | IR-4 | CC7.3 | D1.a | 12.10.1 | PagerDuty severity routing | PagerDuty severity routing |
| IR-002 | 24/7 on-call rotation via PagerDuty | RS.MA-01 | IR-1 | CC7.3 | D1.a | 12.10.1 | PagerDuty on-call schedules | PagerDuty on-call schedules |
| IR-003 | SEV-1 escalation to Incident Commander within 15 minutes | RS.MA-02 | IR-6 | CC7.4 | D1.a | 12.10.1 | PagerDuty escalation policy | PagerDuty escalation policy |
| IR-004 | Forensic snapshot of EBS volumes before remediation | RS.AN-03 | AU-7 | CC7.4 | D1.b | 12.10.5 | EBS snapshot automation | Disk snapshot automation |
| IR-005 | Evidence preservation in immutable forensics S3 bucket (Object Lock) | RS.AN-03 | AU-7 | CC7.4 | D1.b | 12.10.5 | S3 Object Lock (WORM) forensics bucket | Immutable Storage (legal hold) |
| IR-006 | Post-incident review within 5 business days (blameless) | RS.IM-01 | IR-4 | CC7.5 | D2.a | 12.10.6 | PIR document template | PIR document template |
| IR-007 | Quarterly tabletop exercises (rotate scenarios) | RS.IM-02 | IR-1 | CC7.5 | D1.c | 12.10.2 | Tabletop exercise schedule | Tabletop exercise schedule |
| IR-008 | Monthly alerting pipeline verification (synthetic events) | DE.CM-09 | SI-4 | CC7.2 | C1.b | 12.10.4 | Synthetic test events → Sentinel → PagerDuty | Synthetic test events → Sentinel → PagerDuty |
| IR-009 | ICO notification within 72 hours for GDPR breaches | RS.CO-02 | AU-6 | CC7.4 | D1.a | 12.10.1 | DPO-led notification process | DPO-led notification process |
| IR-010 | MTTD target < 15 minutes for critical incidents | DE.AE-06 | IR-4 | CC7.2 | C1.c | 12.10.1 | Sentinel alert latency monitoring | Sentinel alert latency monitoring |

---

## Network Security (NET)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| NET-001 | VPC with private subnets for all compute (Lambda VPC / Fargate / ECS) | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.2.1 | VPC private subnets | VNet with private subnets |
| NET-002 | Public subnets only for load balancers | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.2.1 | ALB in public subnet only | App Gateway in public subnet only |
| NET-003 | VPC endpoints for all AWS services from private subnets | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.4.1 | VPC endpoints (S3/DynamoDB/SQS/SNS/KMS/ECR) | Private Endpoints for PaaS services |
| NET-004 | Security groups as primary access control (least privilege) | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.3.1 | Security groups (specific ports/sources) | NSG rules (specific ports/sources) |
| NET-005 | AWS WAF for all public APIs | PR.DS-02 | SC-7 | CC6.6 | B5.b | 6.4.1 | AWS WAF (managed rule sets) | Azure Front Door WAF / App Gateway WAF |
| NET-006 | DDoS protection for public-facing services | PR.DS-02 | SC-7 | CC6.6 | B5.b | 1.4.2 | AWS Shield Standard (automatic) | Azure DDoS Protection Standard |
| NET-007 | All internet-bound traffic routed through Zscaler ZIA | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.4.1 | Zscaler ZIA (Zero Trust Internet Access) | Zscaler ZIA (Zero Trust Internet Access) |
| NET-008 | Zscaler ZPA for internal application access | PR.AA-02 | SC-7 | CC6.6 | B2.a | 1.4.1 | Zscaler ZPA (Zero Trust Private Access) | Zscaler ZPA (Zero Trust Private Access) |
| NET-009 | SSL inspection enabled (with certificate-pinned exceptions) | DE.CM-01 | SC-7 | CC6.6 | C1.a | 4.2.1 | Zscaler SSL inspection | Zscaler SSL inspection |
| NET-010 | URL filtering - block malicious/phishing/C2 categories | DE.CM-01 | SC-7 | CC6.6 | B5.b | 1.4.2 | Zscaler URL filtering policies | Zscaler URL filtering policies |
| NET-011 | WAF Bot Protection enabled for all public-facing applications | PR.DS-02 | SC-7 | CC6.6 | B5.b | 6.4.1 | AWS WAF Bot Control managed rule group | App Gateway WAF Bot Protection |
| NET-012 | Rate limiting at API gateway layer (identity and IP and resource-based) | PR.DS-02 | SC-5 | CC6.6 | B5.b | 6.4.1 | API Gateway throttling (per-method/per-client) | APIM rate-limit + rate-limit-by-key policies |
| NET-013 | Geo-filtering for applications with known geographic boundaries | PR.DS-02 | SC-7 | CC6.6 | B5.b | 1.4.2 | CloudFront geo-restriction / WAF geo-match | App Gateway WAF geo-match / Front Door geo-filtering |
| NET-014 | Circuit breaker pattern for all downstream dependencies | PR.DS-02 | SC-5 | CC6.6 | B5.b | N/A | Application-level (Polly/resilience4j) | Application-level (Polly/resilience4j) |
| NET-015 | Connection timeout 30-60s for synchronous APIs | PR.DS-02 | SC-5 | CC6.6 | B5.b | N/A | API Gateway timeout / ALB idle timeout | APIM timeout / App Gateway timeout |
| NET-016 | IP restrictions as defence-in-depth on PaaS services | PR.DS-02 | SC-7 | CC6.6 | B5.a | 1.3.1 | Security groups / API Gateway resource policies | App Service IP restrictions / NSG rules |

---

## Secure Pipeline (PIP)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| PIP-001 | Pin all third-party GitHub Actions to full commit SHA | PR.DS-08 | SA-11 | CC6.8 | A4.a | 6.2.4 | GitHub Actions pinned to SHA | GitHub Actions pinned to SHA |
| PIP-002 | Least privilege permissions block in every workflow | PR.AA-01 | AC-6 | CC6.3 | B4.a | 6.2.4 | permissions: {} default + per-job grants | permissions: {} default + per-job grants |
| PIP-003 | CODEOWNERS requiring security team review for sensitive paths | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.2.3 | CODEOWNERS file (IAM/KMS/WAF/Dockerfile) | CODEOWNERS file (IAM/KMS/WAF/Dockerfile) |
| PIP-004 | GitHub Actions OIDC for AWS auth (no long-lived keys) | PR.AA-01 | IA-5 | CC6.1 | B2.a | 6.2.4 | OIDC provider + assume-role-with-web-identity | Workload Identity Federation |
| PIP-005 | Environment-scoped secrets for production | PR.DS-06 | AC-3 | CC6.1 | B3.a | 6.2.4 | GitHub environment secrets (prod separate) | GitHub environment secrets (prod separate) |
| PIP-006 | Production deployment requires manual approval | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.5.4 | GitHub environment protection (required reviewers) | GitHub environment protection (required reviewers) |
| PIP-007 | Production deployment from main branch only | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.5.4 | Branch restriction on prod environment | Branch restriction on prod environment |
| PIP-008 | Container images tagged with Git SHA (not latest) | PR.DS-08 | SA-11 | CC6.8 | A4.a | 6.5.3 | ECR image tag = commit SHA | ACR image tag = commit SHA |
| PIP-009 | ECR image tag immutability enabled | PR.DS-08 | SA-11 | CC6.8 | A4.a | 6.5.3 | ECR tag immutability setting | ACR content trust |
| PIP-010 | Branch protection - no force push to main | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.5.4 | GitHub branch protection rules | GitHub branch protection rules |
| PIP-011 | Minimum 1 reviewer for all PRs | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.2.3 | Branch protection (required reviews) | Branch protection (required reviews) |
| PIP-012 | All CI checks must pass before merge | PR.DS-08 | SA-11 | CC7.1 | B4.a | 6.5.4 | Branch protection (required status checks) | Branch protection (required status checks) |
| PIP-013 | Automated rollback on health check failure | RS.MI-01 | SA-11 | CC7.4 | D1.b | 6.5.4 | Blue/green deployment with health checks | Blue/green deployment with health checks |
| PIP-014 | Licence compliance check (reject GPL in proprietary code) | GV.OC-02 | IP-1 | CC6.8 | A4.b | 6.3.2 | Trivy licence scan in CI | Trivy licence scan in CI |

---

## Configuration Compliance (CFG)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| CFG-001 | AWS Config enabled for all resource types | DE.CM-09 | CM-2 | CC7.1 | B4.c | 2.2.1 | AWS Config (all resource types) | Azure Policy (all resource types) |
| CFG-002 | CIS Benchmark conformance packs deployed | DE.CM-09 | CM-2 | CC7.1 | B4.c | 2.2.1 | Config conformance packs (CIS) | Azure Policy (CIS + ASB assignments) |
| CFG-003 | AWS Config compliance target > 95% | DE.CM-09 | CM-2 | CC7.1 | B4.c | 2.2.1 | Config compliance dashboard | Azure Policy compliance dashboard |
| CFG-004 | Security Hub score target > 90% | DE.CM-09 | CM-2 | CC7.1 | B4.c | 2.2.1 | Security Hub score | Defender Secure Score |
| CFG-005 | All security services deployed via IaC (no manual enablement) | PR.PS-01 | CM-2 | CC6.8 | B4.a | 2.2.1 | Terraform modules for security baseline | Terraform modules for security baseline |
| CFG-006 | No manual resource creation (IaC for all infrastructure) | PR.PS-01 | CM-2 | CC6.8 | B4.a | 2.2.1 | Terraform/CloudFormation | Terraform |
| CFG-007 | Serverless-first compute (Lambda/Fargate preferred) | PR.PS-01 | CM-2 | CC6.8 | B4.a | 2.2.5 | Lambda / Fargate usage | Functions / Container Apps |
| CFG-008 | EBS snapshot public sharing blocked (account-level) | PR.DS-01 | AC-6 | CC6.1 | B3.a | 2.2.4 | aws_ebs_snapshot_block_public_access | N/A (Azure has no equivalent) |
| CFG-009 | AMI public sharing blocked (account-level) | PR.DS-01 | AC-6 | CC6.1 | B3.a | 2.2.4 | aws_ec2_image_block_public_access | N/A (Azure has no equivalent) |
| CFG-010 | EC2 serial console disabled (account-level) | PR.AA-01 | AC-3 | CC6.1 | B2.a | 2.2.7 | aws_ec2_serial_console_access (disabled) | N/A (Azure has no equivalent) |
| CFG-011 | IMDSv2 required as account default for new instances | PR.AA-01 | AC-3 | CC6.1 | B2.a | 2.2.7 | aws_ec2_instance_metadata_defaults (http_tokens=required) | N/A (Azure has no equivalent) |
| CFG-012 | EBS encryption enabled by default (account-level) | PR.DS-01 | SC-13 | CC6.1 | B3.a | 3.5.1 | aws_ebs_encryption_by_default | Encryption at rest (default for managed disks) |
| CFG-013 | Organisation-level preventive guardrails (SCPs/RCPs) deployed | PR.PS-01 | CM-2 | CC6.8 | B4.a | 1.2.1 | SCPs (region deny / root deny / EBS API deny / Lambda org-only / KMS grants) + RCPs (S3 TLS / S3 KMS / KMS org-only) | Azure Policy (built-in initiatives) |
| CFG-014 | Azure PaaS hardening: HTTPS Only and TLS 1.2+ and remote debugging disabled and HSTS enabled | PR.PS-01 | CM-2 | CC6.8 | B4.c | 2.2.4 | N/A (Lambda has no equivalent settings) | App Service / Function App configuration settings |
| CFG-015 | Azure PaaS: App Service Authentication enabled (anonymous access disabled unless approved) | PR.AA-01 | AC-3 | CC6.1 | B2.a | 8.3.1 | API Gateway authorizers (Cognito/IAM) | App Service EasyAuth (Entra ID) |
| CFG-016 | Session management: Secure/HttpOnly/SameSite cookies and 15-30 min timeout and anti-CSRF tokens | PR.AA-01 | AC-12 | CC6.1 | B2.a | 8.2.8 | Application-level session config | Application-level session config |
| CFG-017 | Malware scanning enabled for file upload storage | DE.CM-01 | SI-3 | CC7.2 | C1.a | 5.2.1 | GuardDuty Malware Protection for S3 | Defender for Storage malware scanning |

---

## AI/ML Security (AI)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| AI-001 | Bedrock Guardrails on all LLM invocations (content + PII filters) | GV.OC-03 | SA-11 | CC6.1 | B4.d | N/A | Bedrock Guardrails configuration | Azure AI Content Safety |
| AI-002 | Input validation - reject inputs exceeding max token length | PR.DS-08 | SA-11 | CC6.1 | B4.d | N/A | Application input validation | Application input validation |
| AI-003 | Input sanitisation - strip prompt injection patterns | PR.DS-08 | SA-11 | CC6.1 | B4.d | N/A | Pre-processing filter | Pre-processing filter |
| AI-004 | Rate limiting per user/session (denial-of-wallet prevention) | PR.DS-08 | SA-11 | CC6.1 | B5.b | 6.4.1 | API Gateway throttling + application limits | API Management throttling + application limits |
| AI-005 | Kill switch for every agentic system (SSM Parameter Store) | RS.MI-01 | SA-11 | CC7.3 | D1.b | 12.10.1 | SSM Parameter Store kill switch | App Configuration kill switch |
| AI-006 | Agent tool access restricted to minimum required (least privilege) | PR.AA-01 | AC-6 | CC6.3 | B2.a | 7.2.2 | IAM policy per agent (specific actions/resources) | RBAC per agent identity |
| AI-007 | Maximum iteration and token budget per agent invocation | PR.DS-08 | SA-11 | CC6.1 | B4.d | 6.4.1 | Application-level limits | Application-level limits |
| AI-008 | Model invocation logging enabled | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.1 | Bedrock model invocation logging to S3 | Azure OpenAI diagnostic logging |
| AI-009 | RAG knowledge base access controlled by IAM (least privilege) | PR.AA-01 | AC-6 | CC6.3 | B2.a | N/A | Bedrock KB IAM policies | Azure AI Search RBAC |
| AI-010 | System prompts stored in version control with PR review | PR.DS-08 | SA-11 | CC6.8 | B1.a | N/A | Git-tracked prompts | Git-tracked prompts |
| AI-011 | AI solutions must disclose AI involvement to end users | GV.OC-03 | PM-1 | CC1.5 | A1.b | N/A | UI disclosure | UI disclosure |
| AI-012 | No decisions on protected characteristics (bias prevention) | GV.OC-03 | PM-1 | CC1.5 | A1.b | N/A | Bias assessment in design phase | Bias assessment in design phase |
| AI-013 | Memory session isolation and content validation | PR.DS-01 | SC-13 | CC6.1 | B4.d | N/A | Application memory isolation | Application memory isolation |
| AI-014 | Memory sanitisation with TTL and forensic snapshots | PR.DS-01 | SI-12 | CC6.1 | B4.d | N/A | TTL + S3 Object Lock snapshots | TTL + Immutable Storage snapshots |
| AI-015 | Inter-agent mutual authentication and communication validation | PR.AA-01 | IA-2 | CC6.1 | B5.a | N/A | mTLS / signed tokens between agents | mTLS / signed tokens between agents |
| AI-016 | Rogue agent detection and automated quarantine | DE.CM-01 | SI-4 | CC7.2 | C1.c | N/A | Behavioural monitoring + auto-isolate | Behavioural monitoring + auto-isolate |
| AI-017 | Agent identity management with continuous verification | PR.AA-01 | IA-2 | CC6.1 | B2.a | N/A | IAM role per agent + JIT credentials | Managed Identity per agent + PIM |
| AI-018 | Autonomy level declared and enforced per agent | GV.OC-03 | PM-1 | CC1.1 | A1.b | N/A | Agent Job Spec + runtime enforcement | Agent Job Spec + runtime enforcement |
| AI-019 | AI-generated code executed in sandboxed environments only | PR.DS-08 | SA-11 | CC6.1 | B4.d | N/A | Docker/Lambda sandbox + no network | Container Apps sandbox + no network |
| AI-020 | Command whitelist for autonomous agent execution | PR.AA-01 | AC-6 | CC6.3 | B4.d | N/A | Allowlist + deny-all default | Allowlist + deny-all default |
| AI-021 | Static analysis on AI-generated code before execution | PR.DS-08 | SA-11 | CC7.1 | B4.a | N/A | Static analysis + CVE scan | Static analysis + CVE scan |
| AI-022 | Hallucination detection with multi-source validation | PR.DS-08 | SA-11 | CC6.1 | B4.d | N/A | RAG grounding + cross-reference validation | RAG grounding + cross-reference validation |
| AI-023 | Goal alignment monitoring and behavioural auditing | DE.CM-01 | SI-4 | CC7.2 | C1.c | N/A | Secondary model audit + red teaming | Secondary model audit + red teaming |
| AI-024 | Immutable cryptographically signed audit logs for all agent actions | DE.CM-09 | AU-2 | CC7.2 | C1.a | 10.2.1 | S3 Object Lock + signed logs | Immutable Blob + signed logs |
| AI-025 | Cross-agent privilege delegation prevention | PR.AA-01 | AC-6 | CC6.3 | B2.a | N/A | No implicit delegation + validation per hop | No implicit delegation + validation per hop |

---

## Supply Chain (SC)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| SC-001 | SBOM generated on every release (CycloneDX format) | ID.AM-02 | CM-8 | CC6.1 | A3.b | 6.3.2 | Syft in CI → S3 artifact | Syft in CI → Storage artifact |
| SC-002 | Pin GitHub Actions to commit SHA (not tags) | PR.DS-08 | SA-11 | CC6.8 | A4.a | 6.2.4 | Workflow file audit | Workflow file audit |
| SC-003 | New dependency review before adding (maintainer/security/licence) | PR.DS-08 | SA-9 | CC6.8 | A4.b | 6.3.2 | PR description justification | PR description justification |
| SC-004 | No dependencies from unknown single-maintainer packages without review | PR.DS-08 | SA-9 | CC6.8 | A4.b | 6.3.2 | Team review process | Team review process |
| SC-005 | Verify package checksums in CI | PR.DS-08 | SA-11 | CC6.8 | A4.a | 6.3.2 | Lock file integrity check | Lock file integrity check |
| SC-006 | Dependabot security updates auto-merge for patch versions | RS.MI-02 | SI-2 | CC7.1 | B4.b | 6.3.1 | Dependabot auto-merge config | Dependabot auto-merge config |

---

## Architecture Governance (ARC)

| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |
|---|---|---|---|---|---|---|---|---|
| ARC-001 | Architecture Design Document (ADD) required before development | GV.PO-01 | PL-1 | CC1.1 | A1.b | 12.3.1 | Design phase process | Design phase process |
| ARC-002 | Architecture Decisions documented in ADD Section 2 for all major decisions | GV.PO-01 | PL-1 | CC1.1 | A1.b | 12.3.1 | ADD Section 2 in version control | ADD Section 2 in version control |
| ARC-003 | Security review before production deployment | GV.RR-02 | SA-3 | CC3.2 | B1.a | 6.5.4 | Security team sign-off | Security team sign-off |
| ARC-004 | Data contract defined before any code (field mapping table) | PR.DS-08 | SA-11 | CC6.8 | B1.a | 6.2.1 | Phase 1 contract table | Phase 1 contract table |
| ARC-005 | Technology placement follows dual-cloud strategy (AWS + Azure) | GV.SC-01 | PL-1 | CC1.1 | A1.b | N/A | Placement decision process | Placement decision process |
| ARC-006 | UK data sovereignty - eu-west-2/uksouth primary regions | GV.OC-02 | AU-6 | CC6.1 | B3.c | N/A | SCP region restriction | Azure Policy (allowed locations) |
| ARC-007 | Exception process with architecture decision in ADD + approval + sunset plan | GV.PO-01 | PM-1 | CC1.1 | A1.b | 12.3.1 | Architecture decision documenting exception | Architecture decision documenting exception |
| ARC-008 | Quarterly threat model review for production systems | ID.RA-04 | RA-5 | CC3.2 | A2.a | 6.5.1 | Scheduled review process | Scheduled review process |
| ARC-009 | 12-factor app methodology for all applications | PR.PS-01 | SA-11 | CC6.8 | B4.a | 6.2.1 | Architecture review | Architecture review |
| ARC-010 | Cost anomaly alerts (80%/100%/120% budget thresholds) | GV.OC-04 | CP-2 | CC6.8 | A1.c | N/A | AWS Budgets + Cost Anomaly Detection | Azure Cost Management alerts |

---
