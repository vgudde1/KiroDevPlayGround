# Technical Steering Standards

**Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Architecture Team

---

## Overview

This document defines the mandatory technical standards and constraints that apply to all new solutions. These are non-negotiable unless explicitly approved by the Technical Director.

---

## Architecture Principles

### 12-Factor App Methodology

All applications must follow [12-factor app principles](https://12factor.net/):

1. **Codebase:** One codebase tracked in version control, many deploys
2. **Dependencies:** Explicitly declare and isolate dependencies
3. **Config:** Store config in the environment
4. **Backing Services:** Treat backing services as attached resources
5. **Build, Release, Run:** Strictly separate build and run stages
6. **Processes:** Execute the app as one or more stateless processes
7. **Port Binding:** Export services via port binding
8. **Concurrency:** Scale out via the process model
9. **Disposability:** Maximize robustness with fast startup and graceful shutdown
10. **Dev/Prod Parity:** Keep development, staging, and production as similar as possible
11. **Logs:** Treat logs as event streams
12. **Admin Processes:** Run admin/management tasks as one-off processes

---

## Compute Standards

### Serverless First

**Preference Order (both clouds):**

| Priority | AWS | Azure |
|---|---|---|
| 1. Serverless | Lambda, Fargate | Azure Functions, Azure Container Apps |
| 2. Containers | ECS, EKS | Azure Container Apps, AKS |
| 3. VMs | EC2 | Azure Virtual Machines |

**Rationale:**
- Lower operational overhead
- Automatic scaling (including scale-to-zero on Azure Container Apps / Functions)
- Pay-per-use pricing
- Built-in high availability

**Exceptions Requiring Approval:**
- Long-running processes (>15 minutes for Lambda; Azure Functions Flex Consumption supports longer)
- Specialized hardware requirements (GPU)
- Legacy application constraints
- Specific compliance requirements

### Container Standards

**When using containers:**

| Requirement | AWS | Azure |
|---|---|---|
| Serverless containers | ✅ AWS Fargate | ✅ Azure Container Apps |
| Image registry | ✅ Amazon ECR | ✅ Azure Container Registry (ACR) |
| Multi-stage builds | ✅ Required | ✅ Required |
| Vulnerability scanning | ✅ ECR scanning + Inspector | ✅ Defender for Containers + ACR scanning |
| Run as non-root user | ✅ Required | ✅ Required (`runAsNonRoot: true`) |
| Distroless/minimal base images | ✅ Required | ✅ Required (Alpine, Chiselled Ubuntu, or distroless) |
| Image signing | ✅ AWS Signer / cosign | ✅ Notation / cosign |
| Private registry access | ✅ VPC endpoints for ECR | ✅ Private endpoints for ACR |

**Orchestration:**

| Workload | AWS | Azure |
|---|---|---|
| Small/serverless | ECS with Fargate | Azure Container Apps |
| Complex (Kubernetes) | EKS | AKS |
| Avoid | Self-managed orchestration | Self-managed orchestration |

---

## Frontend Standards

### Framework

**Standard:** React (latest stable version)

**Rationale:**
- Large ecosystem and community
- Strong TypeScript support
- Component reusability
- Team expertise

**Alternatives (require justification):**
- Vue.js - for simpler applications
- Next.js - for SSR/SSG requirements
- Angular - for enterprise applications with existing Angular expertise

### Build & Deployment

- ✅ TypeScript (not JavaScript)
- ✅ Vite or Next.js for build tooling
- ✅ Deploy to S3 + CloudFront
- ✅ Environment-specific configs
- ✅ Automated testing (Jest, React Testing Library)

### UI Standards

- ✅ Mobile-responsive (mobile-first design)
- ✅ Accessibility (WCAG 2.1 AA minimum)
- ✅ Component library (Material-UI, Chakra UI, or Tailwind)
- ✅ Dark mode support (where applicable)

---

## Backend Standards

### Language Selection

**Preferred Languages:**
1. **Python** - Data processing, APIs, ML workloads
2. **Node.js (TypeScript)** - Real-time, event-driven applications
3. **Go** - High-performance services, CLI tools

**Rationale:**
- Team expertise
- Rich ecosystem
- AWS SDK support
- Serverless compatibility

**Other Languages (require justification):**
- Java - Enterprise integrations, existing Java systems
- .NET - Windows-specific requirements, existing .NET systems
- Rust - Performance-critical components

### API Standards

**Standard:** RESTful APIs with OpenAPI 3.0 specification

**Requirements:**
- ✅ OpenAPI 3.0 specification (documented before implementation)
- ✅ Versioning in URL path (`/v1/`, `/v2/`)
- ✅ JSON request/response bodies
- ✅ Standard HTTP status codes
- ✅ Pagination for list endpoints
- ✅ Rate limiting
- ✅ API Gateway for public APIs

**GraphQL:**
- Allowed for complex data requirements
- Must provide schema documentation
- Use AWS AppSync for managed GraphQL

---

## Database Standards

### Database Selection

**AWS Preference Order:**
1. **DynamoDB** - Key-value, document, high scale
2. **Aurora Serverless** - Relational, variable workload
3. **RDS** - Relational, steady workload
4. **DocumentDB** - MongoDB compatibility required
5. **Neptune** - Graph database requirements

**Azure Preference Order:**
1. **Azure Cosmos DB** - NoSQL, multi-model (document, key-value, graph, wide-column)
2. **Azure SQL Database (Serverless)** - Relational, variable workload
3. **Azure Database for PostgreSQL (Flexible Server)** - PostgreSQL compatibility
4. **Azure Database for MySQL (Flexible Server)** - MySQL compatibility
5. **Azure Cosmos DB (Gremlin API)** - Graph database requirements

**Prohibited (both clouds):**
- ❌ Self-managed databases on VMs (PostgreSQL, MySQL, MongoDB on EC2/VMs)
- ❌ Azure Cosmos DB for PostgreSQL (retiring — use PostgreSQL Elastic Clusters)

**Managed Exceptions (require Architecture Review Board approval):**
- ⚠️ Oracle — licensing costs, vendor lock-in; must document business justification, exit strategy, and sunset plan
- ⚠️ Microsoft SQL Server — licensing costs; must document why Azure SQL Database or PostgreSQL cannot meet requirements
- Any use of Oracle or SQL Server (including managed services such as RDS for Oracle/SQL Server or Azure SQL Managed Instance with SQL Server licensing) requires ARB approval before procurement or provisioning

**Rationale:**
- No licensing costs (cloud-native)
- Managed backups and patching
- Built-in high availability
- Automatic scaling

**Exceptions:**
- Existing Oracle/SQL Server systems require ARB-approved migration path or managed exception renewal (annual)
- Specific feature requirements not available in cloud-native options

### Data Modeling

- ✅ Design for access patterns (especially DynamoDB)
- ✅ Use single-table design for DynamoDB where appropriate
- ✅ Implement soft deletes (retain audit trail)
- ✅ Use UTC timestamps
- ✅ Version control schema migrations

---

## Authentication & Authorization

### Authentication Standard

**Standard:** OAuth 2.0 / OpenID Connect

**Providers:**
1. **Amazon Cognito** - AWS-native, simple requirements
2. **Auth0** - Complex requirements, multiple identity providers
3. **Okta** - Enterprise SSO requirements
4. **Azure Entra ID (Azure AD)** - Microsoft 365 integration

**Requirements:**
- ✅ Multi-factor authentication (MFA) for admin users
- ✅ Password policies (minimum 12 characters, complexity)
- ✅ Session management (timeout, refresh tokens)
- ✅ Passwordless options (where feasible)

**Prohibited:**
- ❌ Custom authentication systems
- ❌ Basic authentication (username/password in headers)
- ❌ API keys for user authentication

### Authorization Standard

**Standard:** Role-Based Access Control (RBAC)

**Requirements:**
- ✅ Principle of least privilege
- ✅ Roles defined in code (not database)
- ✅ Permissions checked at API layer
- ✅ Audit logging of authorization decisions

**Advanced:**
- Attribute-Based Access Control (ABAC) for complex requirements
- AWS IAM for service-to-service authorization

---

## Infrastructure as Code

### Standard

**Standard:** Terraform or AWS CloudFormation

**Preference:**
- Terraform - Multi-cloud, complex infrastructure
- CloudFormation - AWS-only, simpler deployments
- AWS CDK - Developers prefer code over YAML/HCL

**Requirements:**
- ✅ All infrastructure defined as code
- ✅ No manual resource creation (except initial setup)
- ✅ State management (Terraform Cloud, S3 backend)
- ✅ Modular design (reusable modules)
- ✅ Environment separation (dev, staging, prod)

**Prohibited:**
- ❌ ClickOps (manual console changes)
- ❌ Unversioned infrastructure code

---

## CI/CD Standards

### Platform

**Standard:** GitHub Actions

**Rationale:**
- Integrated with GitHub repositories
- No separate CI/CD platform to manage
- Rich marketplace of actions
- Free for public repos, affordable for private

**Alternative (require justification):**
- GitLab CI - If using GitLab for source control
- AWS CodePipeline - AWS-native requirements

### Pipeline Requirements

**All pipelines must include:**
- ✅ Automated testing (unit, integration)
- ✅ Security scanning (SAST, dependency scanning)
- ✅ Code quality checks (linting, formatting)
- ✅ Infrastructure validation (terraform plan)
- ✅ Automated deployment to dev/staging
- ✅ Manual approval for production
- ✅ Rollback capability

### Deployment Strategy

**Standard:** Blue/Green or Canary deployments

**Requirements:**
- ✅ Zero-downtime deployments
- ✅ Automated rollback on failure
- ✅ Health checks before traffic switch
- ✅ Gradual rollout for high-risk changes

**Prohibited:**
- ❌ Direct production deployments (no staging)
- ❌ Manual deployment steps

---

## Secrets Management

### Standard

| Requirement | AWS | Azure |
|---|---|---|
| Secrets store | AWS Secrets Manager | Azure Key Vault (Secrets) |
| Configuration store | AWS Systems Manager Parameter Store | Azure App Configuration |
| Automatic rotation | ✅ 90 days maximum | ✅ 90 days maximum (Key Vault rotation policies) |
| Access control | IAM policies (least privilege) | Azure RBAC + Key Vault access policies |
| Audit logging | CloudTrail data events | Key Vault diagnostic logs to Log Analytics |
| Encryption at rest | AWS KMS | Azure Key Vault (HSM-backed) |

**Requirements (both clouds):**
- ✅ All secrets stored in managed secrets service
- ✅ Automatic rotation (90 days maximum)
- ✅ Least privilege access
- ✅ Audit logging enabled
- ✅ Encryption at rest

**Prohibited:**
- ❌ Secrets in code
- ❌ Secrets in environment variables (use references)
- ❌ Secrets in version control
- ❌ Shared secrets across environments
- ❌ Client secrets for service authentication (use Managed Identities / IAM roles)

---

## Observability Standards

### Logging

| Requirement | AWS | Azure |
|---|---|---|
| Log destination | CloudWatch Logs | Azure Monitor Logs (Log Analytics) |
| Format | ✅ JSON structured logging | ✅ JSON structured logging |
| Correlation IDs | ✅ Required | ✅ Required |
| Retention (dev) | 30 days | 30 days |
| Retention (prod) | 90 days | 90 days |

**Requirements (both clouds):**
- ✅ JSON-formatted logs
- ✅ Correlation IDs for request tracing
- ✅ Log levels (DEBUG, INFO, WARN, ERROR)
- ✅ No sensitive data in logs (PII, secrets)
- ✅ Retention policies enforced

### Metrics

| Requirement | AWS | Azure |
|---|---|---|
| Metrics platform | CloudWatch Metrics | Azure Monitor Metrics |
| APM | X-Ray | Application Insights |
| Dashboards | CloudWatch Dashboards | Azure Monitor Workbooks / Dashboards |

**Requirements (both clouds):**
- ✅ Custom metrics for business KPIs
- ✅ Standard metrics (latency, error rate, throughput)
- ✅ Dashboards for key metrics
- ✅ Alarms/alerts for critical thresholds

### Tracing

| Requirement | AWS | Azure |
|---|---|---|
| Distributed tracing | AWS X-Ray or OpenTelemetry | Application Insights or OpenTelemetry |
| Auto-instrumentation | ✅ X-Ray SDK | ✅ Application Insights auto-instrumentation |

**Requirements (both clouds):**
- ✅ Distributed tracing for microservices
- ✅ Trace sampling (100% errors, 5% success)
- ✅ Service map visualization
- ✅ Performance bottleneck identification
- ✅ OpenTelemetry preferred for cross-cloud portability

### Application Insights Best Practices (Azure)

- ✅ One Application Insights resource per workload per environment
- ✅ Deploy in same region as the Log Analytics workspace
- ✅ Use OpenTelemetry SDK for new applications (Python, Node.js, Java, .NET)
- ✅ Configure availability tests for critical endpoints

### Alerting

**Requirements (both clouds):**
- ✅ Alerts for critical errors
- ✅ Alerts for performance degradation
- ✅ Alerts for cost anomalies
- ✅ On-call rotation (PagerDuty, Opsgenie)
- ✅ Runbooks for common alerts

| Alerting path | AWS | Azure |
|---|---|---|
| Alert routing | EventBridge → SNS → PagerDuty | Azure Monitor → Action Groups → PagerDuty |

---

## Cost Management

### Tagging Standards

**Mandatory Tags:**
- `Environment` - dev, staging, prod
- `Project` - Project name
- `Owner` - Team or individual responsible
- `CostCenter` - Billing allocation
- `ManagedBy` - terraform, cloudformation, manual
- `awsApplication` - AWS Application Group ARN (see below)

**AWS Application Grouping (myApplications / Service Catalog AppRegistry):**

All AWS solutions must be registered as an Application Group to enable:
- Unified cost tracking across all resources in the application
- Application-level health and operations dashboards
- Resource inventory and dependency mapping via AWS Resource Groups

**Requirements:**
- ✅ Create an `aws_servicecatalogappregistry_application` resource in Terraform
- ✅ Apply the `awsApplication` tag to all resources — value must be from `application_tag["awsApplication"]` (the Resource Groups ARN), NOT the ServiceCatalog `.arn` attribute
- ✅ Never place the `awsApplication` tag in the provider's `default_tags` block — this creates a dependency cycle. Pass it per-module via a `tags` variable instead (see project-rules.md)
- ✅ Associate the application with the CloudFormation stack or Terraform state for automatic resource discovery where supported
- ✅ Use the application name format: `{project}-{environment}` (e.g. `my-app-dev`)

**Reference:** `~/.kiro/settings/cost-tagging-standards.md`

### Cost Optimization

**Requirements (both clouds):**
- ✅ Use Reserved Instances / Azure Reservations for steady workloads (1-year minimum)
- ✅ Use Savings Plans / Azure Savings Plans for compute flexibility
- ✅ Use Spot Instances / Azure Spot VMs for fault-tolerant workloads
- ✅ Implement auto-scaling (scale down when idle)
- ✅ Use storage lifecycle policies (S3 lifecycle / Azure Blob lifecycle)
- ✅ Delete unused resources (automated cleanup)

**Monitoring:**
- ✅ AWS Cost Explorer / Azure Cost Management dashboards
- ✅ Budget alerts (80%, 100%, 120% thresholds)
- ✅ Monthly cost reviews
- ✅ Azure Advisor / AWS Trusted Advisor recommendations reviewed

**Budget-as-Code (mandatory for all deployments):**
- ✅ Deploy `modules/budget-control/` (AWS) or `modules/azure-budget-control/` (Azure) alongside infrastructure
- ✅ `monthly_budget_limit` must match the ADD Cost Analysis Budget Control Parameters
- ✅ Alert recipients must include FinOps team and project Tech Lead
- ✅ Budget deployed in the infrastructure phase before application resources

---

## Security Standards

### Mandatory Security Services

**Every AWS account must have (deployed via IaC):**

| Service | Purpose |
|---|---|
| AWS CloudTrail | ✅ Organisation trail, all regions, management + data events |
| AWS GuardDuty | ✅ All regions, all protection types (S3, EKS, Lambda, RDS, Malware, Runtime Monitoring, ECS Runtime) |
| AWS Security Hub | ✅ CIS Benchmarks + AWS Foundational Security Best Practices |
| AWS Config | ✅ All resource types, CIS conformance packs |
| Amazon Inspector | ✅ EC2, Lambda, ECR scanning |
| VPC Flow Logs | ✅ All VPCs |
| Amazon Macie | ✅ All accounts with S3 buckets |

**SIEM:** All findings forwarded to MS Sentinel. AWS via Security Hub → EventBridge → S3 connectors. Azure natively via Log Analytics.

### Mandatory Azure Security Services

**Every Azure subscription must have (deployed via IaC):**

| Service | Purpose |
|---|---|
| Microsoft Defender for Cloud | ✅ Standard tier for VMs, App Services, Storage, SQL, Key Vaults, ARM, Containers |
| Azure Policy | ✅ CIS Azure Foundations Benchmark + Azure Security Benchmark |
| Activity Log | ✅ Diagnostic settings to Log Analytics (Administrative, Security, Alert, Policy) |
| Azure Key Vault | ✅ Per-classification-level vaults, RBAC auth, purge protection |
| NSG Flow Logs | ✅ All NSGs |
| Microsoft Sentinel | ✅ Enabled on Log Analytics workspace with Entra ID + Defender connectors |

**Reference:** `~/.kiro/settings/security-monitoring-standards.md` (cross-cloud service mapping)

**Reference:** `~/.kiro/settings/security-monitoring-standards.md`

### Zero Trust Architecture

**Reference Standard:** NIST SP 800-207 (Zero Trust Architecture)

**Core Tenets (must be demonstrable in every solution):**

| 800-207 Tenet | Requirement | Evidence |
|---|---|---|
| 1. All data sources and computing services are resources | All services explicitly identified in C4 diagrams | ADD resource inventory |
| 2. All communication is secured regardless of network location | TLS 1.3 minimum; mTLS for service-to-service where supported | Terraform TLS policy config |
| 3. Access to resources is granted on a per-session basis | No persistent connections; token-based auth with expiry | Auth contract in data contract |
| 4. Access determined by dynamic policy | IAM conditions, Cognito/Entra claims, context-aware rules | IAM policy documents |
| 5. Enterprise monitors and measures integrity/security posture | GuardDuty/Defender + Sentinel continuous monitoring | Security baseline module |
| 6. Authentication and authorisation strictly enforced before access | OAuth 2.0/OIDC with short-lived tokens; no API keys in prod | Auth implementation |
| 7. Enterprise collects info about asset state for trust evaluation | AWS Config/Azure Policy continuous compliance | Config conformance packs |

**AWS:**
- ✅ VPC endpoints for all AWS services accessed from private subnets (S3, DynamoDB, SQS, SNS, KMS, Secrets Manager, ECR)
- ✅ S3 gateway endpoints (free) mandatory; interface endpoints for other services
- ✅ Security groups as primary access control (identity-aware where possible)
- ✅ No implicit trust between services — all service-to-service calls authenticated via IAM roles
- ✅ Private subnets for all compute (Lambda VPC, Fargate, ECS)
- ✅ Public access only via API Gateway, CloudFront, or ALB

**Azure:**
- ✅ Private Endpoints (Azure Private Link) for all PaaS services (Storage, SQL, Cosmos DB, Key Vault, ACR, App Service)
- ✅ Private Endpoints are the primary Zero Trust mechanism — bring services into your VNet
- ✅ NSGs as primary access control; Azure Firewall for centralized egress
- ✅ No implicit trust between services — all service-to-service calls authenticated via Managed Identities
- ✅ VNet integration for all compute (Container Apps, App Service, Functions)
- ✅ Public access only via Azure Front Door, Application Gateway, or API Management
- ✅ Hub-and-spoke VNet topology for network segmentation

### Privileged Access Management

- ✅ All privileged access to production via BeyondTrust
- ✅ Just-in-time access with time-limited credential checkout
- ✅ Session recording for all privileged sessions
- ✅ Break-glass procedure documented per project

**Reference:** `~/.kiro/settings/security-monitoring-standards.md` (BeyondTrust section)

**Prohibited:**
- ❌ Direct SSH/RDP to production without BeyondTrust
- ❌ Permanent standing access to production environments
- ❌ Shared credentials for privileged access

### Machine Identity Management

**AWS:**
- ✅ IAM roles for all service-to-service authentication (not access keys)
- ✅ OIDC federation for GitHub Actions → AWS (no long-lived credentials)
- ✅ IAM role per Lambda function / ECS task (not shared roles)
- ✅ Least privilege: scope IAM policies to specific resources and actions
- ✅ IAM Access Analyzer enabled in all accounts
- ✅ Unused roles/policies removed within 90 days (detected via Access Analyzer)

**Azure:**
- ✅ Managed Identities for all service-to-service authentication (not client secrets)
- ✅ Workload Identity Federation with OIDC for GitHub Actions → Azure (`azure/login` action, no long-lived credentials)
- ✅ Separate Managed Identity per application per environment
- ✅ Least privilege: scope Azure RBAC to specific resource groups and actions
- ✅ Entra ID access reviews enabled
- ✅ Unused service principals removed within 90 days

**Prohibited (both clouds):**
- ❌ IAM users with programmatic access keys / client secrets for service principals
- ❌ Wildcard resource (`*`) in IAM policies / overly broad Azure RBAC for production
- ❌ Sharing IAM roles / Managed Identities across unrelated services
- ❌ Certificate or password credentials for CI/CD (use OIDC federation)

### Network Security

**Requirements (both clouds):**

| Requirement | AWS | Azure |
|---|---|---|
| Private networking | VPC with private subnets | VNet with private subnets |
| Access control | Security groups + NACLs | NSGs + Azure Firewall |
| Flow logging | VPC Flow Logs | NSG Flow Logs |
| WAF | AWS WAF (CloudFront/ALB) | Azure Front Door WAF / App Gateway WAF |
| DDoS protection | AWS Shield | Azure DDoS Protection |
| DNS | Route 53 | Azure DNS + Private DNS Zones |

- ✅ Private subnets for application/database tiers
- ✅ Public subnets only for load balancers / front-door services
- ✅ Least privilege network access controls
- ✅ Flow logs enabled on all VPCs/NSGs
- ✅ WAF for all public APIs and web applications

### Resilience & Traffic Management

**WAF Configuration (both clouds):**

| Requirement | AWS | Azure |
|---|---|---|
| Managed rule set | Core Rule Set + Bot Control + IP Reputation | OWASP 3.2 ruleset + Bot Protection + HTTP DDoS Ruleset |
| Custom rules | Per-application custom rules | Per-application custom rules |
| DDoS layer | AWS Shield Advanced (public-facing) | Azure DDoS Protection Standard on VNet |
| Review cadence | Monthly WAF rule tuning | Monthly WAF rule tuning |

**Rate Limiting (both clouds):**
- ✅ Implement rate limiting at API gateway layer (Azure APIM / AWS API Gateway)
- ✅ Define limits based on: authenticated identity, source IP, and target resource
- ✅ Separate limits for authenticated vs unauthenticated requests
- ✅ Return `429 Too Many Requests` with `Retry-After` header
- ✅ Azure: use APIM rate-limit and rate-limit-by-key policies
- ✅ AWS: use API Gateway throttling (per-method, per-client, usage plans)

**Geo-Filtering:**
- ✅ If application has known geographic boundaries, implement geo-blocking at WAF/CDN layer
- ✅ Document allowed geographies in the ADD
- ✅ Azure: App Gateway WAF geo-match conditions or Front Door geo-filtering
- ✅ AWS: CloudFront geo-restriction or WAF geographic match conditions

**Connection Management:**
- ✅ Set HTTP request/response timeouts: 30–60 seconds for synchronous APIs
- ✅ Configure maximum concurrent connections per instance
- ✅ Monitor connection pool utilisation; alert at 80% capacity
- ✅ Implement circuit breaker pattern for all downstream dependencies (Polly, resilience4j, or equivalent)
- ✅ Circuit breaker states: Closed → Open (after N consecutive failures) → Half-Open (probe) → Closed

**IP Restrictions (defence in depth):**
- ✅ Even with Private Endpoints, configure App Service / Function App IP restrictions as additional layer
- ✅ Use Service Tags for Azure-to-Azure communication
- ✅ Block traffic from known malicious IP ranges via NSG deny rules
- ✅ AWS: use security groups, API Gateway resource policies, and WAF IP sets

### Data Security

**Requirements:**
- ✅ Encryption at rest (all data stores)
- ✅ Encryption in transit (TLS 1.3)
- ✅ Customer-managed keys (AWS KMS / Azure Key Vault) for Secret, Customer Sensitive, and Commercially Sensitive data
- ✅ Data classification (public, unclassified, commercially sensitive, customer sensitive, secret)
- ✅ Data retention policies
- ✅ Secure data deletion

**Reference:** `~/.kiro/settings/security-standards.md`

### Compliance

**Requirements:**
- ✅ STRIDE threat model completed
- ✅ Security review before production
- ✅ Vulnerability scanning (automated)
- ✅ Penetration testing (annual)
- ✅ Compliance certifications (SOC 2, NIST 800-53, NCSC CAF v4, GDPR)

---

## PCI DSS 4.0 Requirements (Conditional)

> **Applies when:** `project-config.yaml` has `compliance.pci_dss: true`
>
> These requirements are **in addition to** the baseline security standards above. They apply only to projects that process, store, or transmit cardholder data (CHD) or sensitive authentication data (SAD).

### Cardholder Data Environment (CDE) Scoping

- ✅ Define CDE boundary — identify all systems that store, process, or transmit CHD
- ✅ Network segmentation between CDE and non-CDE systems (separate VPC/VNet or strict security group isolation)
- ✅ Document data flows showing where CHD enters, moves through, and exits the environment
- ✅ Minimise CDE scope — tokenise or truncate CHD at earliest opportunity

### PCI-Specific Network Controls (Req 1, 2)

- ✅ Dedicated VPC/VNet for CDE workloads (no shared with non-PCI)
- ✅ Explicit deny-all default on security groups/NSGs within CDE
- ✅ No direct public internet access from CDE (all traffic via WAF/proxy)
- ✅ Quarterly network diagram review and update

### PCI-Specific Data Protection (Req 3, 4)

- ✅ PAN must be rendered unreadable anywhere it is stored (tokenisation, truncation, hashing, or strong encryption)
- ✅ No storage of sensitive authentication data (CVV, PIN, full track) post-authorisation
- ✅ Encryption key management procedures documented (rotation, split knowledge, dual control)
- ✅ TLS 1.2+ for all CHD transmission — no fallback to earlier versions

### PCI-Specific Access Control (Req 7, 8)

- ✅ Role-based access to CHD — documented business justification per role
- ✅ Unique ID for every person with access to CDE
- ✅ MFA for all access to CDE (no exceptions)
- ✅ Password/passphrase minimum 12 characters for CDE access
- ✅ Automatic session lockout after 15 minutes of inactivity

### PCI-Specific Logging & Monitoring (Req 10)

- ✅ Log all access to CHD (read and write)
- ✅ Log all actions by administrators in CDE
- ✅ Tamper-evident log storage (immutable/WORM)
- ✅ Daily log review process (automated alerting satisfies this)
- ✅ Log retention minimum 12 months (3 months immediately available)

### PCI-Specific Vulnerability Management (Req 6, 11)

- ✅ Quarterly ASV (Approved Scanning Vendor) external vulnerability scan
- ✅ Annual penetration test of CDE (internal and external)
- ✅ Segmentation testing every 6 months (if segmentation used to reduce scope)
- ✅ Critical security patches applied within 30 days of release
- ✅ Change control process for all CDE changes

### PCI-Specific Incident Response (Req 12)

- ✅ PCI-specific incident response plan (covers CHD compromise scenarios)
- ✅ Notification to payment brands and acquirer within 24 hours of confirmed breach
- ✅ Annual IR plan testing specific to CHD compromise scenarios

---

## Exception Process

### Requesting an Exception

To deviate from these standards:

1. **Document the exception:**
   - Standard being violated
   - Justification (technical, business, timeline)
   - Alternative approach
   - Risk assessment
   - Mitigation plan

2. **Approval required:**
   - Technical Lead (minor exceptions)
   - Solution Architect (moderate exceptions)
   - Technical Director (major exceptions)

3. **Document in ADD Section 2 (Architecture Decisions):**
   - Add an architecture decision record to the ADD
   - Reference exception approval
   - Include sunset plan (if temporary)

### Common Valid Exceptions

- Legacy system integration constraints
- Specific compliance requirements
- Performance requirements not met by standard
- Cost constraints (with analysis)
- Timeline constraints (with technical debt plan)

---

## Review & Updates

### Review Schedule

- **Quarterly:** Review for new AWS services
- **Bi-annually:** Review for technology trends
- **Annually:** Full standards refresh

### Update Process

1. Propose change (GitHub issue or RFC)
2. Architecture team review
3. Pilot with one project
4. Gather feedback
5. Update standards
6. Communicate to all teams

---

## Related Documents

- `~/.kiro/settings/architecture-documentation-standards.md`
- `~/.kiro/settings/security-governance-standards.md`
- `~/.kiro/settings/security-monitoring-standards.md`
- `~/.kiro/settings/incident-response-standards.md`
- `~/.kiro/settings/vulnerability-management-standards.md`
- `~/.kiro/settings/data-protection-standards.md`
- `~/.kiro/settings/ai-ml-security-standards.md`
- `~/.kiro/settings/secure-pipeline-standards.md`
- `~/.kiro/settings/design-phase-automation.md`
- `~/.kiro/settings/project-rules.md`

---

**Document Version:** 1.3  
**Last Updated:** May 26, 2026  
**Owner:** Architecture Team  
**Next Review:** August 2026  
**Changes:** v1.3 — Added Resilience & Traffic Management section (WAF configuration, rate limiting, geo-filtering, connection management, circuit breakers, IP restrictions) from Azure PaaS Guardrails review.
