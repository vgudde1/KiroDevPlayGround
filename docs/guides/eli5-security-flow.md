# How Security Flows Through Our Solution — ELI5

**Audience:** Anyone who needs to understand how security works end-to-end in this platform  
**Date:** 8 June 2026

---

## The Big Picture (30-Second Version)

Think of security like a river flowing from a single source to many controls:

```
Compliance Map (182 controls)
        ↓
Steering Standards (15 documents)
        ↓
   ┌────┴────┐
   ↓         ↓
Skills    GitHub Actions
(guide     (enforce
 the AI)   the pipeline)
   ↓         ↓
   └────┬────┘
        ↓
Cloud Security Controls
(AWS + Azure — continuously checking)
        ↓
Change Management
(CODEOWNERS, branch protection, environment gates)
```

Everything starts from the compliance map. The compliance map says "we need these 182 controls." The steering documents explain *how* to implement them. The skills make the AI follow those rules. The GitHub Actions *enforce* them automatically. The cloud controls *verify* them continuously. And change management ensures nobody can bypass any of this without the right people reviewing it.

---

## Layer 1: The Compliance Map — Where Everything Starts

### What is it?

A single spreadsheet (`docs/compliance/control-standard-mapping.csv`) containing 182 security controls organised into 13 domains. Every control is mapped to six industry standards so auditors can trace compliance.

### The 13 Domains

| Domain | Controls | What It Covers | Example Control |
|--------|----------|---------------|-----------------|
| AI/ML Security (AI) | 25 | AI-specific risks | "Kill switch for all agentic systems" |
| Data Protection (DAT) | 19 | Encryption, classification | "CMK encryption for all customer-sensitive data" |
| Configuration Compliance (CFG) | 17 | Things configured correctly | "AWS Config recording all resource types" |
| Network Security (NET) | 16 | Network boundaries | "VPC endpoints for all AWS service access" |
| Governance & Risk (GOV) | 15 | Who's responsible, risk process | "Named Security Architect per project" |
| Vulnerability Management (VUL) | 15 | Finding and fixing weaknesses | "Critical CVEs remediated within 72 hours" |
| Secure Pipeline (PIP) | 14 | Safe code delivery | "OIDC federation, no long-lived credentials" |
| Identity & Access (IAM) | 13 | Who can access what | "No permanent standing access to production" |
| Logging & Monitoring (LOG) | 12 | Recording everything | "CloudTrail multi-region with log validation" |
| Threat Detection (DET) | 10 | Finding bad things | "GuardDuty enabled in all regions" |
| Incident Response (IR) | 10 | What to do when things go wrong | "SEV-1 response within 15 minutes" |
| Architecture Governance (ARC) | 10 | Design standards | "STRIDE threat model for every new solution" |
| Supply Chain (SC) | 6 | Third-party risk | "SBOM generated for all container images" |

### Standards Mapping

Every single control maps to six standards:
- **NIST CSF 2.0** — US cybersecurity framework (Govern, Identify, Protect, Detect, Respond)
- **NIST 800-53 rev5** — US federal security controls (AC, AT, AU, CA, CM, CP, IA, IR, etc.)
- **SOC 2** — Service organisation trust criteria (CC1–CC9)
- **CIS Benchmarks** — Technical configuration baselines for AWS and Azure
- **NCSC CAF v4** — UK National Cyber Security Centre Cyber Assessment Framework (A–D)
- **PCI DSS 4.0** — Payment Card Industry standard (opt-in via project-config.yaml)

This means when an auditor asks "show me how you meet NIST 800-53 SC-28 (encryption at rest)", you point to control DAT-001, which links to the KMS key in Terraform, which links to the Security Hub check that verifies it's running.

---

## Layer 2: Steering Standards — The Rules Book

### What are they?

Fifteen markdown documents in `.kiro/settings/` that translate the compliance map controls into detailed, actionable rules that developers and AI agents must follow.

### How they connect to the compliance map

Each steering document "owns" a set of controls from the compliance map:

| Steering Document | Controls It Implements |
|---|---|
| `security-governance-standards.md` | GOV-001 to GOV-015 |
| `technical-steering-standards.md` | IAM-001 to IAM-013, NET-001 to NET-016, CFG-001 to CFG-017 |
| `data-protection-standards.md` | DAT-001 to DAT-019 |
| `security-monitoring-standards.md` | DET-001 to DET-010, LOG-001 to LOG-012 |
| `vulnerability-management-standards.md` | VUL-001 to VUL-015, SC-001 to SC-006 |
| `incident-response-standards.md` | IR-001 to IR-010 |
| `secure-pipeline-standards.md` | PIP-001 to PIP-014 |
| `ai-ml-security-standards.md` | AI-001 to AI-025 |
| `design-phase-automation.md` | ARC-001 to ARC-010 |
| `technology-placement-steering-standards.md` | Placement & sovereignty decisions |
| `architecture-documentation-standards.md` | Documentation requirements |
| `full-stack-build-order-standards.md` | Build sequence enforcement |
| `project-rules.md` | Project-specific technical rules (AWS) |
| `project-rules-azure.md` | Project-specific technical rules (Azure) |
| `mcp.json` | MCP server configuration for tooling |

### What's in them (examples)?

- **Data Protection Standards** defines 5 classification levels (Public → Secret) and mandates which KMS key type encrypts each level
- **Security Monitoring Standards** lists every mandatory AWS and Azure security service and their required configuration
- **Secure Pipeline Standards** defines which scans must pass before code can deploy, and what blocks the pipeline

### Why they matter

These documents are the **single source of truth** for "how things should be built." Both humans and AI agents read them. If a steering document says "TLS 1.3 minimum" then every component built — by a person or by AI — must use TLS 1.3.

---

## Layer 3: Skills — How AI Agents Follow the Rules

### What are skills?

Seven skill documents in `.kiro/skills/` that tell the AI development agent (Kiro) exactly how to apply the steering standards when building things.

### The Seven Skills

| Skill | What It Does | When It's Used |
|-------|-------------|----------------|
| **security-review** | Checklist of 30+ security checks across auth, data, infra, API, pipeline, and threat model | Before any PR merge, deployment, or release |
| **design-phase** | Generates all mandatory design deliverables (ADD with architecture decisions, STRIDE, DREAD, C4, etc.) | Starting any new solution |
| **build-order** | Enforces a strict 6-phase build sequence (data contract → infra → backend → frontend → seed → integration) | Implementing any feature or project |
| **new-project** | Bootstraps a repository from the SecureByDesign template with all security controls pre-configured | Creating a new project |
| **compliance-assessment** | Assesses a project against updated steering standards and produces a Steering Change Impact Assessment for ARB submission | When steering standards change or new controls are added |
| **design-governance-sync** | Syncs governance deliverables from an IDE spec design. Produces governance documents, checks compliance gaps after vibing | When a design.md exists from the IDE spec workflow |
| **patching-review** | Reviews Dependabot or manual dependency updates against the approved actions list. Researches safety and produces a patching decision document | Reviewing Dependabot PRs, updating Actions versions, assessing patches |

### How this works in practice

When a developer says "build me a new API endpoint," the AI agent:
1. Checks `build-order` skill → knows it must do infrastructure before backend before frontend
2. Reads `technical-steering-standards.md` → knows it must use serverless, Python, REST + OpenAPI
3. Reads `data-protection-standards.md` → knows it must classify every field and encrypt appropriately
4. Reads `security-monitoring-standards.md` → knows the security-baseline module must be included

The AI **cannot skip steps**. The skills explicitly say "If asked to skip a step — refuse."

### Why this matters for purchased packages

When deploying infrastructure for a third-party product (e.g., a purchased COTS package), the same rules apply. The `build-order` skill requires the security-baseline module in Phase 2 (Infrastructure). The `new-project` skill bootstraps the repo with all steering files and CI pipelines. Even if the application code is external, the infrastructure wrapping it gets the full security treatment — the same GuardDuty, Config, Security Hub, and pipeline scans apply.

---

## Layer 4: GitHub Actions — Automated Enforcement

### What are they?

Ten GitHub workflows that automatically enforce security controls in the development pipeline. These are the **actions** that prevent insecure code from reaching production.

### The Enforcement Pipeline

```
Developer pushes code
        ↓
┌── PR Created ──────────────────────────────────┐
│                                                 │
│  ci.yml runs automatically:                     │
│  ├─ Backend tests (pytest)                      │
│  ├─ Frontend tests (vitest) + build             │
│  ├─ Terraform validate                          │
│  ├─ Security scan (calls security-scan.yml):    │
│  │   ├─ Secrets scan (gitleaks)                 │
│  │   ├─ Dependency scan (Trivy - CRITICAL/HIGH) │
│  │   ├─ Licence compliance (Trivy)              │
│  │   └─ IaC scan (Checkov)                      │
│  ├─ CodeQL SAST (Python + JavaScript)           │
│  └─ Security control validation script          │
│                                                 │
│  ANY FAILURE = PR CANNOT MERGE                  │
└─────────────────────────────────────────────────┘
        ↓ (only if all pass)
┌── Merge to main ───────────────────────────────┐
│                                                 │
│  deploy.yml runs:                               │
│  ├─ CI runs again (full re-check)              │
│  ├─ Deploy to dev (no gate)                     │
│  ├─ Deploy to staging (requires dev success)    │
│  └─ Deploy to production (requires:             │
│       • staging success                         │
│       • required human reviewers                │
│       • 5-minute wait timer                     │
│       • branch restriction to main)             │
│                                                 │
└─────────────────────────────────────────────────┘
```

### What Each Workflow Does

| Workflow | Purpose | What It Catches |
|----------|---------|-----------------|
| **ci.yml** | Runs on every PR — tests, validation, and security scans | Broken code, misconfigurations, vulnerabilities |
| **security-scan.yml** | Reusable scan suite called by CI | Secrets in code (gitleaks), vulnerable dependencies (Trivy), insecure Terraform (Checkov) |
| **codeql.yml** | Static analysis of Python and JavaScript | SQL injection, XSS, insecure deserialization, auth flaws |
| **container-scan.yml** | Scans container images + generates SBOM | Vulnerable base images, missing patches, supply chain |
| **dast-scan.yml** | OWASP ZAP against running application | Runtime vulnerabilities (XSS, injection, misconfig) |
| **weekly-security.yml** | Full DAST scan every Monday | Drift or new vulnerabilities introduced between deploys |
| **deploy.yml** | 3-environment deployment with gates | Ensures nothing reaches production without passing all checks |
| **design-automation.yml** | AI-powered design validation using AWS Bedrock | Design documents that don't comply with steering standards |
| **dependabot-auto-merge.yml** | Auto-merges patch-level dependency updates | Keeps dependencies patched without manual overhead |
| **cleanup.yml** | Controlled environment teardown | Prevents accidental destruction (requires typing "DESTROY") |

### Design Automation (The AI-Powered Enforcement)

Two scripts use **AWS Bedrock** (Amazon Nova Pro model) to provide AI-powered governance:

1. **validate-design.py** — Reads all design documents (ADD, STRIDE, DREAD) and checks them against every steering standard. Produces a compliance report scoring architecture decisions, security compliance, and technical standards adherence. Flags any deviations.

2. **create-tasks.py** — After ARB (Architecture Review Board) approval, generates implementation tasks and test plans directly from the approved design. Creates GitHub Issues with dependencies, ensuring the build follows the approved architecture.

### How This Blocks Problems

| What's checked | Tool | Blocks deploy if... |
|---|---|---|
| Hardcoded secrets | gitleaks | Any secret detected in code |
| Vulnerable dependencies | Trivy | Any CRITICAL or HIGH CVE |
| Insecure infrastructure | Checkov | Fails against `.checkov.yml` policy |
| Code vulnerabilities | CodeQL | SAST findings in Python/JavaScript |
| Security controls missing | `validate_controls.py` | Controls claimed in ADD but not implemented in code |
| Container vulnerabilities | Trivy image scan | CRITICAL/HIGH in container image |
| Runtime vulnerabilities | OWASP ZAP | Active exploitation paths found |

---

## Layer 5: Cloud Security Controls — Continuous Verification

Once code is deployed, cloud-native services continuously verify that everything remains secure. These run 24/7 regardless of whether anyone is deploying.

### AWS Security Controls

| Service | What It Does (ELI5) | What Compliance Controls It Satisfies |
|---------|---------------------|--------------------------------------|
| **AWS Config** | Takes a "photo" of every resource's configuration every time it changes. Checks those photos against rules (like "S3 buckets must not be public"). Reports any rule violations. | CFG-001 to CFG-007 |
| **AWS Security Hub** | The "dashboard" that collects all security findings from every other service into one place. Scores your account against CIS Benchmarks, AWS Best Practices, and NIST 800-53. Gives you a compliance percentage. | GOV-014, GOV-015, DET-001 |
| **Amazon GuardDuty** | Watches network traffic, DNS queries, and API calls for suspicious behaviour. Detects things like cryptocurrency mining, data exfiltration, compromised credentials, and malware. Covers S3, EKS, Lambda, and EC2. | DET-002 to DET-005 |
| **AWS CloudTrail** | Records every single API call made in the account — who did what, when, from where. Multi-region, encrypted with KMS, with log file validation so you can prove logs haven't been tampered with. | LOG-001 to LOG-005 |
| **Amazon Inspector** | Automatically scans EC2 instances, Lambda functions, and container images for software vulnerabilities (CVEs). No agent to install — it's always running. | VUL-001, VUL-004 |
| **Amazon Macie** | Uses machine learning to discover and classify sensitive data (PII, financial data, credentials) in S3 buckets. Alerts if sensitive data is stored where it shouldn't be. | DAT-007, DAT-008 |
| **AWS KMS** | Manages encryption keys. Three separate keys by data classification: Secret, Customer Sensitive (PII/GDPR), and Commercially Sensitive. Automatic annual key rotation. | DAT-001 to DAT-004 |
| **Amazon EventBridge** | The "alarm system" — when GuardDuty finds something bad, or Security Hub gets a critical finding, or someone logs in as root, EventBridge immediately sends an SNS notification to the security team. | DET-008, IR-002 |
| **VPC Endpoints** | Instead of traffic to AWS services going over the public internet, it stays on private AWS network. Gateway endpoints for S3/DynamoDB (free), interface endpoints for 11 other services. | NET-003 to NET-005 |
| **VPC Flow Logs** | Records every network connection attempt (source, destination, port, accept/reject). Sent to CloudWatch for analysis. Essential for forensics if something is breached. | LOG-006, NET-008 |

### Azure Security Controls

| Service | What It Does (ELI5) | What Compliance Controls It Satisfies |
|---------|---------------------|--------------------------------------|
| **Microsoft Defender for Cloud** | Azure's combined threat detection + vulnerability scanning + security scoring. Covers VMs, App Services, Storage, SQL, Key Vaults, ARM (control plane), and Containers. Like GuardDuty + Inspector + Security Hub in one service. | DET-002 to DET-005, VUL-001, GOV-015 |
| **Azure Policy** | Azure's equivalent of AWS Config rules. Assigns compliance standards (CIS Azure Benchmark, Azure Security Benchmark) to your subscription and continuously checks all resources against them. Reports violations. | CFG-001 to CFG-007 |
| **Azure Key Vault** | Azure's encryption key and secrets management. Two vaults by classification: Restricted (Premium SKU, HSM-backed) and Confidential (Standard SKU). Both have purge protection, RBAC authorization, and network restrictions (deny all except Azure services). | DAT-001 to DAT-004 |
| **Microsoft Sentinel** | The central SIEM (Security Information and Event Management) for BOTH clouds. Collects logs from AWS (via S3 connector) and Azure (native). Runs analytics rules to detect attacks like brute force login attempts and unauthorized privilege escalation. | LOG-007, DET-006 to DET-010, IR-002 |
| **Network Watcher + NSG Flow Logs** | Azure's equivalent of VPC Flow Logs. Records all network traffic flowing through Network Security Groups. | LOG-006, NET-008 |
| **Activity Log Diagnostics** | Azure's equivalent of CloudTrail. Records all control-plane operations (who created/modified/deleted resources). Sent to Log Analytics workspace for Sentinel to analyze. | LOG-001 to LOG-005 |
| **Monitor Action Groups** | Azure's equivalent of SNS + EventBridge. Sends alerts when security events trigger — like resource deletions in production. | DET-008, IR-002 |

### How the Two Clouds Work Together

```
AWS Account                              Azure Subscription
┌─────────────────┐                      ┌─────────────────┐
│ GuardDuty       │──── findings ────→   │ Sentinel (SIEM) │
│ Security Hub    │──── findings ────→   │                 │
│ CloudTrail      │──── logs ────────→   │  ← Single pane │
│ Inspector       │──── findings ────→   │    of glass for │
│ Config          │──── compliance ──→   │    all security │
│ Macie           │──── data alerts ─→   │                 │
└─────────────────┘                      └─────────────────┘
                                                  │
                                                  ↓
                                         Analytics Rules
                                         (brute force, priv
                                          escalation, etc.)
                                                  │
                                                  ↓
                                         Incident → Team
```

Microsoft Sentinel is the single place where security analysts go to see threats across both clouds. AWS sends its findings to an S3 bucket, and Sentinel ingests them via connector. Azure data flows natively.

---

## Layer 6: Change Management — Preventing Bypass

### The Three Locks

Security only works if nobody can silently change the rules. Three mechanisms prevent this:

#### Lock 1: CODEOWNERS

The `CODEOWNERS` file requires the **security team** to review and approve any changes to:

| Path Pattern | What It Protects | Why |
|---|---|---|
| `.github/workflows/` | All CI/CD pipelines | Someone could disable security scans |
| `**/iam*.tf` | IAM roles and policies | Someone could grant excessive permissions |
| `**/security*.tf` | Security group rules | Someone could open network access |
| `**/kms*.tf` | Encryption keys | Someone could weaken encryption |
| `**/waf*.tf` | Web application firewall | Someone could bypass request filtering |
| `**/guardduty*.tf` | Threat detection | Someone could disable monitoring |
| `**/securityhub*.tf` | Compliance dashboard | Someone could hide findings |
| `**/config*.tf` | Configuration compliance | Someone could stop recording |
| `Dockerfile*` | Container definitions | Someone could introduce vulnerable images |
| `docker-compose*.yml` | Container orchestration | Someone could expose ports |
| `package-lock.json` / `poetry.lock` / `go.sum` | Dependency lock files | Someone could introduce malicious packages |

**Effect:** A developer cannot merge a PR that touches any security-sensitive file unless a member of the security team approves it. GitHub enforces this automatically — there is no override without admin intervention.

#### Lock 2: Branch Protection on Main

The `main` branch has the following rules:
- **Require PR reviews** — no direct pushes, minimum 1 reviewer
- **Require status checks to pass** — CI and security-scan must be green
- **Require up-to-date branches** — must be rebased on latest main
- **No force pushes** — history cannot be rewritten

**Effect:** Nobody can push code directly to main. All code must go through PR → review → automated checks → merge. There is no shortcut.

#### Lock 3: Environment Protection Rules

GitHub Environments enforce deployment gates:

| Environment | Protection Rules |
|---|---|
| **dev** | None — auto-deploys after CI passes |
| **staging** | Requires dev deploy success + security scan pass |
| **production** | Requires staging success + named human reviewers + 5-minute wait timer + can only deploy from `main` branch |

**Effect:** Even if code passes all automated checks and is merged to main, it cannot reach production without named individuals explicitly approving the production deployment. The 5-minute timer prevents hasty approvals.

### How This Applies to Pure Infrastructure Deployments

For purchased packages or infrastructure-only deployments (no custom application code), the same security flow applies:

1. **New project bootstrapped** from SecureByDesign template → gets all steering files, CI pipelines, and CODEOWNERS automatically
2. **Infrastructure Terraform** must include the `security-baseline` module → deploys all mandatory cloud controls
3. **CI pipeline** runs on every PR → Checkov scans the Terraform, gitleaks checks for secrets
4. **CODEOWNERS** requires security team review of IAM, KMS, network changes
5. **Deploy pipeline** uses the same 3-environment gates → production requires human approval
6. **Cloud controls** run continuously after deployment → Config, Security Hub, GuardDuty all active

The only difference from a full-stack application is that there's no CodeQL (no application code to scan) and no DAST (no web endpoint to test). Everything else is identical.

---

## How It All Connects: An End-to-End Example

**Scenario:** A developer needs to add a new DynamoDB table storing customer email addresses.

1. **Compliance Map** → DAT-001 says customer-sensitive data must use CMK encryption. DAT-007 says Macie must discover sensitive data in storage.

2. **Steering Standards** → `data-protection-standards.md` classifies email as "Customer Sensitive" and mandates the `customer-sensitive` KMS key.

3. **Skills** → `build-order` skill tells the AI: "Phase 2 Infrastructure — provision DynamoDB with encryption using the customer-sensitive KMS key from the security-baseline module outputs."

4. **Developer/AI writes the Terraform** referencing `module.security_baseline.kms_key_customer_sensitive_arn` for the table's KMS key.

5. **PR is created** → GitHub Actions fire:
   - Checkov verifies the DynamoDB resource has `server_side_encryption` configured ✓
   - `validate_controls.py` confirms DAT-001 is implemented ✓
   - gitleaks confirms no secrets in code ✓
   - Security team reviews (CODEOWNERS matched on the .tf file if it has security implications) ✓

6. **Merged to main → Deployed** through dev → staging → production gates.

7. **Cloud controls verify continuously:**
   - AWS Config checks the table has encryption enabled (ongoing)
   - Security Hub scores the configuration against CIS benchmarks (ongoing)
   - Macie discovers the email field and classifies it as PII (weekly scan)
   - If someone manually disables encryption → Config detects it → Security Hub flags it → EventBridge alerts the security team

8. **If someone tries to change the KMS configuration** → CODEOWNERS blocks the PR until security team approves.

---

## Summary: The Security Chain

```
┌─────────────────────────────────────────────────────────────────┐
│ COMPLIANCE MAP (182 controls, 6 standards)                       │
│ "What we must do"                                                │
└───────────────────────────────────┬─────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────┐
│ STEERING STANDARDS (15 documents)                                │
│ "How we must do it"                                              │
└───────────────────────────────────┬─────────────────────────────┘
                                    ↓
              ┌─────────────────────┴─────────────────────┐
              ↓                                           ↓
┌──────────────────────────┐             ┌──────────────────────────┐
│ SKILLS (7)                │             │ GITHUB ACTIONS (10)       │
│ "Guide the AI builder"    │             │ "Enforce at build time"   │
│                           │             │                           │
│ • security-review         │             │ • secrets scan            │
│ • design-phase            │             │ • dependency scan         │
│ • build-order             │             │ • IaC scan (Checkov)      │
│ • new-project             │             │ • SAST (CodeQL)           │
│ • compliance-assessment   │             │ • DAST (ZAP)              │
│ • design-governance-sync  │             │ • container scan          │
│ • patching-review         │             │ • control validation      │
│                           │             │ • design validation (AI)  │
│ AI cannot skip steps.     │             │                           │
│ AI cannot ignore rules.   │             │ Pipeline blocks if ANY    │
│ AI must use security      │             │ check fails.              │
│ baseline module.          │             │                           │
└──────────────────────────┘             └──────────────────────────┘
              │                                           │
              └─────────────────────┬─────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────┐
│ CHANGE MANAGEMENT                                                │
│ "Nobody can bypass"                                              │
│                                                                   │
│ • CODEOWNERS → security team must approve security file changes  │
│ • Branch protection → no direct push to main, reviews required   │
│ • Environment gates → production needs named human approval      │
│ • OIDC federation → no long-lived credentials exist to steal     │
└───────────────────────────────────┬─────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────┐
│ CLOUD CONTROLS (AWS + Azure, running 24/7)                       │
│ "Verify continuously after deployment"                           │
│                                                                   │
│ AWS: Config, Security Hub, GuardDuty, CloudTrail, Inspector,     │
│      Macie, KMS, EventBridge, VPC Endpoints, Flow Logs           │
│                                                                   │
│ Azure: Defender, Policy, Key Vault, Sentinel, Network Watcher,   │
│        Activity Log Diagnostics, Action Groups                   │
│                                                                   │
│ All findings → Microsoft Sentinel (single SIEM)                  │
│ Critical findings → immediate alert to security team             │
└─────────────────────────────────────────────────────────────────┘
```

---

## FAQ

**Q: Can a developer bypass the security scans?**  
A: No. Branch protection requires status checks to pass. The security scan is a required check. CODEOWNERS prevents modifying the workflow files without security team approval.

**Q: What if we buy a product and just need to deploy infrastructure?**  
A: Same process. Bootstrap from template, include security-baseline module, CI scans the Terraform, CODEOWNERS protects security paths, environment gates control deployment. The cloud controls run identically.

**Q: What if the AI agent is wrong or ignores a steering standard?**  
A: The GitHub Actions catch it. Checkov checks IaC. `validate_controls.py` verifies claimed controls exist in code. The design-automation workflow uses Bedrock to validate design documents against steering. Multiple layers catch what any single layer misses.

**Q: Who can change the steering standards?**  
A: The steering files live in `.kiro/settings/`. While CODEOWNERS doesn't currently have a specific pattern for this path, any change still goes through a PR with branch protection and CI checks. Adding `.kiro/settings/` to CODEOWNERS for security team review would strengthen this further.

**Q: How do we prove compliance to an auditor?**  
A: Point them to the compliance map CSV. Each row shows: the control → the standard references (NIST CSF, NIST 800-53, SOC 2, CIS, NCSC CAF, PCI DSS) → the AWS/Azure implementation → the Terraform module that deploys it → the evidence (Security Hub score, Config rules, CloudTrail logs).

---

*Document prepared for sharing with stakeholders, security teams, and anyone who needs to understand the security architecture.*
