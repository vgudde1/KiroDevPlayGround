# Requirements — {PROJECT_NAME}

**Version:** 1.0  
**Last Updated:** {DATE}  
**Owner:** {PRODUCT_OWNER}  
**Status:** Draft | Approved | Superseded

---

## Business Context

{Brief description of the business problem this solution addresses.}

---

## Functional Requirements

| ID | Requirement | Priority | Acceptance Criteria |
|---|---|---|---|
| FR-001 | | Must | |
| FR-002 | | Must | |
| FR-003 | | Should | |
| FR-004 | | Could | |

**Priority key:** Must (launch blocker) | Should (expected) | Could (nice-to-have) | Won't (out of scope)

---

## Non-Functional Requirements

### Performance

| ID | Requirement | Target |
|---|---|---|
| NFR-P01 | Response time (p95) | < 200ms |
| NFR-P02 | Throughput | > X req/sec |
| NFR-P03 | Concurrent users | X |

### Availability & Resilience

| ID | Requirement | Target |
|---|---|---|
| NFR-A01 | Uptime SLA | 99.9% |
| NFR-A02 | RTO | < X hours |
| NFR-A03 | RPO | < X minutes |

### Security & Compliance

| ID | Requirement | Notes |
|---|---|---|
| NFR-S01 | Data classification | {public/unclassified/commercially sensitive/customer sensitive/secret} |
| NFR-S02 | Compliance frameworks | {GDPR, SOC 2, PCI DSS — reference project-config.yaml} |
| NFR-S03 | Authentication | {OAuth 2.0 / OIDC} |
| NFR-S04 | Data residency | {eu-west-2 / uksouth} |

### Scale

| ID | Requirement | Target |
|---|---|---|
| NFR-SC01 | Expected users | X |
| NFR-SC02 | Data volume | X GB/month |
| NFR-SC03 | Growth rate | X% per year |

---

## Constraints

- **Budget:** ${MONTHLY_BUDGET}/month (from project-config.yaml)
- **Timeline:** Target launch {DATE}
- **Technology:** Per technical-steering-standards.md (exceptions require architecture decision in ADD)
- **Team:** {Available team size and skills}

---

## Dependencies

| Dependency | Owner | Status | Risk if Delayed |
|---|---|---|---|
| | | Pending / Resolved | |

---

## Out of Scope

- {Explicitly list what this solution does NOT do}

---

## Stakeholders

| Role | Name | Interest |
|---|---|---|
| Product Owner | | Requirements approval |
| Tech Lead | | Technical delivery |
| Security | | Security review |
| FinOps | | Budget approval |

---

## Change Log

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | {DATE} | {AUTHOR} | Initial requirements |
