# Azure PaaS Application Guardrails — Review & Gap Analysis

**Date:** 26 May 2026  
**Reviewer:** Architecture Team  
**Source Document:** Azure PaaS Application Guardrails Draft v1 (February 2026)  
**Reviewed Against:** SecureByDesign steering files v1.2

---

## 1. Best Practice Validation

Each guardrail item from the PDF has been checked against:
- Azure Well-Architected Framework (Security pillar)
- CIS Microsoft Azure Foundations Benchmark v4.0
- Azure Security Benchmark v3
- OWASP Top 10 (2021)
- NIST CSF 2.0

### Identity & Access Management

| Guardrail | Best Practice? | Reference |
|---|---|---|
| Always use Managed Identities for Azure service auth | ✅ Yes | CIS Azure 9.x, Azure WAF SE:05 |
| Never embed credentials in code/config | ✅ Yes | OWASP A07, CIS Azure 9.x |
| Enable Entra ID authentication for all apps | ✅ Yes | Azure WAF SE:05, Zero Trust |
| Disable anonymous access unless approved | ✅ Yes | CIS Azure 9.4, Least Privilege |
| Function-level keys only when Entra ID not feasible | ✅ Yes | Azure Functions security docs |
| Store keys in Key Vault, rotate every 90 days | ✅ Yes | CIS Azure 8.x, NIST SC-12 |
| Separate keys per environment | ✅ Yes | Environment isolation principle |
| Least-privilege RBAC, custom roles when needed | ✅ Yes | CIS Azure 1.x, NIST AC-6 |
| Document all RBAC assignments | ✅ Yes | NIST AC-2, audit requirement |

### Network Security & DDoS Protection

| Guardrail | Best Practice? | Reference |
|---|---|---|
| App Gateway with WAF for public-facing apps | ✅ Yes | CIS Azure 6.x, Azure WAF SE:06 |
| Custom WAF rules per application | ✅ Yes | Azure WAF SE:06 |
| DDoS Protection Standard on VNets | ✅ Yes | Azure WAF SE:06, NIST SC-5 |
| WAF v2 for regional deployments | ✅ Yes | Azure recommendation (v2 adds autoscaling) |
| Bot Protection for public apps | ✅ Yes | OWASP Automated Threats |
| HTTP DDoS Ruleset in App Gateway WAF | ✅ Yes | Azure DDoS best practice |
| Rate limiting at multiple layers (APIM, identity, IP) | ✅ Yes | OWASP A04, Azure WAF SE:06 |
| IP restrictions in App Service networking | ✅ Yes | CIS Azure 9.x, defence in depth |
| Service Tags for Azure service communication | ✅ Yes | Azure networking best practice |
| Geo-filtering for known geographic boundaries | ✅ Yes | Azure WAF SE:06 |
| Block known malicious IPs via NSGs | ✅ Yes | NIST SC-7 |
| Max concurrent connections/requests per instance | ✅ Yes | Resilience best practice |
| Timeout values 30-60s for APIs | ✅ Yes | Azure WAF RE:07 |
| Circuit breaker patterns for downstream deps | ✅ Yes | Azure WAF RE:07, Polly/resilience patterns |
| Monitor connection pool exhaustion | ✅ Yes | Observability best practice |
| VNet Integration + Private Endpoints | ✅ Yes | CIS Azure 9.x, Zero Trust |
| Disable public network access when possible | ✅ Yes | CIS Azure 9.x |
| Azure Bastion for admin access | ✅ Yes | CIS Azure 7.x |

### Data Protection & Encryption

| Guardrail | Best Practice? | Reference |
|---|---|---|
| Encryption at rest (MMK minimum, CMK for sensitive) | ✅ Yes | CIS Azure 4.x, NIST SC-28 |
| TDE for Azure SQL | ✅ Yes | CIS Azure 4.x |
| Azure Disk Encryption for VMs | ✅ Yes | CIS Azure 7.x |
| Keys in Key Vault with access policies + audit | ✅ Yes | CIS Azure 8.x |
| HTTPS only (httpsOnly flag) | ✅ Yes | CIS Azure 9.3 |
| TLS 1.2 or higher, disable 1.0/1.1 | ✅ Yes | CIS Azure 9.x, Azure Security Benchmark |
| Certificate pinning for mobile apps | ⚠️ Conditional | Good practice but adds operational complexity; recommended for high-security mobile apps |
| Secure transfer for Storage Accounts | ✅ Yes | CIS Azure 3.1 |
| Confidential Computing for highly sensitive data | ⚠️ Conditional | Best practice for specific use cases (financial, healthcare); not universally required |
| Clear sensitive data from memory after use | ✅ Yes | OWASP secure coding, CWE-316 |


### Function Apps Specific

| Guardrail | Best Practice? | Reference |
|---|---|---|
| Function-level auth minimum for HTTP triggers | ✅ Yes | Azure Functions security docs |
| Additional auth via Entra ID or custom middleware | ✅ Yes | Defence in depth |
| Validate all input parameters and request bodies | ✅ Yes | OWASP A03 |
| HTTP method restrictions | ✅ Yes | OWASP API Security |
| Request size limits | ✅ Yes | OWASP A04, DoS prevention |
| APIM as gateway for additional security | ✅ Yes | Azure WAF SE:06 |
| Managed Identity for queue/topic connections | ✅ Yes | CIS Azure, Zero Trust |
| Poison message handling with dead-letter queues | ✅ Yes | Azure messaging best practice |
| Message TTL configuration | ✅ Yes | Resource management |
| Validate/sanitize message content | ✅ Yes | OWASP A03 |
| Idempotency for message processing | ✅ Yes | Azure WAF RE:07 |
| Session-enabled queues for ordered processing | ✅ Yes | Azure Service Bus best practice |
| Timer functions must be idempotent | ✅ Yes | Azure Functions best practice |
| Distributed locks for concurrent execution prevention | ✅ Yes | Azure WAF RE:07 |
| Validate blob content before processing | ✅ Yes | OWASP A03 |
| File type and size restrictions | ✅ Yes | OWASP file upload |
| Malware scanning for uploaded files | ✅ Yes | Defender for Storage |
| Event filtering for relevant events only | ✅ Yes | Performance + security |
| Appropriate retry policies | ✅ Yes | Azure WAF RE:07 |

### Logic Apps Specific

| Guardrail | Best Practice? | Reference |
|---|---|---|
| SAS authentication for HTTP triggers | ✅ Yes | Azure Logic Apps security |
| IP filtering for allowed callers | ✅ Yes | Defence in depth |
| Entra ID OAuth where possible | ✅ Yes | Zero Trust |
| JSON schema validation | ✅ Yes | OWASP A03 |
| Request throttling (sliding window) | ✅ Yes | DoS prevention |
| Managed Identity for Azure connectors | ✅ Yes | CIS Azure, Zero Trust |
| Connector credentials in Key Vault | ✅ Yes | CIS Azure 8.x |
| Least-privilege for service accounts | ✅ Yes | NIST AC-6 |
| Regular credential rotation | ✅ Yes | NIST IA-5 |
| Never store secrets in workflow parameters | ✅ Yes | OWASP A07 |
| Mark sensitive parameters as secure | ✅ Yes | Azure Logic Apps security |
| secureInput/secureOutput for sensitive actions | ✅ Yes | Azure Logic Apps security |
| Data retention policies | ✅ Yes | GDPR, data lifecycle |
| Disable run history for sensitive workflows | ✅ Yes | Data protection |

### Web Apps Specific

| Guardrail | Best Practice? | Reference |
|---|---|---|
| HTTPS Only setting enabled | ✅ Yes | CIS Azure 9.3 |
| HSTS with max-age ≥ 31536000 | ✅ Yes | OWASP, Mozilla Observatory |
| Preload directive for public sites | ✅ Yes | HSTS best practice |
| Redirect HTTP to HTTPS at platform level | ✅ Yes | CIS Azure 9.3 |
| Minimum TLS 1.2 | ✅ Yes | CIS Azure 9.x |
| Strong cipher suites only | ✅ Yes | Azure Security Benchmark |
| Disable remote debugging in production | ✅ Yes | CIS Azure 9.x |
| Use App Insights for production diagnostics | ✅ Yes | Azure WAF OE:07 |
| Client certificate auth for strong auth scenarios | ✅ Yes | mTLS best practice |
| Certificate revocation checking | ✅ Yes | PKI best practice |
| Secure, HttpOnly, SameSite cookies | ✅ Yes | OWASP session management |
| Session timeout 15-30 min for sensitive apps | ✅ Yes | CIS, NIST AC-12 |
| Regenerate session IDs after auth | ✅ Yes | OWASP A07 |
| Anti-forgery tokens for state-changing ops | ✅ Yes | OWASP A01 (CSRF) |
| Proper logout (invalidate sessions) | ✅ Yes | OWASP session management |
| Never transmit session IDs in URLs | ✅ Yes | OWASP A07 |

### Monitoring, Logging & Incident Response

| Guardrail | Best Practice? | Reference |
|---|---|---|
| Application Insights for all apps | ✅ Yes | Azure WAF OE:07 |
| Diagnostic settings to Log Analytics + Sentinel | ✅ Yes | CIS Azure 5.x |
| Log auth attempts, authz failures, input validation failures | ✅ Yes | OWASP Logging Cheat Sheet |
| Log suspicious patterns, config changes, RBAC changes | ✅ Yes | NIST AU-2 |
| Include timestamp, identity, source IP, correlation ID | ✅ Yes | OWASP Logging Cheat Sheet |
| Structured logging (JSON) with consistent schema | ✅ Yes | Azure WAF OE:07 |
| Never log passwords, keys, tokens, PII, secrets | ✅ Yes | OWASP A09, GDPR |
| Log sanitization for user-provided content | ✅ Yes | OWASP log injection prevention |

### Summary

**All 80+ guardrail items are validated as best practice.** Two items (certificate pinning, confidential computing) are conditional — appropriate for high-security scenarios but not universally mandatory. The PDF's recommendations are well-aligned with industry standards.


---

## 2. Gap Analysis — Current Coverage vs PDF Guardrails

### ✅ Already Covered (no changes needed)

These items are already addressed in the existing steering files:

| PDF Guardrail | Covered In | Notes |
|---|---|---|
| Managed Identities for service auth | `technical-steering-standards.md` (Machine Identity) | Explicit requirement |
| No credentials in code/config | `technical-steering-standards.md` (Secrets Management) | Prohibited list |
| Entra ID authentication | `technical-steering-standards.md` (Authentication) | Listed as provider |
| Least-privilege RBAC | `technical-steering-standards.md` (Authorization) | Core requirement |
| Private Endpoints for PaaS | `technical-steering-standards.md` (Zero Trust - Azure) | Explicit requirement |
| VNet Integration for compute | `technical-steering-standards.md` (Zero Trust - Azure) | Explicit requirement |
| WAF for public-facing apps | `technical-steering-standards.md` (Network Security) | Covered |
| DDoS Protection | `security-monitoring-standards.md` (Cross-Cloud Mapping) | Listed |
| Encryption at rest (CMK for sensitive) | `data-protection-standards.md` (Encryption) | Detailed per classification |
| TLS 1.3 (min 1.2) | `technical-steering-standards.md` (Data Security) | Covered |
| HTTPS enforced | `data-protection-standards.md` (In Transit) | Covered |
| Keys in Key Vault | `technical-steering-standards.md` (Secrets Management) | Covered |
| 90-day key rotation | `technical-steering-standards.md` (Secrets Management) | Covered |
| No secrets in env vars/code/VCS | `technical-steering-standards.md` (Secrets Management) | Prohibited list |
| JSON structured logging | `technical-steering-standards.md` (Observability) | Required |
| Correlation IDs | `technical-steering-standards.md` (Observability) | Required |
| No PII/secrets in logs | `technical-steering-standards.md` (Observability) | Required |
| Application Insights | `technical-steering-standards.md` (Observability) | Listed |
| Logs to Log Analytics + Sentinel | `security-monitoring-standards.md` | Mandatory |
| NSG Flow Logs | `security-monitoring-standards.md` | Mandatory |
| Azure Bastion for admin access | `security-monitoring-standards.md` (BeyondTrust) | Implied via PAM |

### ❌ Gaps — Not Currently Covered

These items from the PDF are **not addressed** in the current steering files:

| # | Gap | PDF Section | Impact |
|---|---|---|---|
| G1 | **App Gateway WAF v2 specifics** — Bot Protection, HTTP DDoS Ruleset, custom WAF rules per app | Network Security | High — no prescriptive WAF configuration guidance |
| G2 | **Rate limiting at multiple layers** — APIM, identity-based, IP-based, resource-based | Network Security | High — no rate limiting standards |
| G3 | **Geo-filtering/geo-blocking** for apps with known geographic boundaries | Network Security | Medium — no geo-restriction guidance |
| G4 | **Connection limits** — max concurrent connections, timeout values (30-60s), connection pool monitoring | Network Security | Medium — no connection management guidance |
| G5 | **Circuit breaker patterns** for downstream dependencies | Network Security | Medium — no resilience pattern guidance |
| G6 | **Function App HTTP trigger security** — auth levels, input validation, method restrictions, request size limits, APIM gateway | Function Apps | High — no Function App-specific guidance |
| G7 | **Function App queue/messaging security** — poison message handling, dead-letter queues, message TTL, idempotency, session-enabled queues | Function Apps | High — no messaging security guidance |
| G8 | **Function App timer trigger security** — idempotency, distributed locks, concurrent execution prevention | Function Apps | Medium — no timer trigger guidance |
| G9 | **Function App blob/event trigger security** — content validation, file type/size restrictions, malware scanning, event filtering, retry policies | Function Apps | High — no blob/event trigger guidance |
| G10 | **Logic App HTTP trigger security** — SAS auth, IP filtering, schema validation, request throttling | Logic Apps | High — no Logic App guidance at all |
| G11 | **Logic App connector security** — Managed Identity for connectors, credentials in Key Vault, least-privilege, credential rotation | Logic Apps | High — no Logic App guidance |
| G12 | **Logic App workflow parameter security** — secure parameters, Key Vault references, parameter validation | Logic Apps | Medium — no Logic App guidance |
| G13 | **Logic App data handling** — secureInput/secureOutput, run history controls, data retention, ISE for data residency | Logic Apps | High — no Logic App guidance |
| G14 | **Web App HSTS** — max-age ≥ 31536000, preload directive, HTTP→HTTPS redirect at platform level | Web Apps | Medium — HTTPS covered but not HSTS specifics |
| G15 | **Web App hardening** — disable remote debugging in prod, Always On + WAF combination, TLS cipher suite review | Web Apps | Medium — no Web App hardening checklist |
| G16 | **Client certificate authentication** — mTLS for APIs, certificate validation (subject, issuer, thumbprint), revocation checking | Web Apps | Medium — mTLS mentioned briefly but no implementation detail |
| G17 | **Session management** — secure/HttpOnly/SameSite cookies, 15-30 min timeout, session ID regeneration, anti-forgery tokens, proper logout, no session IDs in URLs | Web Apps | High — no session management standards |
| G18 | **API key management for Functions** — function-level vs admin-level, separate keys per environment | Function Apps | Low — partially covered by secrets management |
| G19 | **Disable anonymous access** unless explicitly approved | Identity | Low — implied but not explicit |
| G20 | **Security event logging specifics** — auth attempts, authz failures, input validation failures, suspicious patterns, anomalous requests | Monitoring | Medium — logging covered generically but not security-event-specific categories |
| G21 | **Log sanitization** for user-provided content (log injection prevention) | Monitoring | Medium — "no PII" covered but not log injection |
| G22 | **Data in use protection** — confidential computing, memory encryption, secure coding for memory dumps, clear sensitive data from memory | Data Protection | Low — conditional/advanced |
| G23 | **Malware scanning for uploaded files** (Defender for Storage) | Function Apps | Medium — not explicitly required |
| G24 | **IP restrictions in App Service networking** settings | Network Security | Low — implied by Private Endpoints but not explicit for hybrid scenarios |


---

## 3. Proposed Changes

### Change 1: New section in `project-rules-azure.md` — Azure PaaS Hardening

**Target file:** `.kiro/settings/project-rules-azure.md`  
**Action:** Populate the empty Azure-specific sections with PaaS guardrails  
**Gaps addressed:** G6, G7, G8, G9, G10, G11, G12, G13, G14, G15, G16, G17, G18, G19, G23

This is the primary change. The `project-rules-azure.md` file already has placeholder sections for Azure Functions, Entra ID, etc. These should be populated with the implementation-level guardrails from the PDF.

**Proposed content covers:**
- Entra ID / Authentication rules (disable anonymous, App Service Authentication)
- Azure Functions rules (HTTP triggers, queue/messaging, timer, blob/event triggers)
- Azure Logic Apps rules (HTTP triggers, connectors, parameters, data handling)
- Azure Web Apps rules (HSTS, remote debugging, client certs, session management)
- Azure Storage rules (malware scanning, secure transfer)

### Change 2: New section in `technical-steering-standards.md` — Application Resilience Patterns

**Target file:** `.kiro/settings/technical-steering-standards.md`  
**Action:** Add a "Resilience & Traffic Management" section under Network Security  
**Gaps addressed:** G1, G2, G3, G4, G5

**Proposed content covers:**
- WAF configuration standards (Bot Protection, DDoS Ruleset, custom rules)
- Rate limiting requirements (multi-layer: APIM, identity, IP)
- Geo-filtering policy
- Connection management (timeouts, max connections, pool monitoring)
- Circuit breaker pattern requirements
- Applies to both Azure and AWS

### Change 3: Update `security-monitoring-standards.md` — Security Event Logging Categories

**Target file:** `.kiro/settings/security-monitoring-standards.md`  
**Action:** Add application-level security event logging requirements  
**Gaps addressed:** G20, G21

**Proposed content covers:**
- Mandatory security event categories (auth attempts, authz failures, input validation, suspicious patterns)
- Required log fields (timestamp, identity, source IP, correlation ID, action, outcome)
- Log sanitization requirements (prevent log injection)
- What NOT to log (explicit prohibited list)

### Change 4: Update `data-protection-standards.md` — Data in Use

**Target file:** `.kiro/settings/data-protection-standards.md`  
**Action:** Add "Data in Use" subsection under Encryption  
**Gaps addressed:** G22

**Proposed content covers:**
- Confidential computing for highly sensitive data (conditional)
- Secure coding practices for memory handling
- Clear sensitive data from memory after use

### Change 5: Update `technical-steering-standards.md` — WAF Configuration Standards

**Target file:** `.kiro/settings/technical-steering-standards.md`  
**Action:** Expand the Network Security WAF row into prescriptive configuration  
**Gaps addressed:** G1, G24

**Proposed content covers:**
- Azure: App Gateway WAF v2 with Bot Protection + HTTP DDoS Ruleset
- Azure: IP restrictions as defence-in-depth alongside Private Endpoints
- AWS: AWS WAF managed rule groups (Bot Control, IP reputation)


---

## 4. AWS Equivalents

For each new Azure guardrail, the equivalent AWS guidance should be included to maintain cross-cloud parity:

| Azure Guardrail | AWS Equivalent |
|---|---|
| **App Gateway WAF v2 + Bot Protection** | AWS WAF with Bot Control managed rule group + AWS Shield Advanced |
| **HTTP DDoS Ruleset** | AWS WAF rate-based rules + AWS Shield Advanced automatic application layer DDoS mitigation |
| **Rate limiting (APIM)** | API Gateway throttling (per-method, per-client, usage plans) |
| **Geo-filtering** | AWS WAF geographic match conditions / CloudFront geo-restriction |
| **Connection limits & timeouts** | API Gateway timeout settings (29s max), ALB idle timeout, Lambda reserved concurrency |
| **Circuit breaker patterns** | Application-level (Polly/.NET, resilience4j/Java, custom middleware) — no native AWS service |
| **Function HTTP trigger auth** | Lambda function URLs with IAM auth, or API Gateway with Cognito/IAM authorizers |
| **Queue/messaging security** | SQS dead-letter queues, message retention, Lambda event source mapping with batch failure handling |
| **Timer trigger idempotency** | EventBridge scheduled rules → Lambda with DynamoDB conditional writes for distributed locks |
| **Blob/event trigger security** | S3 event notifications → Lambda with input validation, S3 Object Lambda for content filtering |
| **Malware scanning uploads** | Amazon GuardDuty Malware Protection for S3, or ClamAV in Lambda |
| **Logic App equivalents** | Step Functions with IAM execution roles, Secrets Manager for credentials, input validation in state machine definition |
| **Web App HSTS** | CloudFront response headers policy (Strict-Transport-Security), ALB redirect rules |
| **Disable remote debugging** | N/A (Lambda has no remote debug concept); for ECS/EC2: disable SSH, use SSM Session Manager |
| **Client certificate auth (mTLS)** | API Gateway mutual TLS, ALB mTLS, CloudFront origin access with client certs |
| **Session management** | Application-level (express-session, Django sessions) with DynamoDB/ElastiCache session store; Cognito token management |
| **Security event logging** | CloudWatch Logs with structured JSON, custom metrics for auth failures, CloudWatch Logs Insights queries |
| **Log sanitization** | Application-level log filtering; CloudWatch Logs data protection policies for PII masking |
| **IP restrictions** | Security groups, API Gateway resource policies, CloudFront WAF IP sets |

### AWS-Specific Additions (no Azure equivalent needed)

| AWS Guardrail | Rationale |
|---|---|
| Lambda reserved concurrency to prevent noisy-neighbour DoS | Azure Functions has per-app scaling limits natively |
| API Gateway usage plans with API keys for third-party consumers | Azure APIM subscription keys serve same purpose |
| S3 Object Lock for immutable audit logs | Azure Blob immutable storage already in data-protection-standards |
| Lambda function URL auth type must be `AWS_IAM` (never `NONE` for internal) | Azure Function auth levels serve same purpose |


---

## 5. Recommended File Changes — Detailed

### 5.1 `project-rules-azure.md` — Populate Azure PaaS Sections

Replace the empty placeholder sections with:

**Entra ID / Authentication:**
- Always enable App Service Authentication (EasyAuth) for Web Apps and Function Apps
- Disable anonymous access unless explicitly approved and documented in ADD Section 2 (Architecture Decisions)
- Use Managed Identity for all service-to-service auth — never client secrets
- For Function Apps: use function-level keys only when Entra ID is not feasible; store in Key Vault; rotate every 90 days; separate keys per environment

**Azure Functions:**
- HTTP Triggers: minimum function-level auth; add Entra ID or APIM gateway for public endpoints; validate all inputs; restrict HTTP methods; set request size limits
- Queue/Service Bus: use Managed Identity for connections; implement dead-letter queues for poison messages; set message TTL; validate/sanitize message content; implement idempotency; use session-enabled queues for ordered processing
- Timer Triggers: ensure idempotency; use distributed locks (Blob leases or Cosmos DB) to prevent concurrent execution; monitor for unexpected executions; implement circuit breakers for external dependencies
- Blob/Event Grid: validate blob content before processing; enforce file type and size restrictions; enable Defender for Storage malware scanning; use Managed Identity for Storage access; implement event filtering; set retry policies

**Azure Logic Apps:**
- HTTP Request Triggers: enable SAS authentication; implement IP filtering; add Entra ID OAuth where possible; validate schemas using JSON schema validation action; implement request throttling (sliding window)
- Connectors: use Managed Identity for Azure service connectors; store credentials in Key Vault (not Logic App parameters); use API connections with Entra ID auth; implement least-privilege; rotate credentials regularly
- Workflow Parameters: never store secrets in parameters; mark sensitive parameters as `securestring`; reference secrets from Key Vault; validate parameter inputs at workflow start
- Data Handling: set `secureInput`/`secureOutput` to true for sensitive actions; implement data retention policies; disable run history for highly sensitive workflows

**Azure Web Apps:**
- Always enable HTTPS Only; implement HSTS with `max-age=31536000`; include `preload` directive for public sites; redirect HTTP→HTTPS at platform level
- Set minimum TLS version to 1.2; disable TLS 1.0/1.1; review cipher suites against current best practice quarterly
- Disable remote debugging in production; enable only temporarily in non-prod with IP restriction; use Application Insights for production diagnostics
- Enable client certificate authentication for APIs requiring strong auth; validate certificate subject, issuer, and thumbprint; implement revocation checking
- Session management: use Secure, HttpOnly, SameSite cookies; set timeout 15-30 minutes for sensitive apps; regenerate session IDs after authentication; use anti-forgery tokens for state-changing operations; implement proper logout; never transmit session IDs in URLs

**Azure Storage:**
- Enable Defender for Storage for malware scanning on blob uploads
- Enforce secure transfer required (`supportsHttpsTrafficOnly`)
- Use Private Endpoints; disable public blob access

### 5.2 `technical-steering-standards.md` — New "Resilience & Traffic Management" Section

Add after the Network Security section:

**WAF Configuration (both clouds):**
- Azure: App Gateway WAF v2 with OWASP 3.2 ruleset + Bot Protection + HTTP DDoS Ruleset; custom rules per application
- AWS: AWS WAF with Core Rule Set + Bot Control + IP Reputation managed rule groups; custom rules per application
- Review and tune WAF rules monthly (false positive reduction)

**Rate Limiting:**
- Implement rate limiting at API gateway layer (APIM / API Gateway)
- Define limits based on: authenticated identity, source IP, and resource
- Separate limits for authenticated vs unauthenticated requests
- Return `429 Too Many Requests` with `Retry-After` header

**Geo-Filtering:**
- If application has known geographic boundaries, implement geo-blocking at WAF/CDN layer
- Document allowed geographies in ADD
- Azure: App Gateway WAF geo-match conditions or Front Door geo-filtering
- AWS: CloudFront geo-restriction or WAF geographic match

**Connection Management:**
- Set HTTP request/response timeouts: 30-60 seconds for synchronous APIs
- Configure maximum concurrent connections per instance
- Monitor connection pool utilisation; alert at 80% capacity
- Implement circuit breaker pattern for all downstream dependencies (Polly, resilience4j, or equivalent)
- Circuit breaker states: Closed → Open (after N failures) → Half-Open (probe) → Closed

**IP Restrictions (defence in depth):**
- Even with Private Endpoints, configure App Service/Function App IP restrictions as additional layer
- Use Service Tags for Azure-to-Azure communication
- Block traffic from known malicious IP ranges via NSG deny rules

### 5.3 `security-monitoring-standards.md` — Application Security Event Logging

Add a new subsection under the existing logging guidance:

**Application Security Events (mandatory for all applications):**

| Category | What to Log |
|---|---|
| Authentication | All login attempts (success + failure), MFA challenges, token refresh, session creation/destruction |
| Authorization | All access denied events, privilege escalation attempts, RBAC changes |
| Input Validation | All validation failures, malformed requests, schema violations |
| Suspicious Activity | Anomalous request patterns, brute force indicators, credential stuffing patterns |
| Configuration | Security setting changes, key rotation events, certificate changes |
| Data Access | Bulk data access, export operations, cross-boundary data movement |

**Required Fields:** timestamp (ISO 8601), user identity, source IP, correlation ID, action performed, outcome (success/failure), resource affected

**Log Sanitization:**
- Sanitize all user-provided content before logging (prevent log injection via newlines, control characters)
- Use parameterized logging (structured fields, not string concatenation)
- Strip or encode special characters in user input before including in log messages

**Prohibited in Logs:**
- Passwords, API keys, session tokens, bearer tokens
- Credit card numbers (mask to last 4 digits if needed)
- PII unless absolutely necessary and encrypted
- Connection strings, secrets, encryption keys
- Full request/response bodies containing sensitive data

### 5.4 `data-protection-standards.md` — Data in Use

Add after the "In Transit" subsection:

**Data in Use (conditional — for Customer Sensitive and Secret data):**
- Consider Azure Confidential Computing (DCsv3/DCdsv3 VMs, confidential containers) for processing highly sensitive data where threat model identifies memory-based attacks
- Implement secure coding practices to prevent memory dumps containing sensitive data
- Clear sensitive data from memory immediately after use (zero buffers, use `SecureString` / `memset_s` equivalents)
- Do not cache decrypted secrets longer than necessary
- Use hardware security modules (Key Vault Premium / CloudHSM) for cryptographic operations on Secret-classified data

### 5.5 `project-rules.md` (AWS) — Equivalent Additions

Add to the existing AWS project rules:

**Lambda Security:**
- Lambda function URLs must use `AWS_IAM` auth type for internal services (never `NONE`)
- Use API Gateway with Cognito/IAM authorizers for public-facing Lambda endpoints
- Set reserved concurrency to prevent single-function DoS affecting account limits
- Validate all event inputs regardless of trigger source (API Gateway, SQS, S3, EventBridge)
- Implement dead-letter queues for async invocations
- Use Lambda Powertools for structured logging, tracing, and input validation

**API Gateway Security:**
- Enable throttling: per-method and per-client rate limits
- Use usage plans with API keys for third-party consumers
- Set integration timeout appropriately (max 29 seconds)
- Enable request validation (body, parameters, headers)
- Implement WAF with Bot Control + IP Reputation rule groups

**Step Functions (Logic App equivalent):**
- Use IAM execution roles scoped to minimum required actions
- Store credentials in Secrets Manager (not in state machine definition)
- Validate inputs at state machine entry
- Enable CloudWatch Logs for execution history
- Implement error handling with retry + catch patterns

**Session Management (application-level):**
- Use DynamoDB or ElastiCache for session storage (not local filesystem)
- Set session cookies: Secure, HttpOnly, SameSite=Strict
- Session timeout: 15-30 minutes for sensitive applications
- Regenerate session ID after authentication
- Implement CSRF protection (anti-forgery tokens)


---

## 6. Summary of Changes

| # | File | Change Type | Scope |
|---|---|---|---|
| 1 | `project-rules-azure.md` | Populate empty sections | ~120 lines of Azure PaaS guardrails |
| 2 | `technical-steering-standards.md` | New section | ~50 lines: Resilience & Traffic Management |
| 3 | `security-monitoring-standards.md` | New subsection | ~40 lines: Application Security Event Logging |
| 4 | `data-protection-standards.md` | New subsection | ~10 lines: Data in Use |
| 5 | `project-rules.md` (AWS) | New sections | ~60 lines: Lambda, API Gateway, Step Functions, Session Management |

### Risk Assessment

- **No existing standards are contradicted** — all changes are additive
- **No breaking changes** — existing projects remain compliant
- **Two conditional items** (certificate pinning, confidential computing) are marked as conditional rather than mandatory
- **PDF recommendation for TLS 1.2** is already exceeded by our standard (TLS 1.3) — we keep TLS 1.3 as the standard with 1.2 as minimum for legacy

### Items NOT Recommended for Inclusion

| PDF Item | Reason for Exclusion |
|---|---|
| ISE (Integration Service Environment) for Logic Apps | ISE is being retired by Microsoft (August 2024 announcement). Standard Logic Apps with VNet integration is the replacement. |
| Azure Disk Encryption for VMs | Already covered implicitly; our serverless-first mandate means VMs are rare and require ARB approval |

---

## 7. Next Steps

1. **You review this document** — confirm the proposed changes are acceptable
2. **I apply the approved changes** to the steering files
3. **Optional:** Update `docs/compliance/control-standard-mapping.csv` with new control IDs for the PaaS guardrails

---

**End of Review**
