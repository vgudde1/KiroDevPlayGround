# Security Governance Standards

**Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Security Team

---

## Overview

This document defines security governance requirements for all solutions. It covers roles, responsibilities, risk management, shared responsibility, and compliance obligations. These are non-negotiable unless explicitly approved by the CISO.

---

## Security Roles & Responsibilities

### RACI Matrix

| Activity | CISO | Security Architect | Solution Architect | Tech Lead | Developer |
|---|---|---|---|---|---|
| Security policy approval | A | R | C | I | I |
| Threat model review | I | A/R | R | C | C |
| Security architecture decisions | A | R | C | I | I |
| Vulnerability remediation | I | C | C | A | R |
| Incident response | A | R | C | R | C |
| Access reviews (quarterly) | A | R | C | R | I |
| Compliance evidence collection | A | R | C | R | C |
| Security exception approval | A | R | C | I | I |
| Penetration test coordination | A | R | C | I | I |
| Security training completion | A | C | I | R | R |

**Key:** R = Responsible, A = Accountable, C = Consulted, I = Informed

### Mandatory Roles Per Project

Every project must have:
- ✅ Named Security Architect (can be shared across projects)
- ✅ Named Technical Lead accountable for vulnerability remediation
- ✅ Named incident response contact
- ✅ Documented escalation path to CISO

---

## Cloud Shared Responsibility Model

### AWS Shared Responsibility

**What AWS Manages:**
- Physical infrastructure security
- Hypervisor and host OS patching
- Managed service infrastructure (Lambda runtime, RDS engine, DynamoDB)
- Network infrastructure (regions, AZs, edge locations)

**What We Manage:**
- ✅ IAM policies and access control
- ✅ Security group and NACL configuration
- ✅ Data encryption configuration (at rest and in transit)
- ✅ Application code security
- ✅ Operating system patching (EC2, ECS on EC2)
- ✅ Network configuration (VPC, subnets, routing)
- ✅ Logging and monitoring configuration
- ✅ Incident detection and response
- ✅ Backup and disaster recovery configuration

### Azure Shared Responsibility

**What Microsoft Manages:**
- Physical infrastructure security
- Host OS and hypervisor patching
- Managed service infrastructure (Azure Functions runtime, Azure SQL engine, Cosmos DB)
- Network infrastructure (regions, availability zones, edge PoPs)

**What We Manage:**
- ✅ Entra ID and Azure RBAC configuration
- ✅ NSG and Azure Firewall rules
- ✅ Data encryption configuration (Key Vault keys, TLS enforcement)
- ✅ Application code security
- ✅ Operating system patching (VMs, AKS node pools)
- ✅ Network configuration (VNets, subnets, Private Endpoints)
- ✅ Logging and monitoring configuration (diagnostic settings, Log Analytics)
- ✅ Incident detection and response
- ✅ Backup and disaster recovery configuration

### Serverless Shared Responsibility (Both Clouds)

Serverless-first architecture (Lambda/Functions, Fargate/Container Apps, DynamoDB/Cosmos DB) reduces our responsibility surface. When using serverless:
- Cloud provider manages: OS patching, runtime patching, scaling, availability
- We manage: Application code, access policies, data encryption, logging

**This is a key reason for the serverless-first mandate in technical-steering-standards.md.**

---

## Risk Management

### Risk Assessment Requirements

- ✅ STRIDE threat model for every new solution (per design-phase-automation.md)
- ✅ DREAD risk scoring for identified threats
- ✅ Annual risk review for all production systems
- ✅ Risk register maintained per project (GitHub Issues with `risk` label)
- ✅ Risk appetite documented per data classification level

### Risk Appetite by Data Classification

| Classification | Risk Appetite | Approval for Residual Risk |
|---|---|---|
| Secret | Zero tolerance — all identified risks must be mitigated | CISO |
| Customer Sensitive | Zero tolerance — all identified risks must be mitigated | CISO |
| Commercially Sensitive | Low — critical and high risks must be mitigated | Security Architect |
| Unclassified | Moderate — critical risks must be mitigated | Solution Architect |
| Public | Standard — follow security baseline | Tech Lead |

### Risk Register Requirements

Each risk entry must include:
- ✅ Description and affected assets
- ✅ Likelihood (1–5) and impact (1–5) scores
- ✅ Risk owner
- ✅ Mitigation plan with target date
- ✅ Residual risk after mitigation
- ✅ Review date

---

## Asset Classification

### Data Classification Levels

| Level | Definition | Examples | Encryption | Access |
|---|---|---|---|---|
| Secret | Severe harm if disclosed | Credentials, encryption keys, authentication tokens, system secrets | KMS CMK / Key Vault HSM, envelope encryption | Named individuals, MFA required |
| Customer Sensitive | Harm to individuals if disclosed; GDPR obligations | PII, PHI, payment card data, customer contact details | KMS CMK / Key Vault HSM | Role-based, GDPR controls, data subject access capability |
| Commercially Sensitive | Significant commercial harm if disclosed | Procurement docs, pricing strategies, share-price-impacting data, internal APIs, architecture docs, cost data | KMS CMK / Key Vault | Role-based, team-scoped, NDA-bound |
| Unclassified | Minor harm if disclosed | Process docs, meeting notes, non-sensitive configs | AWS-managed / Microsoft-managed keys | All employees |
| Public | No harm if disclosed | Marketing content, public APIs, open-source code | Optional | Unrestricted |

### Tagging Requirements

All AWS and Azure resources must include:
- ✅ `DataClassification` tag (secret, customer-sensitive, commercially-sensitive, unclassified, public)
- ✅ `Owner` tag (team or individual)
- ✅ `Project` tag

Resources tagged `secret` or `customer-sensitive` must:
- ✅ Reside in dedicated accounts/subscriptions or isolated VPCs/VNets
- ✅ Use customer-managed keys (KMS CMK / Key Vault)
- ✅ Have audit logging enabled (CloudTrail data events / Key Vault diagnostics)
- ✅ Have access logging enabled

---

## Compliance Requirements

### Applicable Standards

| Standard | Scope | Owner | Evidence Location |
|---|---|---|---|
| GDPR | All systems processing EU/UK personal data | DPO / Security Team | AWS Audit Manager |
| SOC 2 Type II | All production systems | Security Team | AWS Audit Manager |
| NIST 800-53 rev5 | Security & privacy controls baseline | CISO | Control assessment report |
| NCSC CAF v4 | Cyber resilience for essential services and CNI | CISO | CAF self-assessment / NCSC review |
| Cyber Essentials Plus | All internet-facing systems | Security Team | Annual assessment |
| NIST CSF | Risk management framework | Security Team | Control mapping document |

### Compliance Automation

**AWS:**
- ✅ AWS Config conformance packs for CIS Benchmarks
- ✅ AWS Security Hub for continuous compliance scoring
- ✅ AWS Audit Manager for evidence collection
- ✅ Automated compliance reports (monthly)

**Azure:**
- ✅ Azure Policy assignments for CIS Azure Foundations Benchmark + Azure Security Benchmark
- ✅ Defender for Cloud Secure Score for continuous compliance scoring
- ✅ Azure Compliance Manager for evidence collection and assessment tracking
- ✅ Automated compliance reports (monthly) via Defender for Cloud regulatory compliance dashboard

**Prohibited:**
- ❌ Manual compliance evidence collection for automatable controls
- ❌ Point-in-time compliance checks as sole assurance (must be continuous)

---

## Security Training

### Requirements

| Role | Training | Frequency | Tracking |
|---|---|---|---|
| All developers | OWASP Top 10, secure coding basics | Annual | LMS completion record |
| Tech Leads | Threat modelling, security architecture | Annual | LMS completion record |
| Security Architects | AWS security speciality, incident response | Annual | Certification record |
| New joiners | Security onboarding (policies, tools, escalation) | Within 30 days | Onboarding checklist |

---

## Exception Process

### Requesting a Security Exception

1. **Document the exception:**
   - Security standard being violated
   - Business justification
   - Risk assessment (likelihood × impact)
   - Compensating controls
   - Expiry date (maximum 12 months)

2. **Approval required:**
   - Low risk: Security Architect
   - Medium risk: CISO
   - High/Critical risk: CISO + Technical Director

3. **Track in register:**
   - All exceptions logged with expiry dates
   - Quarterly review of active exceptions
   - Expired exceptions must be renewed or remediated

---

## Review & Updates

### Review Schedule

- **Quarterly:** Risk register review, exception review, access reviews
- **Bi-annually:** Policy review, compliance posture review
- **Annually:** Full governance framework refresh, training curriculum update

### Update Process

1. Propose change (GitHub issue with `security-governance` label)
2. Security team review
3. CISO approval
4. Communicate to all teams
5. Update training materials

---

## Related Documents

- `~/.kiro/settings/technical-steering-standards.md`
- `~/.kiro/settings/security-monitoring-standards.md`
- `~/.kiro/settings/incident-response-standards.md`
- `~/.kiro/settings/vulnerability-management-standards.md`
- `~/.kiro/settings/data-protection-standards.md`
- `~/.kiro/settings/design-phase-automation.md`

---

**Document Version:** 1.0  
**Last Updated:** May 1, 2026  
**Owner:** Security Team  
**Next Review:** August 2026
