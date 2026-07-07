# AWS CAF Secure by Design — Gap Analysis Report

**Date:** 1 May 2026
**Prepared for:** CISO
**Scope:** BookOfGuidance steering files vs. AWS CAF Security Perspective (9 capabilities) + AWS/SANS Secure by Design whitepaper (Sep 2024) + Well-Architected Security Pillar design principles
**Classification:** Internal

---

## Executive Summary

The BookOfGuidance now provides comprehensive security steering for cloud-native development on AWS, covering both technical implementation and security governance. Following the addition of 7 new steering files and updates to the core technical standards (v1.1), coverage has improved significantly across all CAF Security Perspective capabilities and Secure by Design areas. The framework now addresses security governance, incident response, vulnerability management, security monitoring (MS Sentinel, Zscaler, BeyondTrust), data protection, AI/ML security, and secure CI/CD pipelines (GitHub Actions).

**Remaining gaps** are primarily organisational — requiring people, process, and cultural investment rather than additional steering documentation. Key areas still needing attention include: security champions programme, third-party audit preparation, privacy impact assessments, threat intelligence operationalisation, and red teaming.

**Overall compliance rating: ~75% coverage** of the combined CAF Security Perspective + SbD requirements (up from ~40%).

### Classification Legend

Each gap and recommendation is classified by type to help prioritise what can be built into the design/build/test/operate automation pipeline versus what requires organisational change:

| Icon | Type | Meaning |
|---|---|---|
| 🔧 | Automatable | Can be enforced via Kiro steering files, IaC templates, CI/CD pipeline gates, runtime monitoring, or design automation |
| 🏢 | Organisational | Requires people, process, governance, or cultural change outside the pipeline |
| 🔧🏢 | Both | Has an automatable component but also needs organisational backing |
| ✅ | Closed | Addressed by new or updated steering files |

### Coverage Heat Map

| CAF Security Capability | Previous | Current | Rating |
|---|---|---|---|
| Security Governance | 🔴 ~15% | 🟡 ~65% | ⬆️ +50% |
| Security Assurance | 🔴 ~20% | 🟡 ~55% | ⬆️ +35% |
| Identity & Access Management | 🟡 ~60% | 🟢 ~85% | ⬆️ +25% |
| Threat Detection | 🟡 ~45% | 🟢 ~85% | ⬆️ +40% |
| Vulnerability Management | 🔴 ~25% | 🟢 ~80% | ⬆️ +55% |
| Infrastructure Protection | 🟢 ~70% | 🟢 ~90% | ⬆️ +20% |
| Data Protection | 🟡 ~55% | 🟢 ~85% | ⬆️ +30% |
| Application Security | 🟡 ~50% | 🟢 ~80% | ⬆️ +30% |
| Incident Response | 🔴 ~15% | 🟢 ~75% | ⬆️ +60% |

| SbD Enhancement Area | Previous | Current | Rating |
|---|---|---|---|
| SbD in SDLC | 🟡 ~45% | 🟢 ~75% | ⬆️ +30% |
| Automation of Security | 🟡 ~50% | 🟢 ~85% | ⬆️ +35% |
| Defence-in-Depth | 🟡 ~55% | 🟢 ~85% | ⬆️ +30% |
| AI/ML Security | 🔴 ~10% | 🟢 ~75% | ⬆️ +65% |
| Threat Modelling in Design | 🟢 ~75% | 🟢 ~80% | ⬆️ +5% |
| Compliance Simplification | 🔴 ~20% | 🟢 ~75% | ⬆️ +55% |
| Culture of Security | 🔴 ~10% | 🟡 ~30% | ⬆️ +20% |

---

## Methodology

### Sources Assessed

**BookOfGuidance files analysed:**
1. `README.md` — Repository overview and usage instructions
2. `project-rules.md` — Hard-won rules from real project issues (Cognito, CORS, Terraform, Lambda, DynamoDB, React, Playwright, AgentCore, LLM, process)
3. `technical-steering-standards.md` — Core technical standards (12-factor, serverless-first, languages, databases, auth, IaC, CI/CD, secrets, observability, cost, security) — **updated v1.1: mandatory security services, Zero Trust, PAM, machine identity**
4. `technology-placement-steering-standards.md` — Workload placement decision framework (SaaS-first, dual cloud, data gravity, sovereignty, governance)
5. `architecture-documentation-standards.md` — ADD structure (11 mandatory sections)
6. `full-stack-build-order-standards.md` — Mandatory build sequence with data contract first
7. `design-phase-automation.md` — Automated design deliverables (ADD with architecture decisions, STRIDE/DREAD, C4, deployment guides, observability, operations & recovery)
8. `security-governance-standards.md` — **NEW:** Security roles (RACI), shared responsibility model, risk management, asset classification, compliance register, security training
9. `incident-response-standards.md` — **NEW:** Severity classification, IR team structure, 5-phase response procedures, communication templates, forensics, tabletop exercises, IR metrics
10. `vulnerability-management-standards.md` — **NEW:** Remediation SLAs, scanning requirements (SAST/SCA/DAST/IaC/container/runtime/secrets), patch management, supply chain security (SBOM), pen testing
11. `security-monitoring-standards.md` — **NEW:** Mandatory AWS security services, MS Sentinel SIEM architecture, Zscaler ZIA/ZPA, BeyondTrust PAM, alerting/escalation, automated response
12. `data-protection-standards.md` — **NEW:** Classification process, encryption by level, KMS lifecycle, Macie, account separation, DLP (Zscaler + AWS), backup encryption, data lifecycle, cross-border transfers
13. `ai-ml-security-standards.md` — **NEW:** AI threat model, LLM input/output controls, Bedrock Guardrails, agentic system security, RAG security, AI governance, responsible AI
14. `secure-pipeline-standards.md` — **NEW:** Security gate model, GitHub Actions hardening, OIDC auth, environment protection, artifact integrity, SBOM, CODEOWNERS, dependency management

**AWS frameworks assessed:**
- AWS CAF Security Perspective (9 capabilities) — Dec 2023
- AWS/SANS "Building Security from the Ground Up with Secure by Design" whitepaper — Sep 2024
- AWS Well-Architected Framework Security Pillar design principles
- AWS Prescriptive Guidance: Recommended security controls for CAF capabilities
- AWS Prescriptive Guidance: Accelerating security maturity (Crawl, Walk, Run)

### Assessment Approach

Each CAF capability and SbD principle was evaluated against the BookOfGuidance for:
- **Explicit coverage** — Is the topic directly addressed with actionable guidance?
- **Implicit coverage** — Is the topic partially addressed as a side-effect of other guidance?
- **Gap** — Is the topic absent or insufficiently addressed?

---

## Detailed Gap Analysis by CAF Security Capability

### 1. Security Governance 🟡 ~65% Coverage (was 🔴 ~15%)

**CAF requires:** Security roles, responsibilities, accountabilities, policies, processes, and procedures. Asset inventory. Risk assessments. Compliance requirements identification. Security resource allocation. Shared responsibility model understanding.

**What BookOfGuidance covers:**
- ✅ Exception process with approval levels (Technical Lead → Solution Architect → Technical Director)
- ✅ Decision-making authority levels in design-phase-automation.md (Technical, Security, Cost, Strategic)
- ✅ Review and approval process for architecture documents
- ✅ **NEW:** RACI matrix for security activities (security-governance-standards.md)
- ✅ **NEW:** Mandatory security roles per project (Security Architect, Tech Lead, IR contact)
- ✅ **NEW:** AWS shared responsibility model guidance with serverless-specific coverage
- ✅ **NEW:** Risk management framework with risk appetite by data classification
- ✅ **NEW:** Asset classification scheme with tagging requirements and AWS Config enforcement
- ✅ **NEW:** Compliance register (GDPR, SOC 2, NIST 800-53 rev5, NCSC CAF v4, Cyber Essentials Plus, NIST CSF)
- ✅ **NEW:** Compliance automation requirements (Config conformance packs, Security Hub, Audit Manager)
- ✅ **NEW:** Security training requirements by role with frequency
- ✅ **NEW:** Security exception process with maximum 12-month duration

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No security budget/resource allocation guidance | 🟡 High | 🏢 Organisational | Cost management covers infrastructure but not security tooling investment. Requires finance/leadership decisions. |
| Security roles defined but not yet staffed | 🟡 Medium | 🏢 Organisational | RACI matrix exists in steering file but requires organisational adoption and named individuals. |

---

### 2. Security Assurance 🟡 ~55% Coverage (was 🔴 ~20%)

**CAF requires:** Comprehensive control framework. Demonstrable security and privacy controls. Continuous monitoring and evaluation of control effectiveness. Audit readiness. Compliance certifications.

**What BookOfGuidance covers:**
- ✅ Design validation workflow (GitHub Actions) that checks design against steering standards
- ✅ STRIDE/DREAD threat modelling as mandatory design deliverables
- ✅ Security review checkpoint before production (mentioned in technical-steering-standards.md)
- ✅ Penetration testing requirement (annual)
- ✅ **NEW:** Continuous compliance monitoring via AWS Config, Security Hub, Audit Manager (security-monitoring-standards.md)
- ✅ **NEW:** Automated evidence collection via Config, CloudTrail, Audit Manager (security-monitoring-standards.md)
- ✅ **NEW:** Security metrics and KPIs defined — MTTD, MTTR, vulnerability age, patch compliance, Security Hub score (incident-response-standards.md, vulnerability-management-standards.md, security-monitoring-standards.md)
- ✅ **NEW:** Pen testing schedule — automated DAST per deploy, external annual, cloud config bi-annual (vulnerability-management-standards.md)
- ✅ **NEW:** Compliance register with applicable standards (security-governance-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No control framework mapping | ✅ Closed | 🔧🏢 Both | **RESOLVED:** `docs/compliance/control-standard-mapping.csv` maps 168 controls to NIST CSF 2.0, NIST 800-53 rev5, SOC 2, CIS Benchmarks, and NCSC CAF v4 with AWS/Azure implementation and evidence columns. Import into AWS Audit Manager or Azure Compliance Manager for automated evidence collection. |
| No third-party audit preparation | 🟡 High | 🏢 Organisational | SOC 2/NIST 800-53 rev5 mentioned but no preparation guidance. Requires organisational process and external engagement. |
| No privacy impact assessment process | 🟡 High | 🏢 Organisational | GDPR mentioned but no DPIA template or process. Requires human judgement per project. |

---

### 3. Identity & Access Management 🟢 ~85% Coverage (was 🟡 ~60%)

**CAF requires:** Centralised identity provider. Least privilege. MFA. Temporary credentials. ABAC. Separation of duties. Continuous validation of policies. Machine identity management.

**What BookOfGuidance covers:**
- ✅ OAuth 2.0 / OIDC as authentication standard
- ✅ Provider hierarchy (Cognito, Auth0, Okta, Azure Entra ID)
- ✅ MFA for admin users
- ✅ RBAC as authorisation standard with ABAC for complex requirements
- ✅ Least privilege principle stated
- ✅ Prohibition of custom auth systems, basic auth, API keys for user auth
- ✅ Detailed Cognito integration rules (project-rules.md)
- ✅ Password policies (12+ characters, complexity)
- ✅ Session management (timeout, refresh tokens)
- ✅ **NEW:** Machine identity management — IAM roles per function/task, no access keys, OIDC for GitHub Actions, IAM Access Analyzer (technical-steering-standards.md v1.1)
- ✅ **NEW:** Privileged access management via BeyondTrust — JIT access, session recording, credential checkout with approval, break-glass procedures (security-monitoring-standards.md)
- ✅ **NEW:** Zero Trust guidance — VPC endpoints, identity-based policies, no implicit trust between services (technical-steering-standards.md v1.1)
- ✅ **NEW:** Entra ID sign-in and audit logs forwarded to MS Sentinel (security-monitoring-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No identity federation architecture | 🟡 Medium | 🔧🏢 Both | Providers listed and Entra ID integrated with Sentinel, but no detailed architecture for centralised identity across dual-cloud (AWS + Azure). |
| No access review/recertification process | 🟡 Medium | 🏢 Organisational | Quarterly access reviews mentioned in governance but no detailed recertification process or tooling. |
| MFA only required for admin users | 🟡 Medium | 🔧 Automatable | CAF recommends MFA more broadly; current guidance limits to admin. BeyondTrust enforces MFA for privileged access. |

---

### 4. Threat Detection 🟢 ~85% Coverage (was 🟡 ~45%)

**CAF requires:** Threat intelligence. Ubiquitous monitoring. Correlation of events across sources. Deception technology. Security operations centre (SOC) capabilities.

**What BookOfGuidance covers:**
- ✅ CloudWatch Logs with structured JSON logging
- ✅ Correlation IDs for request tracing
- ✅ AWS X-Ray / OpenTelemetry for distributed tracing
- ✅ Alerting requirements (critical errors, performance degradation, cost anomalies)
- ✅ On-call rotation (PagerDuty, Opsgenie)
- ✅ VPC Flow Logs enabled
- ✅ Observability summary as mandatory design deliverable
- ✅ **NEW:** Mandatory GuardDuty in all regions with all protection types — S3, EKS, Lambda, RDS, Malware, Runtime Monitoring, ECS Runtime (security-monitoring-standards.md)
- ✅ **NEW:** Mandatory Security Hub with CIS Benchmarks and AWS Foundational Security (security-monitoring-standards.md)
- ✅ **NEW:** Mandatory CloudTrail — organisation trail, all regions, management + data events (security-monitoring-standards.md, technical-steering-standards.md v1.1)
- ✅ **NEW:** MS Sentinel as central SIEM with analytics rules for credential compromise, privilege escalation, data exfiltration, lateral movement, malware/C2, config drift, privileged access anomalies (security-monitoring-standards.md)
- ✅ **NEW:** Security event correlation across AWS, Zscaler, BeyondTrust, Entra ID, and GitHub via Sentinel (security-monitoring-standards.md)
- ✅ **NEW:** Zscaler ZIA for DNS/web threat detection, URL filtering, malware blocking (security-monitoring-standards.md)
- ✅ **NEW:** Alert routing by severity to PagerDuty with defined escalation paths (security-monitoring-standards.md)
- ✅ **NEW:** Automated response via EventBridge rules (public S3 remediation, open SG remediation, root login alerts) (security-monitoring-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No threat intelligence programme | 🟡 Medium | 🏢 Organisational | Sentinel analytics rules detect known patterns but no formal threat intelligence feed subscription or operationalisation process. |
| No deception technology guidance | 🟢 Low | 🏢 Organisational | Advanced capability; reasonable to defer. |

---

### 5. Vulnerability Management 🟢 ~80% Coverage (was 🔴 ~25%)

**CAF requires:** Continuous vulnerability scanning. Endpoint agents. Prioritised remediation. Red teaming. Penetration testing. Patch management.

**What BookOfGuidance covers:**
- ✅ Security scanning in CI/CD (SAST, dependency scanning) — mentioned in pipeline requirements
- ✅ Container image vulnerability scanning — mentioned in container standards
- ✅ Penetration testing (annual)
- ✅ Lambda dependency packaging rules (project-rules.md)
- ✅ **NEW:** Vulnerability management programme with remediation SLAs by CVSS severity — critical: 24h, high: 7d, medium: 30d, low: 90d (vulnerability-management-standards.md)
- ✅ **NEW:** Comprehensive scanning: SAST (CodeQL), SCA (Dependabot/Trivy), DAST (OWASP ZAP), IaC (Checkov/tfsec), container (ECR/Inspector), runtime (Inspector), secrets (gitleaks/push protection) (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** Patch management process — Lambda runtimes, container rebuilds, EC2 via Systems Manager, dependency updates via Dependabot (vulnerability-management-standards.md)
- ✅ **NEW:** Supply chain security — SBOM generation (CycloneDX), pinned GitHub Actions SHAs, lock files, dependency provenance (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** SLA escalation automation — notifications at 50%/75%/100% of SLA, production deployment blocked at breach (vulnerability-management-standards.md)
- ✅ **NEW:** Pen testing schedule — automated DAST per deploy, external annual (CREST), internal annual, cloud config bi-annual (Prowler/ScoutSuite) (vulnerability-management-standards.md)
- ✅ **NEW:** Metrics and reporting — mean time to remediate, SLA compliance, open critical/high count, SBOM coverage, patch compliance (vulnerability-management-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No red team / purple team guidance | 🟡 Medium | 🏢 Organisational | Annual pen testing and automated DAST now covered, but no continuous adversarial testing programme. Requires specialist teams. |
| No bug bounty or responsible disclosure | 🟢 Low | 🏢 Organisational | No external vulnerability reporting channel. Requires programme setup and triage process. |

---

### 6. Infrastructure Protection 🟢 ~90% Coverage (was 🟢 ~70%)

**CAF requires:** Defence-in-depth. Network layers. Security groups, NACLs, firewalls. Zero Trust. VPC endpoints. WAF. Hardened images. Edge security.

**What BookOfGuidance covers:**
- ✅ VPC with private subnets for application/database tiers
- ✅ Public subnets only for load balancers
- ✅ Security groups (least privilege)
- ✅ Network ACLs
- ✅ VPC Flow Logs
- ✅ AWS WAF for public APIs
- ✅ Serverless-first (reduces infrastructure attack surface)
- ✅ Container hardening (non-root, distroless/minimal base images, multi-stage builds)
- ✅ S3 + CloudFront for frontend deployment
- ✅ API Gateway for public APIs
- ✅ Detailed CORS and API Gateway security rules (project-rules.md)
- ✅ **NEW:** Zero Trust architecture — VPC endpoints for all AWS services, identity-based policies, no implicit trust between services (technical-steering-standards.md v1.1)
- ✅ **NEW:** Zscaler ZIA/ZPA for web proxy and private access security (security-monitoring-standards.md)
- ✅ **NEW:** Automated remediation for public S3 buckets and open security groups (security-monitoring-standards.md)
- ✅ **NEW:** Container image scanning and base image freshness checks (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** ECR image tag immutability and image signing (secure-pipeline-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No AWS Network Firewall guidance | 🟡 Medium | 🔧 Automatable | Zscaler covers web/proxy layer but no guidance on AWS Network Firewall for VPC-level inspection. |
| No DDoS protection guidance | 🟡 Medium | 🔧 Automatable | AWS Shield not mentioned. Consider for public-facing resources. |
| No edge/hybrid security guidance | 🟢 Low | 🔧🏢 Both | Edge sites mentioned in placement standards but no security standards for them. |

---

### 7. Data Protection 🟢 ~85% Coverage (was 🟡 ~55%)

**CAF requires:** Data classification. Encryption at rest and in transit. Sensitive data in separate accounts. Automated discovery of sensitive data. Data lifecycle management. Key management.

**What BookOfGuidance covers:**
- ✅ Encryption at rest (all data stores)
- ✅ Encryption in transit (TLS 1.3)
- ✅ Customer-managed keys (AWS KMS) for sensitive data
- ✅ Data classification levels (public, internal, confidential, restricted)
- ✅ Data retention policies required
- ✅ Secure data deletion
- ✅ Secrets in AWS Secrets Manager with 90-day rotation
- ✅ No secrets in code/env vars/version control
- ✅ PII handling mentioned in ADD security section
- ✅ Data model document with privacy classification as design deliverable
- ✅ **NEW:** Data classification process with tagging requirements and AWS Config enforcement (data-protection-standards.md)
- ✅ **NEW:** Encryption requirements by classification level — CMK for restricted/confidential, AWS-managed for internal/public (data-protection-standards.md)
- ✅ **NEW:** KMS key management lifecycle — IaC-managed creation, automatic annual rotation, key policy restrictions, deletion waiting period (data-protection-standards.md)
- ✅ **NEW:** Amazon Macie for automated sensitive data discovery with custom identifiers (data-protection-standards.md)
- ✅ **NEW:** Account separation by data classification — dedicated accounts for restricted data (data-protection-standards.md)
- ✅ **NEW:** DLP via Zscaler ZIA (outbound traffic), AWS-native (S3 BlockPublicAccess, VPC endpoints), and application-level (rate limiting, audit logging) (data-protection-standards.md)
- ✅ **NEW:** Backup encryption verification via AWS Config rules, vault lock for restricted data (data-protection-standards.md)
- ✅ **NEW:** Data lifecycle management — retention by type, S3 lifecycle policies, GDPR right-to-erasure within 30 days (data-protection-standards.md)
- ✅ **NEW:** Cross-border data transfer requirements with DTIA and SCCs (data-protection-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No cross-border data transfer impact assessments completed | 🟡 Medium | 🏢 Organisational | Framework and requirements defined but actual DTIAs require legal/compliance review per project. |

---

### 8. Application Security 🟢 ~80% Coverage (was 🟡 ~50%)

**CAF requires:** Security in SDLC. SAST/DAST. Dependency scanning. Automated security testing. Secure coding practices. Code review for security.

**What BookOfGuidance covers:**
- ✅ SAST and dependency scanning in CI/CD pipelines
- ✅ STRIDE/DREAD threat modelling as mandatory design deliverable
- ✅ Security review before production
- ✅ Extensive secure coding rules (project-rules.md) — input validation, auth token handling, CORS, secrets
- ✅ Full-stack build order with security verification gates
- ✅ Design validation automation (GitHub Actions workflow)
- ✅ **NEW:** DAST via OWASP ZAP — baseline scan per deploy, full scan weekly (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** API security testing via Schemathesis for OpenAPI-based APIs (secure-pipeline-standards.md)
- ✅ **NEW:** Secrets scanning — GitHub push protection, gitleaks pre-commit hooks, CI scanning (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** SCA with licence compliance — Dependabot, Trivy, GPL rejection in proprietary code (vulnerability-management-standards.md, secure-pipeline-standards.md)
- ✅ **NEW:** SBOM generation on every release (CycloneDX via Syft) (secure-pipeline-standards.md)
- ✅ **NEW:** Code review security — CODEOWNERS for security-sensitive paths, minimum 1 reviewer, security team review for IAM/KMS/WAF/Dockerfile changes (secure-pipeline-standards.md)
- ✅ **NEW:** Security gates at every pipeline stage — PR, build, staging, production (secure-pipeline-standards.md)
- ✅ **NEW:** Security training requirements by role (security-governance-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| No formal secure coding standards document | 🟡 Medium | 🔧🏢 Both | project-rules.md contains practical rules and pipeline enforces scanning, but no formal OWASP Top 10 mapping document. |
| No security champions programme | 🟡 Medium | 🏢 Organisational | Security training defined but no embedded security champions in development teams. |

---

### 9. Incident Response 🟢 ~75% Coverage (was 🔴 ~15%)

**CAF requires:** Incident response plan. Runbooks. Simulation exercises. Post-incident analysis. Root cause analysis. Stakeholder communication. Cloud-specific IR procedures.

**What BookOfGuidance covers:**
- ✅ Operations & Recovery Guide as mandatory design deliverable (includes incident response procedures, severity classification, post-incident review template)
- ✅ On-call rotation mentioned
- ✅ Alerting and escalation paths required
- ✅ Kill switch requirement for agentic systems (project-rules.md)
- ✅ **NEW:** Organisation-wide IR plan with severity classification (SEV-1 to SEV-4) and response time targets (incident-response-standards.md)
- ✅ **NEW:** IR team structure — Incident Commander, Technical Lead, Communications Lead, Scribe with named roles and backups (incident-response-standards.md)
- ✅ **NEW:** 5-phase response procedures — Detection/Triage, Containment, Eradication, Recovery, Post-Incident Review (incident-response-standards.md)
- ✅ **NEW:** Cloud-specific containment — security group isolation, credential revocation, BeyondTrust session termination, Zscaler IP blocking (incident-response-standards.md)
- ✅ **NEW:** Communication templates — internal escalation, customer notification, ICO/GDPR notification within 72 hours (incident-response-standards.md)
- ✅ **NEW:** Forensics — evidence preservation (EBS snapshots, log export, Sentinel queries, BeyondTrust recordings), chain of custody, S3 Object Lock (incident-response-standards.md)
- ✅ **NEW:** Tabletop exercises — quarterly, rotating scenarios (data breach, ransomware, insider threat, supply chain) (incident-response-standards.md)
- ✅ **NEW:** IR metrics — MTTD, MTTC, MTTR targets by severity, PIR completion rate (incident-response-standards.md)
- ✅ **NEW:** Blameless post-incident review template with 5 Whys root cause analysis (incident-response-standards.md)

**Gaps remaining:**

| Gap | Severity | Type | Detail |
|---|---|---|---|
| IR team not yet staffed with named individuals | 🟡 Medium | 🏢 Organisational | Roles and responsibilities defined but require organisational adoption with named people. |
| No tabletop exercises conducted yet | 🟡 Medium | 🏢 Organisational | Quarterly schedule defined but first exercise not yet completed. |
| No integration with AWS Security Incident Response service | 🟢 Low | 🔧 Automatable | AWS Detective mentioned for investigation but dedicated AWS IR service not yet integrated. |

---

## Secure by Design (SbD) Enhancement Gaps

The AWS/SANS SbD whitepaper (Sep 2024) identifies eight key areas. Assessment against BookOfGuidance:

### SbD 1: Integrating SbD into the SDLC 🟢 ~75% (was 🟡 ~45%)

**Covered:** STRIDE/DREAD in design phase. Security scanning in CI/CD. Security review before production. Build order with verification gates. **NEW:** Security gates at every pipeline stage (PR, build, staging, production). Security training requirements by role. CODEOWNERS for security-sensitive paths. Security acceptance criteria enforceable via pipeline gates.

**Gaps remaining:**
- 🔧 Automatable: No secure design patterns library — create as a Kiro steering file
- 🏢 Organisational: No security champions programme — requires people nomination and training

### SbD 2: Supporting SbD with Automation 🟢 ~85% (was 🟡 ~50%)

**Covered:** GitHub Actions for design validation. CI/CD with SAST/dependency scanning. IaC validation (terraform plan). Automated deployment with rollback. **NEW:** Automated compliance checking via AWS Config conformance packs and Security Hub (security-monitoring-standards.md). IaC security scanning via Checkov and tfsec (secure-pipeline-standards.md). DAST and API security testing in pipelines (secure-pipeline-standards.md). Automated remediation via EventBridge rules (security-monitoring-standards.md). Secrets scanning with push protection (secure-pipeline-standards.md).

**Gaps remaining:**
- 🔧 Automatable: No policy-as-code (OPA, Sentinel, SCPs) — consider adding as pipeline gates and account guardrails for more granular control

### SbD 3: Reinforcing Defence-in-Depth 🟢 ~85% (was 🟡 ~55%)

**Covered:** Network layers (VPC, subnets, SGs, NACLs). WAF. Encryption at rest/transit. Auth at API layer. Container hardening. **NEW:** Zero Trust architecture with VPC endpoints and identity-based policies (technical-steering-standards.md v1.1). Zscaler ZIA/ZPA for web and private access security (security-monitoring-standards.md). Supply chain security with SBOM generation, pinned Actions SHAs, and dependency provenance (secure-pipeline-standards.md, vulnerability-management-standards.md). Container image signing and ECR immutability (secure-pipeline-standards.md).

**Gaps remaining:**
- 🔧 Automatable: No endpoint protection guidance — consider AWS Systems Manager for fleet management

### SbD 4: Applying SbD to AI/ML 🟢 ~75% (was 🔴 ~10%)

**Covered:** Agentic system rules in project-rules.md (kill switch, domain scoping, prompt tuning). Agent Job Specification as design deliverable. **NEW:** AI-specific threat model categories — prompt injection, data leakage, model poisoning, denial of wallet, output manipulation, tool abuse (ai-ml-security-standards.md). LLM input/output controls with Bedrock Guardrails (ai-ml-security-standards.md). System prompt security with version control and review (ai-ml-security-standards.md). Agentic system security — scope boundaries, tool security, loop/cost protection (ai-ml-security-standards.md). RAG security with access controls and source attribution (ai-ml-security-standards.md). Responsible AI principles and AI risk assessment (ai-ml-security-standards.md).

**Gaps remaining:**
- 🏢 Organisational: No AI governance board — requires cross-functional oversight body
- 🏢 Organisational: No responsible AI principles formally endorsed by leadership

### SbD 5: Threat Modelling in Design Phase 🟢 ~80% (was 🟢 ~75%)

**Covered:** STRIDE threat identification mandatory. DREAD risk scoring mandatory. Both required for every new solution. Integration with design review process. Security review checkpoint. **NEW:** AI-specific threat categories added to threat modelling methodology (ai-ml-security-standards.md).

**Gaps remaining:**
- 🔧 Automatable: No attack tree analysis — consider adding template to design-phase-automation deliverables
- 🔧🏢 Both: No threat model update triggers beyond "major architectural changes" — automated drift detection could trigger reviews

### SbD 6: Using SbD to Simplify Compliance 🟡 ~55% (was 🔴 ~20%)

**Covered:** Compliance requirements mentioned (GDPR, SOC 2, NIST 800-53 rev5, HIPAA). Audit logging required. Data retention policies required. **NEW:** Compliance register with applicable standards and owners (security-governance-standards.md). Compliance automation via AWS Config conformance packs, Security Hub, and Audit Manager (security-monitoring-standards.md). Automated evidence collection (security-monitoring-standards.md). Compliance dashboards via Security Hub and Sentinel workbooks (security-monitoring-standards.md).

**Gaps remaining:**
- 🔧🏢 Both: No detailed control-to-requirement mapping — compliance register exists but no line-by-line mapping to NIST CSF / NIST 800-53 rev5 / NCSC CAF v4 controls
- 🏢 Organisational: No regulatory change management process — requires legal/compliance team monitoring

### SbD 7: Planning for Short and Long Term 🟡 ~50% (was 🟡 ~40%)

**Covered:** Quarterly/bi-annual/annual review cycles for standards. Architecture decision process (ADD Section 2) for decision tracking. Exception process with sunset plans. **NEW:** Review schedules defined for all new steering files. Security exception process with maximum 12-month duration and quarterly review (security-governance-standards.md). Technology obsolescence detection via dependency scanning and runtime version checks (vulnerability-management-standards.md).

**Gaps remaining:**
- 🏢 Organisational: No security roadmap or maturity model — requires leadership alignment and strategic planning
- 🏢 Organisational: No security investment planning — requires budget and leadership decisions
- 🔧🏢 Both: No security debt tracking — automated scanning identifies debt; prioritisation is organisational

### SbD 8: Establishing a Culture of Security 🟡 ~30% (was 🔴 ~10%)

**Covered:** Security is embedded in technical standards. **NEW:** Security training requirements by role with annual frequency (security-governance-standards.md). Security onboarding for new joiners within 30 days (security-governance-standards.md). Blameless post-incident review process (incident-response-standards.md). RACI matrix making security responsibilities explicit (security-governance-standards.md).

**Gaps remaining:**
- 🏢 Organisational: No security champions network — requires people nomination and community building
- 🏢 Organisational: No security community of practice — requires facilitation and meeting cadence
- 🏢 Organisational: No security recognition/incentive programme — requires HR/leadership support
- 🏢 Organisational: No executive security reporting — requires governance cadence and stakeholder engagement

---

## Priority Recommendations — Status Update

### Tier 1 — Critical (Address within 30 days)

| # | Recommendation | Type | Status | Addressed By |
|---|---|---|---|---|
| 1 | **Create a Security Governance document** | 🏢 Organisational | ✅ **DONE** | `security-governance-standards.md` — RACI, shared responsibility, risk management, classification, compliance register, training |
| 2 | **Create an Incident Response Plan** | 🏢 Organisational | ✅ **DONE** | `incident-response-standards.md` — severity classification, IR team, 5-phase response, comms templates, forensics, tabletops |
| 3 | **Create a Vulnerability Management Policy** | 🔧🏢 Both | ✅ **DONE** | `vulnerability-management-standards.md` — SLAs, scanning (SAST/SCA/DAST/IaC/container/runtime/secrets), patching, SBOM, pen testing |
| 4 | **Add AWS security service requirements** | 🔧 Automatable | ✅ **DONE** | `technical-steering-standards.md` v1.1 + `security-monitoring-standards.md` — GuardDuty, Security Hub, CloudTrail, Config, Inspector, Macie |

### Tier 2 — High (Address within 90 days)

| # | Recommendation | Type | Status | Addressed By |
|---|---|---|---|---|
| 5 | **Create a Compliance Framework Mapping** | 🔧🏢 Both | 🟡 **PARTIAL** | Compliance register created in `security-governance-standards.md`; detailed control-to-standard mapping still needed |
| 6 | **Add IaC security scanning and secrets scanning** | 🔧 Automatable | ✅ **DONE** | `secure-pipeline-standards.md` — Checkov, tfsec, gitleaks, GitHub push protection |
| 7 | **Create a Data Protection Standards document** | 🔧🏢 Both | ✅ **DONE** | `data-protection-standards.md` — classification, DLP, Macie, account separation, KMS lifecycle, backup encryption |
| 8 | **Add Zero Trust architecture guidance** | 🔧 Automatable | ✅ **DONE** | `technical-steering-standards.md` v1.1 — VPC endpoints, identity-based policies, no implicit trust |
| 9 | **Create an AI/ML Security Standards document** | 🔧🏢 Both | ✅ **DONE** | `ai-ml-security-standards.md` — AI threats, Bedrock Guardrails, agentic security, RAG security, AI governance |
| 10 | **Expand IAM guidance** | 🔧🏢 Both | ✅ **DONE** | `technical-steering-standards.md` v1.1 (machine identity, Zero Trust) + `security-monitoring-standards.md` (BeyondTrust PAM) |

### Tier 3 — Medium (Address within 180 days)

| # | Recommendation | Type | Status | Addressed By |
|---|---|---|---|---|
| 11 | **Establish a Security Champions programme** | 🏢 Organisational | 🔴 **TODO** | Requires organisational adoption — people nomination, training curriculum, community of practice |
| 12 | **Add DAST and API security testing** | 🔧 Automatable | ✅ **DONE** | `secure-pipeline-standards.md` + `vulnerability-management-standards.md` — OWASP ZAP, Schemathesis |
| 13 | **Create a Supply Chain Security policy** | 🔧🏢 Both | ✅ **DONE** | `vulnerability-management-standards.md` + `secure-pipeline-standards.md` — SBOM, pinned SHAs, lock files, provenance |
| 14 | **Define security metrics and KPIs** | 🔧🏢 Both | ✅ **DONE** | Metrics defined across `incident-response-standards.md`, `vulnerability-management-standards.md`, `security-monitoring-standards.md` |
| 15 | **Add security maturity model** | 🏢 Organisational | 🔴 **TODO** | Requires leadership alignment — crawl/walk/run progression, security roadmap |

### Summary: 12 of 15 recommendations completed, 1 partial, 2 remaining.

---

## What BookOfGuidance Does Well

It's important to recognise the strengths of the current approach:

1. **Threat modelling is mandatory** — STRIDE + DREAD for every new solution is ahead of many organisations
2. **Security is embedded in the build process** — The full-stack build order includes security verification gates
3. **Practical, battle-tested rules** — project-rules.md contains real-world security lessons (Cognito, CORS, secrets) that prevent recurring vulnerabilities
4. **Design-phase security review** — Security is a checkpoint before development starts, not an afterthought
5. **Infrastructure-as-code mandate** — No ClickOps policy prevents configuration drift
6. **Secrets management is well-defined** — Clear standards for Secrets Manager, rotation, and prohibited practices
7. **Observability foundation** — Structured logging, tracing, and alerting provide the foundation for security monitoring
8. **Automated design validation** — GitHub Actions workflow that validates designs against standards

---

## Cost Impact Analysis

Implementing these security standards adds incremental cost across three categories: AWS security services (per-account baseline), CI/CD pipeline tooling (per-solution), and SIEM log ingestion. The standards deliberately lean on open-source tools and usage-based AWS services to minimise cost, and the existing serverless-first mandate reduces the security surface area.

### AWS Security Services — Per-Account Baseline

These services are mandated for every AWS account, deployed via IaC as part of the account baseline:

| Service | Pricing Model | Est. Monthly Cost | Notes |
|---|---|---|---|
| CloudTrail (org trail) | Free for management events; $2/100K data events | $0–50 | Data events (S3/Lambda) are the variable. Management events free for first trail. |
| GuardDuty | Per million events analysed | $5–30 | Scales with CloudTrail/VPC Flow Log volume. Small accounts are cheap. |
| Security Hub | $0.0010/finding check/month | $5–30 | CIS + Foundational = ~200 checks × resources. Scales with resource count. |
| AWS Config | $0.003/config item + $0.001/rule eval | $10–50 | Conformance packs add rule evaluations. Scales with resource count. |
| Amazon Inspector | $0.15/EC2, $0.09/Lambda, $0.09/ECR image/month | $5–20 | Serverless-first keeps this low. |
| VPC Flow Logs | CW Logs $0.50/GB or S3 $0.023/GB | $5–50 | Send to S3 to save cost. Volume depends on traffic. |
| Amazon Macie | $1/bucket/month + $1/GB scanned | $10–50 | Weekly discovery jobs. Scales with S3 bucket count and data volume. |
| KMS (CMKs) | $1/key/month + $0.03/10K requests | $5–20 | Per-classification-level keys. Request charges minimal. |
| IAM Access Analyzer | Free | $0 | |
| Audit Manager | $1.25/resource assessment/month | $10–30 | Optional but recommended. Scales with resource count. |

**Estimated per-account baseline: $50–250/month** depending on account size. Serverless accounts sit at the low end.

### CI/CD Pipeline Tooling — Per-Solution

All mandated scanning tools are open source. Cost is GitHub Actions minutes only:

| Tool | Licence Cost | Pipeline Time | Notes |
|---|---|---|---|
| GitHub CodeQL (SAST) | Free (public) / GHAS (private) | ~3–5 min/PR | GHAS ~$49/committer/month if not already licensed |
| Dependabot (SCA) | Free | N/A (runs as GitHub service) | Included in all GitHub plans |
| GitHub secret scanning + push protection | Free (public) / GHAS (private) | N/A | Same GHAS licence as CodeQL |
| Checkov + tfsec (IaC) | Free (open source) | ~2–3 min/PR | |
| Trivy (container/SCA) | Free (open source) | ~1–2 min/build | |
| OWASP ZAP (DAST) | Free (open source) | ~5 min baseline, ~30 min full | Full scan weekly, baseline per deploy |
| Syft (SBOM generation) | Free (open source) | ~1 min/build | |
| gitleaks (secrets) | Free (open source) | ~1 min/PR | |
| Schemathesis (API testing) | Free (open source) | ~3–5 min | Only for OpenAPI-based APIs |

**Security scans add ~10–15 minutes per PR** and ~5 minutes per build. At GitHub Actions pricing ($0.008/min Linux), that's roughly **$5–20/month per active repo**.

**GitHub Advanced Security** is the main variable — $49/committer/month for private repos. Check if your GitHub Enterprise plan already includes it.

### SIEM Log Ingestion — MS Sentinel

Sentinel is already licensed. The incremental cost is AWS log data ingestion:

| Log Source | Estimated Volume | Ingestion Cost |
|---|---|---|
| CloudTrail (management events) | ~1–5 GB/month per account | $2.76/GB (pay-as-you-go) |
| CloudTrail (data events) | ~5–50 GB/month per account | $2.76/GB — use Basic Logs tier ($0.50/GB) for high-volume |
| VPC Flow Logs | ~10–100 GB/month per account | Use Basic Logs tier ($0.50/GB) |
| GuardDuty/Security Hub findings | Minimal (<100 MB) | Negligible |
| WAF Logs | ~1–10 GB/month | $2.76/GB |

**Estimated Sentinel ingestion: $100–500/month** across all accounts. Use commitment tiers and Basic Logs for high-volume sources to reduce cost significantly.

### Third-Party Tooling (Already Licensed)

| Tool | Role in Standards | Incremental Cost |
|---|---|---|
| MS Sentinel | Central SIEM | Log ingestion only (see above) |
| Zscaler ZIA/ZPA | Web proxy, private access | $0 — policy configuration only |
| BeyondTrust | Privileged access management | $0 — configuration for AWS production access |
| PagerDuty/Opsgenie | Alert routing | $0 — webhook integration |

### Total Cost Summary

| Organisation Size | Accounts | Repos | Devs | Est. Monthly Incremental |
|---|---|---|---|---|
| Small | 2 | 5 | 10 | $200–600 |
| Medium | 5 | 15 | 25 | $800–2,500 |
| Large | 20+ | 50+ | 50+ | $3,000–8,000 |

### Cost Optimisation Levers

The standards include several built-in cost controls:

1. **Serverless-first** — fewer EC2 instances means lower Inspector, Config, and patching costs
2. **S3 for log storage** — $0.023/GB vs CloudWatch Logs at $0.50/GB
3. **Sentinel Basic Logs tier** — $0.50/GB for high-volume/low-query data (VPC Flow Logs, CloudTrail data events)
4. **Sentinel commitment tiers** — volume discounts at 100 GB/day+
5. **S3 lifecycle policies** — automatic transition to Glacier for archived logs
6. **Open-source scanning tools** — no licence cost for Checkov, tfsec, ZAP, Trivy, Syft, gitleaks
7. **Usage-based AWS pricing** — security services scale down with fewer resources
8. **Targeted Config recording** — use specific resource types rather than recording everything

### What This Buys You

For context on the return on this investment:

- **Automated vulnerability detection** across code, dependencies, containers, infrastructure, and runtime — reducing manual security review effort
- **Continuous compliance monitoring** — replacing periodic manual audits with automated evidence collection
- **Sub-15-minute threat detection** — via GuardDuty + Sentinel correlation, vs hours/days without SIEM
- **Reduced incident cost** — average cost of a data breach is $4.88M (IBM 2024); early detection and automated containment significantly reduce blast radius
- **Audit readiness** — automated evidence collection via Config, CloudTrail, and Audit Manager reduces SOC 2/NIST 800-53 rev5 preparation effort from weeks to days

---

## Current File Structure

The BookOfGuidance now contains 13 steering files (7 original + 7 new, with 1 updated):

```
.kiro/settings/
├── technical-steering-standards.md              ← UPDATED v1.1 (security services, Zero Trust, PAM, machine identity)
├── technology-placement-steering-standards.md    ← ORIGINAL (no changes needed)
├── architecture-documentation-standards.md       ← ORIGINAL (no changes needed)
├── full-stack-build-order-standards.md           ← ORIGINAL (no changes needed)
├── design-phase-automation.md                    ← ORIGINAL (no changes needed)
├── project-rules.md                              ← ORIGINAL (no changes needed)
├── security-governance-standards.md              ← NEW — Tier 1 ✅
├── incident-response-standards.md                ← NEW — Tier 1 ✅
├── vulnerability-management-standards.md         ← NEW — Tier 1 ✅
├── security-monitoring-standards.md              ← NEW — Tier 1 ✅ (MS Sentinel, Zscaler, BeyondTrust)
├── data-protection-standards.md                  ← NEW — Tier 2 ✅
├── ai-ml-security-standards.md                   ← NEW — Tier 2 ✅
└── secure-pipeline-standards.md                  ← NEW — Tier 2 ✅ (GitHub Actions hardening)
```

### Remaining Items (not steering files)

| Item | Type | Priority |
|---|---|---|
| Compliance framework mapping (NIST CSF / NIST 800-53 rev5 control-level) | Document | 🟡 High |
| Security champions programme | Organisational initiative | 🟡 Medium |
| Security maturity model (crawl/walk/run) | Organisational initiative | 🟡 Medium |

---

## References

- [AWS CAF Security Perspective whitepaper](https://docs.aws.amazon.com/whitepapers/latest/aws-caf-security-perspective/aws-caf-security-perspective.html) (Dec 2023)
- [AWS CAF Overview — Security Perspective](https://docs.aws.amazon.com/whitepapers/latest/overview-aws-cloud-adoption-framework/security-perspective.html)
- [AWS/SANS "Building Security from the Ground Up with Secure by Design"](https://d1.awsstatic.com/partner-network/AWS-SANS-Secure-by-Design-Whitepaper-2024.pdf) (Sep 2024)
- [AWS Well-Architected Security Pillar — Design Principles](https://docs.aws.amazon.com/wellarchitected/latest/framework/sec-design.html)
- [Recommended security controls for implementing AWS CAF security capabilities](https://docs.aws.amazon.com/prescriptive-guidance/latest/security-controls-by-caf-capability/introduction.html) (Nov 2023)
- [Accelerating security maturity in the AWS Cloud](https://docs.aws.amazon.com/prescriptive-guidance/latest/strategy-accelerating-security-maturity/build.html)

---

**Document Version:** 2.0
**Author:** AI-assisted analysis
**Change Log:**
- v1.0 — Initial gap analysis against CAF Security Perspective + SbD whitepaper
- v1.1 — Added classification (🔧 Automatable / 🏢 Organisational / 🔧🏢 Both) to all gaps and recommendations
- v2.0 — Reassessment after creation of 7 new steering files and update to technical-steering-standards.md v1.1. Overall coverage: ~40% → ~75%. 12 of 15 recommendations completed. Remaining gaps are primarily organisational.
**Next Review:** Upon CISO review and prioritisation of remaining organisational items
