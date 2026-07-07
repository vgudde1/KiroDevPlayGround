# Design Phase Automation Standards

**Version:** 2.3  
**Last Updated:** June 5, 2026  
**Owner:** Architecture Team

## Overview

For every new solution, the design phase must produce the following deliverables:
1. Architecture Design Document (ADD) — includes Architecture Decisions (formerly separate ADRs)
2. STRIDE Threat Model (threat identification)
3. DREAD Risk Assessment (threat prioritization)
4. C4 Architecture Diagrams
5. UI/UX Design Document (for user-facing applications)
6. Deployment Prerequisites Guide
7. Deployment Checklist
8. Observability Summary
9. Data Model Document
10. Operations & Recovery Guide
11. Agent Job Specification (for agentic solutions)

This document defines the automated workflow for generating these artifacts with proper steering and governance.

**Security Note:** Both STRIDE and DREAD are required. STRIDE identifies threats systematically, DREAD scores and prioritizes them.

---

## Design Steering Framework

### Decision-Making Authority

**Level 1 - Technical Decisions:**
- Owner: Solution Architect
- Examples: Technology choices, component design
- Approval: Architecture Review Board

**Level 2 - Security Decisions:**
- Owner: Security Architect
- Examples: Authentication, encryption, access control
- Approval: Security Team + CISO

**Level 3 - Cost Decisions:**
- Owner: FinOps Team
- Examples: Reserved instances, service tier selection
- Approval: Finance + Technical Director

**Level 4 - Strategic Decisions:**
- Owner: Technical Director
- Examples: Cloud provider, major platform changes
- Approval: Executive Leadership

### Design Constraints (Non-Negotiable)

**Reference:** `~/.kiro/settings/technical-steering-standards.md`

All new solutions must comply with technical steering standards unless explicitly approved exception is documented in ADD Section 2 (Architecture Decisions).

**Key Standards:**
- Architecture: 12-factor app, serverless-first
- Frontend: React + TypeScript
- Backend: Python/Node.js/Go
- Database: AWS-native (no licensing)
- Authentication: OAuth 2.0 / OIDC
- Infrastructure: Terraform/CloudFormation
- CI/CD: GitHub Actions
- Secrets: AWS Secrets Manager
- Observability: CloudWatch + X-Ray

**Compliance:**
- ✅ STRIDE threat model completed
- ✅ Data residency requirements met
- ✅ Audit logging enabled
- ✅ Retention policies defined
- ✅ Privacy by design

**See full standards:** `~/.kiro/settings/technical-steering-standards.md`

### Open Questions Template

Every design document must include an "Open Questions & Risks" section:

```markdown
## Open Questions & Risks

### Unresolved Technical Questions
1. **Question:** [Description]
   - **Impact:** High/Medium/Low
   - **Owner:** [Name]
   - **Target Resolution:** [Date]
   - **Blocking:** Yes/No

### Known Risks
1. **Risk:** [Description]
   - **Probability:** High/Medium/Low
   - **Impact:** High/Medium/Low
   - **Mitigation:** [Strategy]
   - **Owner:** [Name]

### Assumptions Requiring Validation
1. **Assumption:** [Description]
   - **Validation Method:** [How to verify]
   - **Owner:** [Name]
   - **Deadline:** [Date]

### External Dependencies
1. **Dependency:** [Description]
   - **Provider:** [Team/Vendor]
   - **Status:** Pending/In Progress/Resolved
   - **Risk if Delayed:** [Impact]
```

### Success Criteria

Every design must define measurable success criteria:

```markdown
## Success Criteria

### Performance Targets
- Response time: < 200ms (p95)
- Throughput: > 1000 req/sec
- Availability: 99.9% uptime

### Cost Targets
- Monthly cost: < $5,000 (production)
- Cost per user: < $0.50/month
- Reserved instance utilization: > 80%

### Security Targets
- Zero critical vulnerabilities
- All secrets rotated < 90 days
- MFA enabled for all admin access

### Operational Targets
- Deployment frequency: Daily
- Mean time to recovery: < 1 hour
- Change failure rate: < 5%

### Acceptance Criteria
- [ ] All functional requirements met
- [ ] Performance targets achieved
- [ ] Security review passed
- [ ] Cost within budget
- [ ] Operations team trained
```

---

## Workflow: New Project Design Phase

### Step 1: Project Initiation

When starting a new project:

1. Run `python init-project.py` (or `./init-project.sh` on macOS/Linux) to generate `project-config.yaml`
2. Create `docs/requirements/REQUIREMENTS-{project-name}.md` using the template in `docs/requirements/REQUIREMENTS-TEMPLATE.md`

The requirements document is the **input** to the design phase. It captures:
- Functional requirements (MoSCoW prioritised with acceptance criteria)
- Non-functional requirements (performance, availability, security, scale)
- Constraints (budget, timeline, technology, team)
- Dependencies and out-of-scope items

**Minimum viable input** (if a full requirements doc isn't ready yet):
- Project name
- Brief description (1-2 paragraphs)
- Key requirements (5-10 bullet points)
- Target users
- Expected scale (users, transactions, data volume)
- **Budget constraints** (from `project-config.yaml`)
- **Timeline constraints**
- **Compliance requirements** (from `project-config.yaml`)

### Step 2: Automated Document Generation

The following documents will be automatically generated:

#### 1. Architecture Design Document (ADD)
**Location:** `docs/architecture/ADD-{project-name}.md`

**Sections (per architecture-documentation-standards.md):**
1. Solution Overview
2. Architecture Decisions
3. Architecture
4. Integration
5. Security
6. Cost Analysis
7. Operational Considerations
8. Resilience & High Availability
9. Backup & Disaster Recovery
10. Licensing Requirements
11. Scaling Strategy
12. Team Requirements
13. **Open Questions & Risks** *(NEW)*
14. **Success Criteria** *(NEW)*
15. **Next Steps & Timeline** *(NEW)*
16. **Error Handling Strategy** *(NEW)*
17. **Testing Strategy** *(NEW)*

**Appendices:**
- Appendix A: Standards-Driven Decisions
- Appendix B: Data models
- Appendix C: API endpoints
- Appendix D: Environment variables
- Appendix E: Monitoring queries
- Appendix F: Runbooks

**Section 5 (Security) must include:**
Per `~/.kiro/settings/data-protection-standards.md` and `~/.kiro/settings/security-governance-standards.md`:
- ✅ Data classification level per data store (public/unclassified/commercially sensitive/customer sensitive/secret)
- ✅ Encryption requirements per classification level (cloud-managed key vs CMK)
- ✅ PII fields identified with handling requirements
- ✅ Applicable compliance standards (from compliance register)
- ✅ Mandatory AWS security services for this solution (GuardDuty, Security Hub, Config, CloudTrail, Inspector, Macie — per `~/.kiro/settings/security-monitoring-standards.md`)
- ✅ Any project-specific AWS Config rules or Security Hub custom standards
- ✅ DLP requirements if handling secret/customer sensitive/commercially sensitive data
- ✅ Account placement decision (dedicated account for secret/customer sensitive data vs shared)
- ✅ **Control IDs satisfied** — reference specific control IDs from `docs/compliance/control-standard-mapping.md` (e.g., DAT-001, IAM-003, NET-003) to show which organisational controls this solution implements and which compliance standards they satisfy
- ✅ **NIST SP 800-207 Zero Trust Architecture** — document how each of the 7 ZTA tenets is satisfied (per `~/.kiro/settings/technical-steering-standards.md` Zero Trust section): resource identification, communication security, per-session access, dynamic policy, continuous monitoring, strict auth enforcement, asset state collection

**Section 5 (Security) — PCI DSS 4.0 additions (when `compliance.pci_dss: true` in project-config.yaml):**
- ✅ CDE boundary defined — which components store, process, or transmit cardholder data
- ✅ Data flow diagram showing CHD entry, movement, and exit points
- ✅ Scope reduction strategy documented (tokenisation, truncation, network segmentation)
- ✅ PCI DSS 4.0 requirements mapped to controls (reference PCI DSS 4.0 column in `docs/compliance/control-standard-mapping.csv`)
- ✅ ASV scanning and penetration testing schedule defined
- ✅ PCI-specific incident response procedures (payment brand notification within 24h)

**Section 6 (Cost Analysis) must include a Budget Control Parameters block:**

The ADD Cost Analysis section must output a structured budget block that feeds directly into the budget-control Terraform modules. This ensures the budget agreed during design is automatically enforced in infrastructure.

```markdown
### Budget Control Parameters

| Parameter | Value |
|---|---|
| Monthly Budget Limit | $X,XXX |
| Currency | USD / GBP |
| Alert Recipients | finops@example.com, tech-lead@example.com |
| Cloud Provider | AWS / Azure / Both |
| Budget Scope | Account / Resource Group / Tag-filtered |
| Scope Filter | Project={project-name} |
```

**Terraform consumption:**
- AWS: `monthly_budget_limit` → `modules/budget-control/`
- Azure: `monthly_budget_limit` → `modules/azure-budget-control/`

The budget module **must** be deployed as part of the infrastructure phase (per `full-stack-build-order-standards.md`). Alerts fire at 50%, 80%, 100% (actual) and 120% (forecast).

**Section 16 (Error Handling Strategy) must include:**

A structured error taxonomy covering all layers of the application:

- ✅ HTTP status code mapping table (which codes for which error categories: validation, auth, business rule, conflict, rate limit, internal)
- ✅ Consistent error response JSON schema (code, message, details, correlationId)
- ✅ Per-layer error handling patterns:
  - Gateway level (auth failures, rate limits, malformed requests)
  - Backend level (validation, business rule violations, database errors, unhandled exceptions)
  - Frontend level (auth expiry, forbidden, validation display, network/timeout)
- ✅ Retry and idempotency strategy (which operations are idempotent, max retries, backoff approach, what NOT to retry)
- ✅ Circuit breaker patterns (if applicable — for external service dependencies)
- ✅ Correlation ID propagation (how request IDs flow through the stack for tracing)

**Section 17 (Testing Strategy) must include:**

- ✅ **Correctness properties** — formal statements of system invariants (e.g., "For any valid input X, the system SHALL produce output Y if and only if condition Z holds"). Minimum one property per core business rule.
- ✅ **Property-based testing approach** — library choice (e.g., Hypothesis for Python, fast-check for TypeScript), minimum iteration count (≥100), custom generators for domain types
- ✅ **Edge case coverage** — explicit enumeration of boundary values, empty/null inputs, maximum cardinality, division-by-zero guards, Unicode handling, and concurrent access scenarios to target via property generators
- ✅ **Test pyramid split** — unit (property-based + example-based), integration (API + database access patterns), E2E (critical user journeys)
- ✅ **What property-based tests cover vs example-based** — pure validation functions and business calculations suit properties; integration flows and UI rendering suit example-based tests

**ADD Section 2: Architecture Decisions**

Architecture Decisions are now part of the ADD (Section 2), not a separate deliverable. This section sits immediately after Solution Overview so reviewers see the key decisions early.

**Format:** One decision record per major decision that required genuine evaluation of alternatives. Do NOT create individual records for choices mandated by steering standards — those go in Appendix A.

**Template for each decision:**
```markdown
### ADR-XXX: [Decision Title]

#### Problem Statement
[Why this decision is needed — what conflict or trade-off exists]

#### Decision
[What was decided]

#### Alternatives Considered

| Option | Pros | Cons | Why Rejected |
|--------|------|------|--------------|
| Option 1 | ... | ... | ... |
| Option 2 (Chosen) | ... | ... | — |

#### Consequences
- [Benefits, trade-offs, risks, future considerations]
```

**Key Decisions to Document** (where genuine alternatives exist):
- Database selection (when multiple valid options)
- Authentication/authorization approach (when standard doesn't fully prescribe)
- Deployment strategy (VPC vs no-VPC, single-region vs multi-region)
- Scaling approach (provisioned vs on-demand, reserved vs spot)
- Cost optimization strategies
- Security trade-offs (where compliance and practicality conflict)
- Deviations from steering standards (mandatory per `technical-steering-standards.md`)

**Appendix A: Standards-Driven Decisions (required)**

Every ADD must end with an Appendix A table listing technology choices mandated by steering standards. These do not require individual decision records but must be documented for traceability:

```markdown
## Appendix A: Standards-Driven Decisions

The following technology choices are mandated by steering standards and do not require individual decision records.

| Area | Choice | Governing Standard | Rationale |
|------|--------|-------------------|-----------|
| Frontend framework | React + TypeScript | technical-steering-standards §Frontend | Mandated |
| IaC tool | Terraform | technical-steering-standards §IaC | Mandated |
| ... | ... | ... | ... |
```

This appendix:
- Provides ARB visibility of all technology choices in one place
- Prevents decision record bloat for non-decisions
- Creates a traceable link between each choice and its governing standard
- Makes future migration assessment easier (which choices are mandated vs elected)

#### 2. Threat Models (STRIDE + DREAD - Both Required)

**STRIDE for Threat Identification**
**Location:** `docs/security/STRIDE-{project-name}.md`

**STRIDE Categories (all required):**
- Spoofing
- Tampering
- Repudiation
- Information Disclosure
- Denial of Service
- Elevation of Privilege

**Harvest Now, Decrypt Later (HNDL) Threat Category (required for Secret/Customer Sensitive data):**
Per `~/.kiro/settings/data-protection-standards.md`, solutions handling data with long confidentiality requirements must assess:
- HNDL (Harvest Now, Decrypt Later) — adversary captures encrypted data in transit or at rest today, stores it, and decrypts it when cryptographically-relevant quantum computers become available

**HNDL assessment must document:**
- Data classification and confidentiality lifespan (how long must this data remain secret?)
- Cryptographic mechanisms in use (cloud-managed vs application-managed)
- Whether hybrid (classical + PQC) key exchange is available and enabled
- Migration path to PQC for any application-managed cryptography

**AI/ML Threat Categories (required for agentic solutions):**
Per `~/.kiro/settings/ai-ml-security-standards.md`, solutions using LLMs or autonomous agents must also assess:
- Prompt Injection — attacker manipulates LLM behaviour via crafted input
- Data Leakage — model reveals training data, system prompts, or internal context
- Model Poisoning — compromised training/fine-tuning data alters model behaviour
- Denial of Wallet — attacker triggers excessive API calls to inflate costs
- Output Manipulation — model produces harmful, biased, or misleading content
- Tool Abuse — agent misuses tools beyond intended scope

**DREAD for Risk Scoring**
**Location:** `docs/security/DREAD-{project-name}.md`

**DREAD Categories (all required):**
- Damage potential (1-10 scale)
- Reproducibility (1-10 scale)
- Exploitability (1-10 scale)
- Affected users (1-10 scale)
- Discoverability (1-10 scale)

**Workflow:**
1. Use STRIDE to identify all threats systematically
2. For each critical threat, calculate DREAD score
3. Prioritize mitigation efforts based on DREAD scores
4. Document both analyses

**Required Sections (in both documents):**
- Executive Summary
- System Overview
- Threat Analysis by Category
- Threat Summary Matrix
- Critical Threats with DREAD scores
- Security Controls Summary
- Security Testing Plan
- Incident Response Plan
- Compliance Considerations

**Integration:**
- STRIDE.md identifies threats
- DREAD.md scores and prioritizes them
- Cross-reference threats between documents

#### 3. C4 Architecture Diagrams
**Location:** `docs/architecture/diagrams/`

**Diagrams:**
- Level 1: System Context (`c4-context.puml` / `c4-context.md`)
- Level 2: Container Diagram (`c4-container.puml` / `c4-container.md`)
- Level 3: Component Diagrams (`c4-component-{container}.puml` / `c4-component-{container}.md`)
- Deployment Diagram (`c4-deployment.puml` / `c4-deployment.md`)

**Formats:**
- PlantUML (`.puml`) — text-based, version controllable
- Mermaid (`.md`) — renders natively in GitHub, GitLab, and most markdown viewers

#### 4. UI/UX Design Document
**Location:** `docs/UI-UX-DESIGN.md`

**Applicability:** Required for user-facing applications (web, mobile, desktop)

**Sections:**
- User Research (personas, needs, field conditions)
- Design Principles (core principles, visual language)
- Information Architecture (app structure, navigation)
- Screen Designs (detailed layouts with wireframes)
- User Flows (primary and alternative flows)
- Component Library (reusable UI components)
- Accessibility (WCAG compliance, screen reader support)
- Responsive Design (screen sizes, orientations)
- Offline Experience (if applicable)
- Error Handling (error types, messages, recovery)
- Animation & Transitions (micro-interactions)
- Implementation Notes (priorities, design tokens, testing)

**Design Principles:**
- User-centered design
- Accessibility-first (WCAG 2.1 AA minimum)
- Mobile-first (if mobile app)
- Consistent with brand guidelines
- Performance-optimized
- Context-aware (consider user environment)

**Deliverables:**
- Wireframes (low-fidelity)
- High-fidelity mockups
- Interactive prototype (optional)
- Design tokens (colors, typography, spacing)
- Component specifications
- User testing plan

**Skip if:** Backend-only services, APIs without UI, CLI tools

#### 5. Deployment Prerequisites Guide
**Location:** `docs/DEPLOYMENT-PREREQUISITES.md`

**Sections:**
- Prerequisites checklist (access, tools, knowledge)
- Step-by-step setup instructions:
  - External service configuration (Entra ID, Auth0, etc.)
  - AWS account setup
  - Secrets management
  - Environment variables
  - CI/CD setup (GitHub Actions)
  - Initial deployment
  - Post-deployment configuration
  - Verification steps
- Troubleshooting guide
- Maintenance tasks
- Rollback procedures

#### 6. Deployment Checklist
**Location:** `docs/DEPLOYMENT-CHECKLIST.md`

**Checklists:**
- Pre-deployment tasks
- Deployment steps
- Verification steps
- Production deployment
- Rollback procedure
- Maintenance schedule

#### 7. Observability Summary
**Location:** `docs/OBSERVABILITY-SUMMARY.md`

**Purpose:** Provide support teams, on-call engineers, and developers with a single reference for monitoring, fault-finding, and operational support.

**Sections:**
- Service Overview (components, dependencies, data flows)
- Key Metrics & KPIs (latency, error rates, throughput, saturation)
- Dashboards (links/names, what each dashboard shows)
- Alerting Rules (thresholds, severity, escalation paths)
- Log Sources (locations, formats, retention, key log queries)
- Tracing (distributed trace configuration, how to trace a request end-to-end)
- Health Checks (endpoints, expected responses, frequency)
- Common Failure Modes (symptoms, likely causes, resolution steps)
- Runbook References (links to operational runbooks)
- On-Call Handover Notes (known issues, recent changes, areas of concern)

#### 8. Data Model Document
**Location:** `docs/architecture/DATA-MODEL-{project-name}.md`

**Purpose:** Define the data structures, relationships, storage decisions, and data lifecycle for the solution.

**Sections:**
- Data Model Overview (high-level entity relationship summary)
- Entity Definitions (each entity with attributes, types, constraints)
- Relationships (cardinality, foreign keys, references)
- Storage Strategy (database choices, partitioning, indexing)
- Data Lifecycle (creation, retention, archival, deletion)
- Access Patterns (key queries, read/write ratios, hot paths)
- Data Validation Rules (constraints, business rules)
- Migration & Seeding (initial data, schema migration approach)
- Privacy & Classification (PII fields, data classification levels, encryption at rest/in transit)

#### 9. Operations & Recovery Guide
**Location:** `docs/OPERATIONS-RECOVERY-GUIDE.md`

**Purpose:** Provide operations teams with practical, step-by-step procedures for day-to-day operations, backup verification, and recovery scenarios.

**Sections:**
- Backup Strategy (what's backed up, frequency, retention, storage locations)
- Recovery Procedures (step-by-step restore for each component/service)
- Common Operational Tasks (scaling, restarts, cache clearing, secret rotation)
- Disaster Recovery Runbook (full environment recovery, failover procedures)
- Data Restoration (database restore, S3 recovery, point-in-time)
- Incident Response Procedures (severity classification, escalation, comms)
- Post-Incident Review Template
- Maintenance Windows (scheduled tasks, patching, certificate renewal)

**Alignment with organisation IR plan:**
Per `~/.kiro/settings/incident-response-standards.md`, project-level IR procedures must:
- ✅ Use the same severity levels (SEV-1 to SEV-4) and response times
- ✅ Reference the org IR team structure (Incident Commander, Technical Lead, Communications Lead)
- ✅ Include project-specific containment actions (which resources to isolate, which credentials to revoke)
- ✅ Document forensic evidence sources for this solution (which logs, which S3 buckets, which CloudTrail events)
- ✅ Reference the org communication templates for stakeholder/customer/regulator notification

#### 10. Agent Job Specification
**Location:** `docs/AGENT-JOB-SPEC.md`

**Applicability:** Required for agentic solutions (AI agents, autonomous workflows, copilots)

**Purpose:** Describe the agent's role as if it were a human position — a pseudo job specification that helps stakeholders understand the agent's responsibilities, capabilities, and limitations by comparing it to the equivalent human role.

**Sections:**
- Job Title (agent role described as a human position, e.g., "Certificate Monitoring & Compliance Analyst (Autonomous Agent)")
- Department (which team the agent belongs to)
- Reports To (who oversees the agent, who holds the kill switch)
- Purpose (what the agent does, described as a human job purpose)
- Key Responsibilities (numbered responsibilities: discovery, validation, risk assessment, reporting, escalation, self-monitoring)
- Required Skills (table comparing human skills to agent implementation, e.g., "CISSP" → "Python ssl/socket modules")
- Working Hours (table comparing human schedule to agent schedule — shifts vs. 24/7, holidays vs. none)
- Performance Metrics (table with targets and measurement methods)
- Tools Provided (table mapping each tool to its human equivalent, e.g., "CertInspector" → "OpenSSL CLI")
- Autonomy Level (table defining what the agent decides autonomously vs. what requires human control, with constraints)
- Escalation Procedures (table: scenario → agent action → human action required)
- Comparison to Human Role (what the agent does better, what a human does better, recommended operating model)

**Security Controls (required):**
Per `~/.kiro/settings/ai-ml-security-standards.md`, the Agent Job Specification must also include:
- ✅ Bedrock Guardrails configuration (content filters, denied topics, PII filters)
- ✅ Input/output filtering rules (what the agent accepts, what it returns)
- ✅ Kill switch location and authority (SSM Parameter Store key, who can activate)
- ✅ Tool access restrictions (which tools, what permissions, what's prohibited)
- ✅ Loop/cost protection limits (max iterations, max token budget, max cost per session)
- ✅ Data access scope (which data stores, which classification levels, read-only vs read-write)

**Skip if:** Solution has no agentic or autonomous components

### Step 3: Review and Approval

> **Reviewers and approvers are defined in `project-config.yaml` → `approvals` section.**
> Update that file when people or groups change — all documents and workflows reference it.

**Review Process:**
1. **Architecture Review** (`approvals.architecture.group`)
   - Technical soundness
   - Alignment with standards
   - Scalability and resilience
   - **Decision rationale (ADD Section 2)**

2. **Security Review** (`approvals.security.group`)
   - STRIDE threat model completeness
   - **AI threat categories included (if agentic solution)**
   - **HNDL assessment included (if Secret/Customer Sensitive data)**
   - Security controls adequacy
   - Compliance requirements
   - **Critical threats addressed**
   - **Data classification per data store verified**
   - **Encryption requirements per classification level confirmed**
   - **Mandatory security services listed in ADD**
   - **IR procedures aligned with org IR plan**
   - **NIST 800-207 ZTA tenets addressed (all 7 tenets documented with evidence)**
   - **PCI DSS 4.0 CDE scoping and controls verified (if compliance.pci_dss: true)**

3. **Cost Review** (`approvals.finops.group`)
   - Budget alignment
   - Cost optimization opportunities
   - Reserved instance strategy
   - **Cost targets achievable**

4. **UX Review** (`approvals.product.owner`) - *If user-facing application*
   - User needs addressed
   - Accessibility compliance (WCAG 2.1 AA)
   - Design consistency
   - Usability in target environment
   - **User testing plan defined**

5. **Operations Review** (Operations Team)
   - Operational feasibility
   - Monitoring and alerting
   - Runbook completeness
   - **Team readiness**

6. **Final Approval** (`approvals.leadership.technical_director`)
   - Strategic alignment
   - Risk acceptance
   - Resource allocation
   - **Go/no-go decision**

**Review Checkpoints:**
- Day 2: Initial architecture review
- Day 3: Security, cost, and UX review
- Day 4: Operations review + feedback incorporation
- Day 5: Final approval

**Timeline:**
- Document generation: 1-2 hours (AI-assisted)
- Review cycle: 3-5 business days
- Revisions: 1-2 days

### Step 4: Go/No-Go Decision

**Go Criteria:**
- ✅ All reviews passed
- ✅ Critical threats mitigated
- ✅ Cost within budget
- ✅ Team assigned and trained
- ✅ Timeline realistic
- ✅ Dependencies resolved

**No-Go Triggers:**
- ❌ Unresolved critical security issues
- ❌ Cost exceeds budget by >20%
- ❌ Key dependencies blocked
- ❌ Insufficient team capacity
- ❌ Regulatory compliance gaps

---

## Invocation Command

To generate all design phase documents, use:

**Option A — From requirements document (preferred):**
```
"Create design phase documents for [PROJECT_NAME] using docs/requirements/REQUIREMENTS-[project-name].md and project-config.yaml"
```

Kiro reads the requirements document and project config to generate all deliverables. Budget, compliance, and contacts come from `project-config.yaml`.

**Option B — Inline (for quick starts):**
```
"Create design phase documents for [PROJECT_NAME]:
- Description: [BRIEF_DESCRIPTION]
- Requirements: [KEY_REQUIREMENTS]
- Scale: [EXPECTED_SCALE]
- Budget: [MONTHLY_BUDGET]
- Timeline: [TARGET_LAUNCH_DATE]
- Compliance: [REQUIREMENTS]"
```

**Example:**
```
"Create design phase documents for Customer Portal:
- Description: Self-service portal for customers to view orders and invoices
- Requirements: 
  * User authentication (OAuth 2.0)
  * Order history view
  * Invoice download (PDF)
  * Support ticket creation
  * Mobile responsive
- Scale: 10,000 users, 50,000 requests/day
- Budget: $3,000/month
- Timeline: 8 weeks to production
- Compliance: GDPR, SOC 2"
```

---

## Document Templates

### Template Variables

All templates use these standard variables:
- `{PROJECT_NAME}` - Project name
- `{DESCRIPTION}` - Brief description
- `{DATE}` - Current date
- `{VERSION}` - Document version (default: 1.0)
- `{AUTHOR}` - Author name
- `{ENVIRONMENT}` - Target environment (dev/staging/prod)
- `{BUDGET}` - Monthly budget constraint
- `{TIMELINE}` - Target launch date
- `{COMPLIANCE}` - Compliance requirements

### Steering Standards Applied

**Reference:** `~/.kiro/settings/technical-steering-standards.md`  
**Reference:** `docs/compliance/control-standard-mapping.md` (control-to-standard mapping for compliance traceability)

All generated documents automatically incorporate technical steering standards. Key standards include:
- ✅ 12-factor app principles
- ✅ Serverless/containerized architecture  
- ✅ React + TypeScript for frontends
- ✅ OAuth 2.0 authentication
- ✅ OpenAPI specifications
- ✅ AWS-native databases (no licensing)
- ✅ GitHub Actions CI/CD
- ✅ Blue/green or canary deployments
- ✅ Secrets in AWS Secrets Manager
- ✅ CloudWatch + X-Ray observability
- ✅ Resource tagging for cost tracking

**For complete standards, see:** `~/.kiro/settings/technical-steering-standards.md`

---

## Output Structure

After generation, your project will have:

```
{project-name}/
├── docs/
│   ├── requirements/
│   │   └── REQUIREMENTS-{project-name}.md        ← input to design phase
│   ├── UI-UX-DESIGN.md                          ← (if user-facing)
│   ├── DEPLOYMENT-PREREQUISITES.md
│   ├── DEPLOYMENT-CHECKLIST.md
│   ├── OBSERVABILITY-SUMMARY.md
│   ├── OPERATIONS-RECOVERY-GUIDE.md
│   ├── AGENT-JOB-SPEC.md                         ← (if agentic)
│   ├── architecture/
│   │   ├── ADD-{project-name}.md
│   │   ├── DATA-MODEL-{project-name}.md
│   │   └── diagrams/
│   │       ├── c4-context.puml
│   │       ├── c4-context.md
│   │       ├── c4-container.puml
│   │       ├── c4-container.md
│   │       ├── c4-component-frontend.puml
│   │       ├── c4-component-frontend.md
│   │       ├── c4-component-backend.puml
│   │       ├── c4-component-backend.md
│   │       ├── c4-deployment.puml
│   │       └── c4-deployment.md
│   └── security/
│       └── STRIDE-{project-name}.md
├── api/
│   └── openapi.yaml
├── project-config.yaml
└── README.md
```

---

## Customization

### Optional Sections

You can request additional sections:
- **Performance Testing Plan** - Load testing strategy
- **Migration Plan** - For replacing existing systems
- **Training Plan** - User and admin training
- **Runbooks** - Operational procedures
- **API Documentation** - Detailed endpoint docs
- **Proof of Concept Plan** - Validation approach

### Technology Overrides

To use different technologies than defaults:
- Specify frontend framework (if not React)
- Specify backend language (if not Python/Node.js)
- Specify database (if not DynamoDB)
- Specify cloud provider (if not AWS)

**Example:**
```
"Create design phase documents for Analytics Dashboard:
- Frontend: Vue.js (instead of React)
- Backend: Go (instead of Python)
- Database: PostgreSQL (instead of DynamoDB)
- Cloud: AWS (standard)"
```

---

## Quality Checklist

Before finalizing documents, verify:

**Architecture Design Document:**
- [ ] All 17 sections completed (including Architecture Decisions and new steering sections)
- [ ] Architecture Decisions (Section 2): all major decisions documented with alternatives and consequences
- [ ] Appendix A: Standards-Driven Decisions table included
- [ ] Cost estimates provided (3 scenarios)
- [ ] **Budget Control Parameters block included in Cost Analysis**
- [ ] RTO/RPO defined
- [ ] Team requirements specified
- [ ] Diagrams included
- [ ] Aligned with steering standards
- [ ] **Open questions documented**
- [ ] **Success criteria defined**
- [ ] **Next steps with timeline**
- [ ] **Data classification documented per data store**
- [ ] **Encryption requirements specified per classification level**
- [ ] **Mandatory security services listed**
- [ ] **IR procedures aligned with org IR plan**
- [ ] **Control IDs from control-standard-mapping.md referenced**
- [ ] **NIST 800-207 ZTA tenets documented with implementation evidence**
- [ ] **Error handling strategy with HTTP status mapping and per-layer patterns**
- [ ] **Testing strategy with correctness properties and edge case coverage**

**STRIDE Threat Model:**
- [ ] All components analyzed
- [ ] Threats categorized by STRIDE
- [ ] **AI/ML threat categories included (if agentic solution)**
- [ ] **HNDL assessment included (if Secret/Customer Sensitive data)**
- [ ] Risk ratings assigned
- [ ] Mitigations documented
- [ ] Critical threats have action plans
- [ ] Incident response plan included

**C4 Diagrams:**
- [ ] Context diagram shows system boundary
- [ ] Container diagram shows all components
- [ ] Component diagrams for complex containers
- [ ] Deployment diagram shows infrastructure
- [ ] Diagrams use standard notation
- [ ] Legends included
- [ ] Both PlantUML (.puml) and Mermaid (.md) versions provided

**UI/UX Design Document:** *(If user-facing application)*
- [ ] User research completed (personas, needs)
- [ ] Design principles defined
- [ ] Information architecture documented
- [ ] All key screens designed with wireframes
- [ ] User flows mapped (primary and alternatives)
- [ ] Component library specified
- [ ] Accessibility requirements defined (WCAG 2.1 AA)
- [ ] Responsive design considerations included
- [ ] Error handling patterns documented
- [ ] Design tokens provided (colors, typography, spacing)
- [ ] Implementation notes included
- [ ] User testing plan defined

**Deployment Prerequisites:**
- [ ] All external service setup steps documented
- [ ] AWS/cloud setup steps included
- [ ] Secrets management covered
- [ ] Environment variables documented
- [ ] CI/CD setup instructions included
- [ ] Troubleshooting section included

**Deployment Checklist:**
- [ ] Pre-deployment tasks listed
- [ ] Deployment steps in order
- [ ] Verification steps included
- [ ] Rollback procedure documented
- [ ] Maintenance schedule defined

**Observability Summary:**
- [ ] All services and components covered
- [ ] Key metrics and KPIs defined
- [ ] Dashboards documented with links
- [ ] Alerting rules with thresholds and escalation paths
- [ ] Log sources and key queries documented
- [ ] Distributed tracing configured
- [ ] Health check endpoints listed
- [ ] Common failure modes with resolution steps
- [ ] Runbook references included

**Operations & Recovery Guide:**
- [ ] Backup strategy documented (scope, frequency, retention, locations)
- [ ] Recovery procedures provided for each component/service
- [ ] Common operational tasks documented (scaling, restarts, rotation)
- [ ] Disaster recovery runbook with failover steps
- [ ] Data restoration procedures tested and documented
- [ ] Incident response procedures with severity classification
- [ ] Post-incident review template included
- [ ] Maintenance windows and scheduled tasks defined

**Data Model Document:**
- [ ] All entities defined with attributes and types
- [ ] Relationships and cardinality documented
- [ ] Storage strategy and indexing defined
- [ ] Data lifecycle (retention, archival, deletion) covered
- [ ] Access patterns and hot paths identified
- [ ] Privacy classification and PII fields marked
- [ ] Migration and seeding approach documented

**Agent Job Specification:** *(If agentic solution)*
- [ ] Agent role described as a human job title and department
- [ ] Reporting structure and kill switch authority defined
- [ ] Key responsibilities listed with clear scope
- [ ] Required skills mapped: human equivalent → agent implementation
- [ ] Working hours compared: human schedule vs. agent schedule
- [ ] Performance metrics with measurable targets
- [ ] Tools mapped to human equivalents
- [ ] Autonomy level defined with constraints (autonomous vs. human-controlled)
- [ ] Escalation procedures documented (scenario → agent action → human action)
- [ ] Comparison to human role: what agent does better, what human does better
- [ ] Recommended operating model defined
- [ ] **Bedrock Guardrails configuration specified**
- [ ] **Kill switch location and authority documented**
- [ ] **Tool access restrictions and data access scope defined**
- [ ] **Loop/cost protection limits set**

---

## Maintenance

### Document Updates

Update design documents when:
- Architecture changes significantly
- New components added
- Security requirements change
- Post-incident improvements
- Quarterly reviews
- **Major decisions made (update ADD Section 2)**
- **Success criteria not met (revise)**

### Version Control

- All documents in Git repository
- Version number in document header
- Change log in document
- Tag releases (v1.0, v1.1, etc.)
- **Architecture decisions never deleted (mark as superseded)**

### Review Schedule

- **Quarterly:** Threat model review
- **Quarterly:** Architecture decisions review (mark deprecated decisions)
- **Bi-annually:** Architecture review
- **Annually:** Full design document refresh

---

## Integration with Development

### Before Development Starts

1. ✅ Design documents generated
2. ✅ Documents reviewed and approved
3. ✅ Critical threats addressed
4. ✅ Cost estimates approved
5. ✅ Team assigned
6. ✅ **Architecture decisions reviewed by team**
7. ✅ **Success criteria agreed**
8. ✅ **Go/no-go decision made**

### During Development

- Reference ADD for implementation details
- Update threat model if architecture changes
- Keep C4 diagrams current
- Document deviations from design
- **Add new architecture decisions to ADD Section 2 for significant changes**
- **Track progress against success criteria**

### After Deployment

- Update ADD with actual costs
- Update threat model with findings
- Update diagrams with as-built architecture
- Document lessons learned
- **Mark architecture decisions as accepted/deprecated**
- **Validate success criteria achieved**

---

## Benefits

**Consistency:**
- All projects follow same documentation standards
- Easy to onboard new team members
- Consistent review process

**Completeness:**
- No missing sections
- All aspects considered (security, cost, operations)
- Comprehensive threat analysis
- **Decision rationale captured**

**Speed:**
- AI-assisted generation (1-2 hours vs 1-2 weeks)
- Templates ensure nothing forgotten
- Faster review cycles

**Quality:**
- Steering standards automatically applied
- Best practices built-in
- Peer-reviewed templates
- **Explicit decision tracking**

**Compliance:**
- Audit trail (version control)
- Security analysis documented
- Cost transparency
- **Decision history preserved**

**Governance:**
- Clear decision authority
- Risk visibility
- Success criteria defined
- Go/no-go framework

---

## Example Timeline

**Day 1:**
- Morning: Project kickoff, gather requirements
- Afternoon: Generate design documents (AI-assisted)
- Evening: Initial review by architect

**Day 2:**
- Architecture review
- **Architecture decisions review with team**
- Initial feedback

**Day 3:**
- Security team review
- FinOps team review
- **Open questions discussion**

**Day 4:**
- Operations team review
- Address feedback
- Update documents
- **Resolve blocking issues**

**Day 5:**
- Final review
- **Go/no-go decision**
- Approval
- Kickoff development

**Total: 1 week from idea to approved design**

---

## Support

For questions or issues with design document generation:
- Reference: `~/.kiro/settings/architecture-documentation-standards.md`
- Examples: `site-visit-tracker-ADD.md`, `site-visit-tracker-STRIDE.md`
- **Architecture Decisions Examples:** See ADD Section 2 in any completed ADD document
- Contact: Architecture team

---

## Continuous Improvement

This process will evolve based on:
- Team feedback
- Lessons learned
- New security threats
- Technology changes
- Regulatory requirements
- **Decision outcomes (architecture decision retrospectives)**

**Next Review:** Quarterly

---

**Document Version:** 2.4  
**Last Updated:** June 9, 2026  
**Changes:** v2.4 — Merged Architecture Decision Records (ADR) into the ADD as Section 2 (Architecture Decisions). ADR is no longer a separate deliverable. Standards-Driven Decisions moved to Appendix A. Deliverable count reduced from 12 to 11 (excluding ADD). All section numbers updated accordingly. v2.3 — Added ADD Section 15 (Error Handling Strategy) and Section 16 (Testing Strategy). Added correctness properties, property-based testing, edge case generators, and validation rules to design requirements. v2.2 — Added HNDL (Harvest Now, Decrypt Later) threat category to STRIDE for systems handling Secret/Customer Sensitive data. v2.1: Added AI threat categories to STRIDE, security requirements to ADD Section 4, IR alignment to Operations & Recovery Guide, security controls to Agent Job Specification, security items to review and quality checklists.  
**Owner:** Architecture Team
