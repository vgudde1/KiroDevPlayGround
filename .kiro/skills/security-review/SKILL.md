---
name: security-review
description: Run security review checklist before deployment, PR merge, or release. Use when reviewing security, preparing for deployment, checking compliance, or validating security controls.
---

## When to Run This Review

- Before merging any PR that touches auth, IAM, KMS, WAF, or Dockerfile
- Before deploying to staging or production
- After adding a new API endpoint
- After adding a new data entity with PII/sensitive fields

## Security Checklist

Complete every item. Mark each as pass/fail/not-applicable.

### Authentication & Authorisation

- [ ] All non-public endpoints enforce authentication
- [ ] Token type correct (id_token vs access_token per auth contract)
- [ ] Role-based access enforced at handler level (not just API Gateway)
- [ ] OAuth callback URLs match between infra and frontend config
- [ ] No hardcoded credentials or API keys in code
- [ ] Frontend enforces login before rendering protected UI (unauthenticated visit → redirect to IdP)
- [ ] Frontend auth module is the single source of token retrieval (no raw sessionStorage/localStorage access elsewhere)
- [ ] Token included on all frontend API calls (verify API client uses auth module)

### Data Protection

- [ ] All fields classified (per `data-protection-standards.md`)
- [ ] Customer Sensitive fields encrypted with customer-managed KMS key
- [ ] Commercially Sensitive fields encrypted with commercially-sensitive KMS key
- [ ] PII not logged (check CloudWatch log statements)
- [ ] PII not returned in list endpoints (only detail endpoints where needed)
- [ ] Data at rest encrypted (DynamoDB, S3, RDS — all use KMS)
- [ ] Data in transit encrypted (TLS 1.2+ enforced)

### Infrastructure

- [ ] Security baseline module included in Terraform
- [ ] No public S3 buckets (unless explicitly required and documented)
- [ ] No open security groups (0.0.0.0/0 ingress)
- [ ] KMS key policies use condition-based access (not bare root principal)
- [ ] GuardDuty all protections enabled
- [ ] VPC endpoints configured for AWS service access (prod)
- [ ] WAF configured on public-facing endpoints (prod)

### Zero Trust Architecture (NIST SP 800-207)

- [ ] No implicit trust between services (all calls authenticated via IAM roles/Managed Identities)
- [ ] Network location does not grant trust (private subnets + endpoints, not network ACLs alone)
- [ ] Access decisions use multiple signals (identity + context + device posture where applicable)
- [ ] All traffic encrypted regardless of network segment (TLS 1.3 east-west)
- [ ] Micro-segmentation applied (per-service security groups/NSGs, not shared)
- [ ] Continuous verification (token expiry ≤ 1 hour, re-authentication on sensitive operations)

### API Security

- [ ] CORS configured correctly (gateway responses for 4XX/5XX)
- [ ] Input validation on all user-supplied parameters
- [ ] Rate limiting configured (WAF or API Gateway throttling)
- [ ] No sensitive data in URL query parameters
- [ ] Pagination uses cursor (not offset) to prevent enumeration

### Pipeline Security

- [ ] No secrets in code (gitleaks clean)
- [ ] No critical/high CVEs in dependencies (Trivy clean)
- [ ] No critical/high IaC misconfigurations (Checkov clean)
- [ ] GitHub Actions pinned to commit SHA (not tags)
- [ ] CODEOWNERS covers security-sensitive paths

### Threat Model Alignment

- [ ] STRIDE threat model covers this change
- [ ] New trust boundaries identified and documented
- [ ] DREAD scores updated if new threats introduced
- [ ] Mitigations implemented for high-scoring threats

### Flow Completeness (Cross-Layer)

- [ ] Auth flow works end-to-end: unauthenticated browser → login → callback → token stored → API calls succeed
- [ ] Every status transition in the data contract has code that triggers it (no orphaned states)
- [ ] Async triggers exist: if frontend starts a background process, the trigger code (not just the job) is implemented
- [ ] CORS: API Gateway has gateway responses (4XX/5XX) with CORS headers AND OPTIONS methods on all resources
- [ ] Error responses from API reach the frontend (not silently swallowed by missing CORS)

## If Any Item Fails

Do not proceed with deployment. Document:
1. Which check failed
2. The specific finding
3. Remediation plan with owner and timeline
4. Whether a security exception is needed (requires Security Architect approval + architecture decision in ADD)

## Severity-Based Response

| Finding Severity | Action |
|---|---|
| Critical | Block immediately. Fix before any deployment. |
| High | Block deployment. Fix within 7 days. |
| Medium | Warn. Fix within 30 days. Track in backlog. |
| Low | Log. Fix within 90 days. |
