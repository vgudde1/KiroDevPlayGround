# Data Protection Standards

**Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Security Team

---

## Overview

This document defines data protection requirements covering classification, encryption, key management, DLP, sensitive data discovery, account separation, and data lifecycle. All systems handling data must comply. These standards supplement the encryption and secrets requirements in technical-steering-standards.md.

---

## Data Classification Process

### Classification Levels

| Level | Definition | Examples |
|---|---|---|
| Secret | Severe harm if disclosed; highest regulatory obligations | Credentials, encryption keys, authentication tokens, system secrets |
| Customer Sensitive | Harm to individuals if disclosed; GDPR/privacy obligations | PII, PHI, payment card data, customer contact details, data subject records |
| Commercially Sensitive | Significant commercial harm if disclosed | Procurement documents, pricing strategies, share-price-impacting data, M&A information, cost models, internal APIs, architecture documents |
| Unclassified | Minor harm if disclosed; general internal information | Process documentation, meeting notes, non-sensitive configuration, internal comms |
| Public | No harm if disclosed | Marketing content, public API documentation, open-source code |

### Classification Responsibilities

- ✅ Data owner classifies data at creation time
- ✅ Classification recorded in the Data Model Document (per design-phase-automation.md)
- ✅ Classification reviewed when data usage changes
- ✅ Default classification is **Commercially Sensitive** if not explicitly classified

### Tagging & Labelling

- ✅ All resources storing data must have `DataClassification` tag (AWS and Azure)
- ✅ Valid tag values: `secret`, `customer-sensitive`, `commercially-sensitive`, `unclassified`, `public`
- ✅ All database tables/collections must document classification per field in the Data Model Document
- ✅ PII fields explicitly marked in data models (Customer Sensitive)
- ✅ AWS Config rule / Azure Policy to detect untagged data stores

**Prohibited:**
- ❌ Storing Secret or Customer Sensitive data in resources tagged below their level
- ❌ Mixing classification levels in the same data store without field-level controls

---

## Encryption

### At Rest

| Classification | Encryption Requirement | AWS Key Type | Azure Key Type |
|---|---|---|---|
| Secret | ✅ Mandatory | Customer-managed KMS key (CMK) with key policy | Customer-managed key in Key Vault (HSM-backed) |
| Customer Sensitive | ✅ Mandatory | Customer-managed KMS key (CMK) with key policy | Customer-managed key in Key Vault (HSM-backed) |
| Commercially Sensitive | ✅ Mandatory | Customer-managed KMS key (CMK) | Customer-managed key in Key Vault |
| Unclassified | ✅ Mandatory | AWS-managed key | Microsoft-managed key |
| Public | ✅ Mandatory | AWS-managed key | Microsoft-managed key |

### In Transit

- ✅ TLS 1.3 (minimum TLS 1.2 for legacy integrations)
- ✅ Certificate pinning for service-to-service calls where feasible
- ✅ HTTPS enforced for all endpoints (no HTTP)
- ✅ S3 bucket policies must deny non-SSL requests (`aws:SecureTransport`)
- ✅ Azure Storage accounts must enforce HTTPS-only (`supportsHttpsTrafficOnly`)

### In Use (conditional — Customer Sensitive and Secret data)

- ✅ Consider Azure Confidential Computing (DCsv3/DCdsv3 VMs, confidential containers) or AWS Nitro Enclaves for processing highly sensitive data where threat model identifies memory-based attacks
- ✅ Implement secure coding practices to prevent memory dumps containing sensitive data
- ✅ Clear sensitive data from memory immediately after use (zero buffers, use `SecureString` / `memset_s` equivalents)
- ✅ Do not cache decrypted secrets longer than necessary — retrieve from Key Vault / Secrets Manager per-request or with short TTL
- ✅ Use HSM-backed keys (Key Vault Premium / CloudHSM) for cryptographic operations on Secret-classified data

### Key Management Lifecycle

| Activity | AWS | Azure |
|---|---|---|
| Key creation | ✅ IaC-managed (Terraform) | ✅ IaC-managed (Terraform) |
| Key rotation | ✅ Automatic annual rotation | ✅ Automatic rotation (Key Vault rotation policy) |
| Key access | ✅ Key policy restricts to specific IAM roles | ✅ Key Vault RBAC restricts to specific identities |
| Key deletion | ✅ 30-day waiting period, Security Architect approval | ✅ Purge protection enabled (7–90 day retention), Security Architect approval |
| Key audit | ✅ CloudTrail data events for KMS | ✅ Key Vault diagnostic logs to Log Analytics |
| Cross-account/subscription access | ✅ Explicit key policy grants, documented in ADD | ✅ Explicit RBAC grants, documented in ADD |

**Prohibited (both clouds):**
- ❌ Importing key material (use cloud-generated keys)
- ❌ Disabling key rotation
- ❌ Granting `kms:*` / overly broad Key Vault permissions to any principal
- ❌ Key Vaults without purge protection (Azure)

### Post-Quantum Cryptography (PQC) Readiness

**Context:** NIST finalised ML-KEM (key encapsulation) and ML-DSA (digital signatures) in 2024. NSA CNSA 2.0 mandates PQC adoption by 2030 for national security systems. The "Harvest Now, Decrypt Later" (HNDL) threat means data encrypted today with classical algorithms may be decrypted by future quantum computers — data with long confidentiality requirements is at risk now.

#### Cryptographic Agility Requirements

- ✅ New services must not hardcode cryptographic algorithms — use abstraction layers or cloud-managed crypto (KMS, Key Vault, ACM, App Gateway) that allow algorithm changes without code modification
- ✅ TLS termination must use cloud-managed services (ALB, CloudFront, API Gateway, Azure Front Door, App Gateway) — these will adopt PQC transparently
- ✅ Application-layer encryption must use cloud KMS APIs (AWS KMS Encrypt/Decrypt, Azure Key Vault Encrypt/Decrypt) — not direct algorithm calls in application code
- ✅ Where direct cryptographic operations are unavoidable, use library abstractions that support algorithm substitution (e.g., AWS Encryption SDK, Azure SDK cryptography clients)

#### HNDL Risk Assessment

| Data Classification | Confidentiality Requirement | HNDL Risk | Action Required |
|---|---|---|---|
| Secret | Indefinite | 🔴 Critical | Prioritise for PQC migration; assess hybrid encryption now |
| Customer Sensitive | 6+ years (GDPR retention + litigation hold) | 🟠 High | Plan PQC migration; monitor cloud provider PQC availability |
| Commercially Sensitive | 2–5 years | 🟡 Medium | Standard migration timeline; adopt PQC when cloud-native support is GA |
| Unclassified / Public | N/A | 🟢 Low | No urgency; adopt via cloud-managed key upgrades |

#### Cryptographic Inventory

- ✅ Design phase must document all cryptographic dependencies in the ADD (Section 5: Security):
  - Key exchange mechanisms (TLS cipher suites, VPN, API mutual TLS)
  - Encryption at rest (KMS key types, algorithms)
  - Digital signatures (code signing, JWT signing, certificate chains)
  - Hashing (password storage, integrity verification)
- ✅ Each cryptographic dependency must note whether it is cloud-managed (auto-upgradeable) or application-managed (requires code change)

#### PQC Migration Milestones

| Milestone | Target Date | Scope |
|---|---|---|
| Cryptographic inventory for all production systems | Q4 2026 | All systems handling Secret or Customer Sensitive data |
| Hybrid key exchange (classical + PQC) for new services | When cloud provider GA | New services with Secret/Customer Sensitive data in transit |
| PQC-only key exchange for new services | 2030 | Aligned with CNSA 2.0 timeline |
| Legacy system migration complete | 2033 | All production systems |

#### Cloud Provider PQC Status (review quarterly)

| Capability | AWS | Azure |
|---|---|---|
| KMS at-rest encryption | Cloud-managed (algorithm upgrade transparent) | Cloud-managed (algorithm upgrade transparent) |
| TLS to service endpoints | ML-KEM hybrid supported (KMS, S3, others) | PQC TLS in preview |
| ACM/App Gateway certificates | Monitor for PQC certificate support | Monitor for PQC certificate support |
| VPN / Direct Connect / ExpressRoute | Monitor for PQC key exchange | Monitor for PQC key exchange |

#### Prohibited

- ❌ Hardcoding specific cipher suites or algorithms in application code (use cloud-managed or library abstractions)
- ❌ Implementing custom cryptographic primitives
- ❌ Ignoring HNDL risk for Secret or Customer Sensitive data with >5 year confidentiality requirements
- ❌ Deploying new VPN/mTLS without documenting PQC migration path

---

## Sensitive Data Discovery

### Amazon Macie (AWS)

- ✅ Enabled in all accounts with S3 buckets
- ✅ Automated sensitive data discovery jobs (weekly)
- ✅ Custom data identifiers for organisation-specific patterns (employee IDs, project codes)
- ✅ Findings forwarded to Security Hub → MS Sentinel
- ✅ Macie findings triaged within 48 hours

### Microsoft Purview Information Protection (Azure)

- ✅ Enabled for all subscriptions with Storage Accounts
- ✅ Sensitivity labels applied to Azure Storage, SQL, and Cosmos DB
- ✅ Auto-labelling policies for known PII patterns
- ✅ Findings forwarded to Defender for Cloud → MS Sentinel
- ✅ Purview findings triaged within 48 hours

### Application-Level Discovery

- ✅ PII fields identified in Data Model Document at design time
- ✅ Log sanitisation: no PII in application logs (mask or hash)
- ✅ API responses must not leak internal identifiers or metadata beyond what the consumer needs

---

## Account / Subscription Separation

### By Data Classification

| Classification | AWS Strategy | Azure Strategy |
|---|---|---|
| Secret | ✅ Dedicated AWS account(s) | ✅ Dedicated subscription or isolated resource group with Private Endpoints |
| Customer Sensitive | ✅ Dedicated AWS account(s) or isolated VPC | ✅ Dedicated resource group with Private Endpoints, GDPR controls |
| Commercially Sensitive | ✅ Separate from public-facing accounts | ✅ Separate resource group; can share subscription with other commercially sensitive workloads |
| Unclassified/Public | ✅ Standard workload accounts | ✅ Standard workload subscriptions |

### Cross-Account / Cross-Subscription Access

- ✅ AWS: Cross-account access via IAM roles (not users or access keys)
- ✅ Azure: Cross-subscription access via Azure RBAC and Managed Identities
- ✅ Documented in architecture design and approved by Security Architect
- ✅ Least privilege: scope to specific resources, not account/subscription-wide
- ✅ Audit logging: CloudTrail logs role assumptions / Activity Log tracks RBAC changes

**Prohibited:**
- ❌ Copying Secret or Customer Sensitive data to lower-classification accounts/subscriptions
- ❌ Cross-account/subscription access without documented justification

---

## Data Loss Prevention (DLP)

### Zscaler DLP

- ✅ DLP policies enabled in Zscaler ZIA for all outbound traffic
- ✅ Detect and block: PII, payment card data, credentials, source code to unauthorised destinations
- ✅ DLP incidents forwarded to MS Sentinel
- ✅ DLP policy violations reviewed within 24 hours

### AWS-Native DLP

- ✅ S3 bucket policies prevent public access (account-level `BlockPublicAccess`)
- ✅ VPC endpoints for S3 and DynamoDB (prevent data traversing public internet)
- ✅ CloudWatch Logs metric filters for sensitive data patterns
- ✅ EventBridge rules to auto-remediate public S3 buckets

### Azure-Native DLP

- ✅ Storage account public access disabled (account-level `allowBlobPublicAccess: false`)
- ✅ Private Endpoints for Storage, SQL, Cosmos DB (prevent data traversing public internet)
- ✅ Azure Policy to enforce private-only access on storage accounts
- ✅ Defender for Storage to detect anomalous access patterns

### Application-Level DLP

- ✅ API rate limiting to prevent bulk data extraction
- ✅ Pagination limits on list endpoints
- ✅ Audit logging for bulk data access (downloads, exports)
- ✅ Data export requires authorisation check

---

## Backup & Recovery Encryption

- ✅ All backups encrypted with the same (or higher) key as the source data
- ✅ AWS: AWS Backup vault lock enabled for Secret and Customer Sensitive data (WORM)
- ✅ Azure: Azure Backup with immutable vaults for Secret and Customer Sensitive data (WORM)
- ✅ Backup encryption verified via AWS Config rule / Azure Policy
- ✅ Cross-region backup copies encrypted with destination-region key
- ✅ Backup restoration tested quarterly (per incident-response-standards.md)

**Prohibited:**
- ❌ Unencrypted backups
- ❌ Backups stored in lower-classification accounts/subscriptions

---

## Data Lifecycle

### Retention

| Data Type | Retention | Disposal Method |
|---|---|---|
| Application data | Per project requirements (documented in Data Model) | Soft delete → hard delete after retention period |
| Audit logs (CloudTrail) | 3 years | S3 lifecycle to Glacier → delete |
| Security logs | 1 year | S3 lifecycle to Glacier → delete |
| Application logs | 90 days (prod), 30 days (dev) | CloudWatch retention policy |
| Backups | Per project RTO/RPO requirements | AWS Backup lifecycle policy |
| PII (GDPR) | Only as long as necessary for stated purpose | Automated deletion or anonymisation |

### Data Deletion

- ✅ Soft delete with retention period before hard delete
- ✅ GDPR right-to-erasure requests processed within 30 days
- ✅ Deletion verified (confirm data removed from all stores, backups, caches)
- ✅ Deletion logged for audit trail

### S3 / Azure Blob Storage Lifecycle Policies

- ✅ All S3 buckets / Azure Storage Accounts must have lifecycle policies
- ✅ AWS: Transition to S3 Intelligent-Tiering or Glacier based on access patterns
- ✅ Azure: Transition to Cool or Archive tier based on access patterns
- ✅ Expire objects after retention period
- ✅ Delete incomplete multipart uploads after 7 days (AWS)
- ✅ Enable Azure Blob soft delete for accidental deletion protection

---

## Cross-Border Data Transfers

- ✅ AWS: All data resides in `eu-west-2` (London) by default
- ✅ Azure: All data resides in `uksouth` (London) by default
- ✅ Per technology-placement-steering-standards.md location requirements
- ✅ Cross-border transfers require Data Transfer Impact Assessment (DTIA)
- ✅ DTIA approved by DPO before implementation
- ✅ Standard Contractual Clauses (SCCs) for transfers outside UK adequacy countries
- ✅ Document transfer mechanism in architecture design

**Prohibited:**
- ❌ Storing UK personal data outside UK/EEA without DTIA approval
- ❌ Using AWS regions / Azure regions outside approved list without Security Architect approval

---

## Exception Process

Exceptions to data protection standards require Security Architect approval (Commercially Sensitive/Unclassified) or CISO approval (Secret/Customer Sensitive). Document:
- Data classification and affected systems
- Standard being deviated from
- Compensating controls
- Maximum exception duration (90 days)

---

## Review & Updates

- **Quarterly:** Macie findings review, DLP policy tuning
- **Bi-annually:** Classification scheme review, key management audit
- **Annually:** Full data protection standards refresh

---

## Related Documents

- `~/.kiro/settings/technical-steering-standards.md` (encryption, secrets)
- `~/.kiro/settings/security-governance-standards.md` (classification levels, compliance)
- `~/.kiro/settings/security-monitoring-standards.md` (Zscaler DLP, Sentinel)
- `~/.kiro/settings/technology-placement-steering-standards.md` (data residency)
- `~/.kiro/settings/design-phase-automation.md` (Data Model Document)

---

**Document Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Security Team  
**Next Review:** August 2026  
**Changes:** v1.3 — Added Data in Use subsection (confidential computing, memory handling, HSM-backed keys). v1.2 — Added Post-Quantum Cryptography (PQC) readiness section: cryptographic agility requirements, HNDL risk assessment, cryptographic inventory, PQC migration milestones, cloud provider PQC status. v1.1 — Aligned to corporate data protection standards.
