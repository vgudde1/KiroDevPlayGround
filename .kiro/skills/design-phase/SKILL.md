---
name: design-phase
description: Generate all design phase deliverables for a new solution. Use when starting a new project, creating architecture documents, running a design phase, or generating design docs.
---

## Mandatory Deliverables

Complete each in order. Do not skip any. Confirm each exists before proceeding to the next.

1. **Architecture Design Document (ADD)** — `docs/architecture/ADD-{project}.md` (includes Architecture Decisions as Section 2)
2. **STRIDE Threat Model** — `docs/security/STRIDE-{project}.md`
3. **DREAD Risk Assessment** — `docs/security/DREAD-{project}.md`
4. **C4 Architecture Diagrams** — Context, Container, Component in ADD or separate file
5. **UI/UX Design Document** — `docs/UI-UX-DESIGN.md` (skip only if no user-facing UI)
6. **Deployment Prerequisites Guide** — `docs/DEPLOYMENT-PREREQUISITES.md`
7. **Deployment Checklist** — `docs/DEPLOYMENT-CHECKLIST.md`
8. **Observability Summary** — `docs/OBSERVABILITY-SUMMARY.md`
9. **Data Model Document** — `.kiro/steering/data-contract.md` (entity field mapping, config mapping, API routes)
10. **Operations & Recovery Guide** — `docs/OPERATIONS-RECOVERY-GUIDE.md`
11. **Agent Job Specification** — `docs/AGENT-JOB-SPEC.md` (only if agentic solution)
12. **Correctness Properties** — `docs/CORRECTNESS-PROPERTIES.md`

## ADD Must Include

- Solution overview and business context
- When making architecture decisions, check `.kiro/patterns/` for applicable guidance (patterns are advisory, not mandatory)
- Data classification for all entities (per `data-protection-standards.md`)
- Encryption requirements (KMS key type per classification)
- Mandatory security services (per `security-monitoring-standards.md`)
- Cost estimate (monthly, by scenario)
- Non-functional requirements (latency, availability, RPO/RTO)
- Open Questions & Risks section (no empty templates)
- Error handling strategy (HTTP status mapping, per-layer patterns, retry/idempotency)
- Testing strategy (correctness properties, property-based testing, edge case generators)

## Correctness Properties Must Include

- One formal property per core business rule (e.g., "For any input X, the system SHALL produce Y if and only if Z")
- Each property references the requirement(s) it validates
- Properties cover: validation logic, authorisation rules, state transitions, calculations, filtering/sorting invariants
- Edge cases explicitly enumerated (boundary values, empty sets, zero/null, Unicode, max cardinality)
- Library recommendation for property-based testing (Hypothesis for Python, fast-check for TypeScript)

## STRIDE Must Cover

- All trust boundaries (user→frontend, frontend→API, API→database, API→external)
- Authentication and authorisation threats
- Data in transit and at rest
- AI/ML specific threats if agentic (per `ai-ml-security-standards.md`)

## DREAD Must Score

- Every threat identified in STRIDE
- Score each: Damage, Reproducibility, Exploitability, Affected Users, Discoverability
- Prioritise mitigations by total DREAD score

## Data Contract Must Include

- Entity field mapping (DB field → API field → Frontend type) with exact name matching
- Configuration/environment variable mapping (infra → backend)
- API route mapping (infra route → handler → frontend call)
- Authentication contract (token type, claim paths, callback URLs)
- Pagination contract (one shape, used everywhere)
- Classification column on every field

## ADD Section 2 (Architecture Decisions) Must Include

- Individual decision records only for decisions where genuine alternatives were evaluated (not for standards-mandated choices)
- Each decision: Problem Statement, Decision, Alternatives Considered (table with pros/cons/why rejected), Consequences
- **Appendix A: Standards-Driven Decisions** — a table at the end of the ADD listing all technology choices mandated by steering standards (area, choice, governing standard, rationale). This prevents decision record bloat while maintaining full traceability.

## Gate: Design Phase Complete

Before marking the design phase done, verify:

- [ ] All applicable deliverables exist in `docs/`
- [ ] STRIDE covers all trust boundaries identified in C4 diagrams
- [ ] DREAD scores every STRIDE threat
- [ ] Data contract has classification column on every field
- [ ] Data contract has validation rule and error message on every user-input field
- [ ] Open Questions section is populated (not empty template)
- [ ] Cost estimate present in ADD
- [ ] Security baseline module referenced in ADD infrastructure section
- [ ] ADD Section 2 documents any deviation from `technical-steering-standards.md`
- [ ] ADD includes Appendix A: Standards-Driven Decisions with governing standard reference per choice
- [ ] NIST 800-207 ZTA tenets addressed in ADD (network, identity, device, workload trust boundaries)
- [ ] Error handling strategy documents HTTP status mapping and per-layer patterns
- [ ] Correctness properties exist with one property per core business rule
- [ ] Testing strategy specifies property-based testing library and edge case generators

## If asked to skip a deliverable

Refuse unless the deliverable is explicitly marked as conditional (items 6 and 12). State which deliverable is missing and why it is required.
