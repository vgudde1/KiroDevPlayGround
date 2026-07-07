# Full-Stack Build Order Standards

**Version:** 2.1
**Last Updated:** May 2, 2026
**Owner:** Architecture Team

---

## Overview

Mandatory build sequence for all new full-stack solutions (frontend + backend + infrastructure). Prevents the class of integration errors where generated or scaffolded code uses assumed data shapes that don't match the actual API.

**Root cause this addresses:** When frontend, backend, and infrastructure are built independently, field names, configuration keys, API paths, auth callback URLs, and pagination shapes diverge silently. These mismatches only surface at runtime after deployment — causing a costly debug cycle.

**Solution:** Define the data contract first, then build each layer against it with verification gates.

---

## Phase 1: Data Contract (Mandatory — Do Before Any Code)

Before writing any infrastructure, backend, or frontend code, produce a **contract table** that maps every field across all layers. This is the single source of truth.

### 1.1 Entity Field Mapping

For each entity, map the field name at every layer. Names must match exactly — no aliases, no abbreviations, no casing changes.

```markdown
| Database Field | API Response Field | Frontend Type Field | Classification | Notes |
|---|---|---|---|---|
| (internal key) | (stripped) | — | — | Internal keys not exposed in API |
| siteId | siteId | siteId: string | Unclassified | Exact match required |
| siteName | siteName | siteName: string | Unclassified | NOT `name` — no aliases |
| contactEmail | contactEmail | contactEmail: string | **Customer Sensitive** | Encrypted at rest (CMK) |
| commentCount | commentCount | commentCount?: number | Unclassified | Denormalised count for list views |
```

**Rules:**
- The API response field name IS the database field name (after stripping internal keys). No renaming.
- **Every field must have a classification** (public/unclassified/commercially sensitive/customer sensitive/secret) per `~/.kiro/settings/data-protection-standards.md`. Fields containing PII must be marked Customer Sensitive and encrypted with customer-managed keys.
- The frontend type field name IS the API response field name. No UI-friendly aliases (`name` instead of `siteName`).
- List endpoints return flat items with denormalised counts. Detail endpoints return nested arrays. Document which is which.

### 1.2 Configuration / Environment Variable Mapping

Map every configuration value from infrastructure to application code. The key names must match character-for-character.

```markdown
| Infrastructure Config Key | Backend Config Key | Value Source |
|---|---|---|
| MAIN_TABLE_NAME | MAIN_TABLE_NAME | Database table/collection name |
| EXPORTS_BUCKET | EXPORTS_BUCKET | Storage bucket name |
| AUTH_POOL_ID | AUTH_POOL_ID | Identity provider ID |
```

### 1.3 API Route Mapping

Map every API route from infrastructure to backend handler to frontend call. Every route must exist at all three layers.

```markdown
| Infrastructure Route | Method | Backend Handler | Frontend API Call |
|---|---|---|---|
| /v1/sites | GET | entries.list_sites | getSites() |
| /v1/admin/dropdowns | GET | admin.get_dropdowns | getDropdowns({ domainId }) |
| /v1/entries/search | GET, POST | search.handler | searchEntries(params) |
```

**Rules:**
- If the frontend sends GET, the infrastructure and backend must accept GET (not just POST).
- If a route is used by non-admin users (e.g., reading dropdown values), the backend must not restrict it to admin roles.

### 1.4 Authentication Contract

```markdown
| Item | Value |
|---|---|
| Auth callback URL path | /login/callback |
| Frontend redirect_uri | {origin}/login/callback |
| Token type in Authorization header | id_token / access_token (specify which) |
| Role/group claim path | (provider-specific claim name) |
| Token lifetime | (e.g., 1 hour) |
```

### 1.5 Pagination Contract

Choose ONE pagination shape and use it everywhere — backend, frontend types, and API responses.

```markdown
| Field | Type | Description |
|---|---|---|
| items | T[] | Result array |
| cursor | string? | Opaque cursor for next page (null if last page) |
| count | number | Items in this page |
```

**Rule:** Do not mix cursor-based (`lastKey`/`cursor`) and offset-based (`page`/`total`/`hasMore`) pagination. Pick one based on the database and use it consistently.

### 1.6 Reference Data / Lookup Mapping

Map every dropdown, enum, or reference data key between seed data and frontend lookups.

```markdown
| Seed Data Key | Frontend Lookup Key | Values |
|---|---|---|
| subjects | subjects | Set Point Change, Chemical Delivery, ... |
| eventCategories | eventCategories | Chemical Delivery, Contractor Arrival, ... |
| parameters | parameters | Flow Rate, pH Level, ... |
```

**Rule:** Names must match exactly. Singular vs plural (`subject` vs `subjects`) causes silent empty dropdowns.

### Verification Checklist

- [ ] Every database field name appears identically in the API response
- [ ] Every API response field name appears identically in the frontend type definition
- [ ] Every infrastructure config key matches the backend config key character-for-character
- [ ] Every infrastructure route has a matching backend handler AND frontend API call
- [ ] Auth callback URL matches between identity provider config and frontend redirect
- [ ] Pagination shape is identical across backend response, frontend type, and API docs
- [ ] Every seed data lookup key matches the frontend lookup key exactly
- [ ] **Every field has a classification (public/unclassified/commercially sensitive/customer sensitive/secret)**
- [ ] **PII fields identified and marked as Customer Sensitive**

---

## Phase 1b: CI/CD Pipeline Validation

Configure and validate the secure pipeline before writing application code. Every commit after this phase must pass CI.

**Required files (from SecureByDesign template):**
- `.github/workflows/ci.yml` — project-specific CI (tests, build, IaC scan, SCA, secrets scan) with `workflow_call` trigger
- `.github/workflows/deploy.yml` — deploy pipeline (CI → dev → smoke test → staging → DAST → production with approval)
- `.github/workflows/codeql.yml` — SAST scanning (language matrix set for this project)
- `.github/workflows/security-scan.yml` — reusable security scan workflow
- `.github/workflows/container-scan.yml` — container image scan + SBOM generation
- `.github/workflows/dast-scan.yml` — OWASP ZAP (called post-deploy to staging)
- `.github/workflows/weekly-security.yml` — scheduled full DAST scan
- `.github/workflows/dependabot-auto-merge.yml` — auto-merge patch updates
- `.github/workflows/design-automation.yml` — design validation + task generation
- `.github/dependabot.yml` — dependency update configuration
- `CODEOWNERS` — security-sensitive paths require security team review
- `.github/scripts/validate_controls.py` — control-standard-mapping validation
- `docs/compliance/control-standard-mapping.csv` — machine-readable control mapping

**Key principles:**
- All third-party GitHub Actions must be pinned to full commit SHA (not tags)
- SHA values must be verified against the GitHub API before use — never fabricate or assume
- For annotated tags (API returns `type: tag`), dereference to the underlying commit SHA
- Every workflow must have `permissions: {}` at workflow level with per-job grants (least privilege)
- No long-lived credentials (AWS access keys, Azure client secrets) — use OIDC federation only
- `CODEOWNERS` must cover `.github/workflows/` requiring security team review
- No `pull_request_target` with checkout of PR head (prevents pwn requests)
- `ci.yml` must include `workflow_call:` trigger so `deploy.yml` can call it as a prerequisite
- When calling a reusable workflow that needs write permissions, the caller must declare those permissions on the calling job (GitHub does not inherit from the reusable workflow)
- Deploy pipeline must gate: CI passes → dev deploys → smoke test passes → staging deploys → DAST runs → production requires manual approval

**Local validation (run before every commit to workflow files):**

| Check | Command | Pass Criteria |
|---|---|---|
| Workflow lint | `actionlint` | Exit 0, no errors |
| SHA pinning | `grep -rh "uses:.*@v[0-9]" .github/workflows/` | No output (zero unpinned) |
| SHA verification | Verify each SHA via `https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}` | All match |
| Permissions | `grep -L "^permissions:" .github/workflows/*.yml` | No output (all have permissions) |
| No credentials | `grep -rl "AWS_ACCESS_KEY_ID\|AWS_SECRET_ACCESS_KEY" .github/workflows/` | No output |
| YAML validity | `python3 -c "import yaml; ..."` for all `.yml` files | No parse errors |
| Control validation | `python3 .github/scripts/validate_controls.py` | Exit 0, PASS |

**SHA verification process (per project-rules.md):**
1. Query: `curl -s https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}`
2. If response `object.type` is `commit` → use `object.sha` directly
3. If response `object.type` is `tag` (annotated) → dereference: `curl -s https://api.github.com/repos/{owner}/{repo}/git/tags/{sha}` → use `object.sha` from that response
4. Compare against the SHA in the workflow file — must match exactly

**Verification:**
- [ ] `actionlint` passes with zero errors
- [ ] Zero unpinned action references (no `@v1`, `@v2`, etc.)
- [ ] All SHA values verified against GitHub API (not fabricated)
- [ ] Every workflow has explicit `permissions` block
- [ ] No long-lived credentials in any workflow
- [ ] `CODEOWNERS` covers `.github/workflows/`
- [ ] `validate_controls.py` passes
- [ ] All YAML files parse without errors
- [ ] `dependabot.yml` configured for project ecosystems

---

## Phase 2: Infrastructure

Build and deploy infrastructure with placeholder application code. Verify all resources exist and connect before writing application logic.

**Key principles:**
- Use the correct resource types for your provider (verify against provider docs, not memory)
- Credentials and temporary passwords must meet the configured policy requirements
- CDN/proxy origin configuration must be compatible with storage access controls
- Nested or self-referencing resource loops cause dependency cycles — flatten into explicit levels
- Application roles need permissions for ALL stores they write to (including audit/logging stores)
- Event/stream processor roles need read permissions on the source stream
- **Deploy security baseline module** (AWS: GuardDuty, Security Hub, Config, CloudTrail, Inspector, Macie; Azure: Defender for Cloud, Azure Policy, Activity Log, Sentinel) per `~/.kiro/settings/security-monitoring-standards.md`
- **Deploy private networking** (AWS: VPC endpoints for all services from private subnets; Azure: Private Endpoints for all PaaS services) per `~/.kiro/settings/technical-steering-standards.md`
- **Create encryption keys** per data classification level (AWS: KMS CMKs; Azure: Key Vault keys) per `~/.kiro/settings/data-protection-standards.md`
- **IAM roles / Managed Identities per function/task** — no shared roles, least privilege, no wildcard resources per `~/.kiro/settings/technical-steering-standards.md`
- **NIST 800-207 Zero Trust** — no implicit trust between services; all communication authenticated regardless of network location; per-service micro-segmentation per `~/.kiro/settings/technical-steering-standards.md`
- **Configure pipeline security** — add CODEOWNERS file, environment protection rules, security scanning workflows per `~/.kiro/settings/secure-pipeline-standards.md`
- **Deploy budget control** — deploy `modules/budget-control/` (AWS) or `modules/azure-budget-control/` (Azure) with `monthly_budget_limit` from the ADD Cost Analysis Budget Control Parameters

**Verification:**
- [ ] Infrastructure deploys without errors
- [ ] CDN serves a test page from storage (no access denied)
- [ ] Auth provider login redirects correctly to the configured callback URL
- [ ] All application functions exist (even with placeholder code)
- [ ] **AWS: Security services deployed (GuardDuty, Security Hub, Config, CloudTrail, Inspector enabled)**
- [ ] **Azure: Security services deployed (Defender for Cloud, Azure Policy, Activity Log diagnostics, Sentinel enabled)**
- [ ] **AWS: VPC endpoints configured for AWS services**
- [ ] **Azure: Private Endpoints configured for PaaS services**
- [ ] **Encryption keys created per classification level (KMS CMKs / Key Vault keys)**
- [ ] **CODEOWNERS file in place, pipeline security gates active**
- [ ] **Budget control deployed with monthly_budget_limit matching ADD**
- [ ] **GitHub Actions OIDC configured for target cloud (no long-lived access keys/secrets)**
- [ ] **NIST 800-207 ZTA: All service-to-service communication authenticated (IAM roles/Managed Identities, no implicit trust)**
- [ ] **NIST 800-207 ZTA: No public service endpoints except API Gateway/Front Door/ALB**
- [ ] **NIST 800-207 ZTA: VPC endpoints (AWS) / Private Endpoints (Azure) for all PaaS service access**
- [ ] **NIST 800-207 ZTA: Per-service security groups/NSGs (micro-segmentation, not shared)**

---

## Phase 3: Backend

Write handlers against the Phase 1 contract. Every field name, config key, and route must match.

**Key principles:**
- Grep every config/environment variable read in code and diff against infrastructure config — any mismatch is a bug
- Grep every route handler and diff against infrastructure routes — any mismatch is a 404
- Search/filter endpoints should accept GET with query parameters (not just POST with body) — frontends typically use GET for idempotent queries
- Read-only endpoints for shared reference data (dropdowns, lookups, config) must be accessible to all authenticated users, not just admins
- Run the test suite — all tests must pass before proceeding

**Verification:**
- [ ] Config key audit: zero mismatches between infrastructure and code
- [ ] Route audit: every infrastructure route has a handler, every handler has a route
- [ ] Test suite passes
- [ ] Deploy code and test each endpoint with a direct HTTP call (curl/Postman)

---

## Phase 3b: Backend Unit Tests

Write and run unit tests before deploying backend code. Tests validate the contract is implemented correctly and catch regressions.

**What to test:**
- **CRUD operations:** Create succeeds with valid data, returns correct fields (matching contract). Get returns expected shape. List returns paginated results in correct order.
- **Validation:** Missing required fields return 400. Invalid values return 400. Minimum length/format constraints enforced.
- **Authorisation:** Restricted roles are rejected (403). Role-based feature gates work (e.g., contractor can't access admin features). Read-only endpoints accessible to all authenticated users.
- **Data integrity:** Internal keys stripped from responses. Denormalised counts updated on related writes. Audit records created for mutations.
- **Reference data:** Lookup endpoints return correct shape. Missing parameters return appropriate errors.

**Key principles:**
- Mock the database layer (not the HTTP layer) — tests should exercise handler logic, not infrastructure
- Test the contract: assert response field names match the Phase 1 contract exactly
- Test authorisation boundaries: every role restriction needs a positive and negative test
- Tests must pass before first deploy and on every subsequent change

**Verification:**
- [ ] All unit tests pass
- [ ] Every API endpoint has at least one happy-path test
- [ ] Every validation rule has a test
- [ ] Every role restriction has a positive (allowed) and negative (denied) test
- [ ] Response field names verified against Phase 1 contract in at least one test per entity

---

## Phase 4: Frontend

Write types and components against the Phase 1 contract. The type system is your safety net — use it.

**Key principles:**
- Frontend types must use the exact field names from the contract — never rename for UI convenience
- Use string union types for values that come from the API as strings, not language-level enums (enums create type assignment errors when comparing with API strings)
- Data-fetching library callbacks must be wrapped in arrow functions to prevent framework context objects being passed as arguments
- List views must use denormalised counts from the API (e.g., `commentCount`), not array lengths — list endpoints don't include nested arrays
- Pagination types must match the backend's pagination shape exactly
- Run the type checker in strict mode (`tsc --noEmit` or equivalent) and fix ALL errors before first deploy — bundlers often skip type checking, so type errors become silent runtime crashes

**Verification:**
- [ ] Type checker passes with zero errors (not just zero build errors)
- [ ] Test suite passes
- [ ] Every data-fetching callback is wrapped (no bare function references)
- [ ] No `.length` access on fields that are only present in detail responses

---

## Phase 4b: Frontend Unit Tests

Write and run unit tests before deploying frontend code. Tests validate that components render correctly with the API response shapes defined in the contract.

**What to test:**
- **Page rendering:** Each page renders without crashing when given valid mock data shaped exactly like the API response (from Phase 1 contract).
- **User interactions:** Form submission, navigation on click, filter/search triggers, confirmation dialogs.
- **Role-based UI:** Restricted features hidden for unauthorised roles. Admin-only pages show 403 for regular users. Contractor-restricted forms show only permitted options.
- **Data display:** Correct field names rendered (e.g., `userDisplayName` not `authorName`). Denormalised counts displayed (not array lengths). Conditional fields shown/hidden by type.
- **Offline/error states:** Loading states render. Error states render. Empty states render.

**Key principles:**
- Mock the API client, not the network — return data shaped exactly like the Phase 1 contract
- Mock the auth hook to return users with different roles for role-based tests
- Test user-visible behaviour, not implementation details — use accessibility queries (`getByRole`, `getByText`)
- Mock data in tests must use the same field names as the Phase 1 contract (not old/assumed names)
- Tests must pass before first deploy and on every subsequent change

**Verification:**
- [ ] All unit tests pass
- [ ] Every page has at least one render test with contract-shaped mock data
- [ ] Every role restriction has a UI test (feature visible/hidden)
- [ ] Every form has a submission test
- [ ] Mock data field names verified against Phase 1 contract

---

## Phase 5: Seed / Test Data

Populate the system with realistic data that matches the contract.

**Key principles:**
- Reference data keys (dropdown names, category names, enum values) must match the frontend lookup keys exactly — singular vs plural, casing, and spelling all matter
- All required reference data types must exist — audit the frontend for every distinct lookup key
- Identity provider user IDs are generated at creation time — seed data must map real IDs after infrastructure creates the users, not use hardcoded placeholders
- Use deterministic ID generation for seed data so re-runs are idempotent
- Numeric values must use the database's required type (e.g., Decimal for DynamoDB, not float)

**Verification:**
- [ ] Query each entity type and verify field names match the contract
- [ ] Every frontend dropdown lookup key has matching seed data
- [ ] User ID mapping completed after identity provider user creation

---

## Phase 6: Integration Deploy & Smoke Test

Deploy the full stack and verify end-to-end before showing to anyone.

**Key principles:**
- CDN caches aggressively — always invalidate after deploying frontend or fixing access issues
- Auth callback URLs must match exactly between provider config and frontend (including path, trailing slashes, and protocol)
- Test backend endpoints with direct HTTP calls first to isolate backend vs frontend issues
- Auth tokens expire — if getting authentication errors, re-login before debugging code
- Deploy and test the full stack as early as possible — integration issues only surface when all layers are connected

**Smoke test checklist:**
- [ ] Frontend loads at the CDN URL (no access denied or blank page)
- [ ] Auth login flow completes (redirect, callback, token received)
- [ ] Primary data list loads after login (no 404/500/field errors)
- [ ] Create operation succeeds (no permission or validation errors)
- [ ] Created item appears in list view
- [ ] Detail view loads with nested data (comments, attachments, etc.)
- [ ] Search/filter returns results
- [ ] Admin features accessible for admin users, blocked for regular users
- [ ] Reference data (dropdowns) populated in forms
- [ ] **AWS: Security Hub score > 90% (no critical findings)**
- [ ] **Azure: Defender for Cloud Secure Score > 90% (no critical findings)**
- [ ] **AWS: No critical AWS Config violations**
- [ ] **Azure: No critical Azure Policy violations**
- [ ] **AWS: GuardDuty enabled and no active findings**
- [ ] **Azure: Defender for Cloud enabled and no active high/critical alerts**
- [ ] **GitHub secret scanning and push protection active on repo**
- [ ] **No critical/high vulnerabilities in deployed container images**

---

## Anti-Patterns

| Anti-Pattern | Consequence | Correct Approach |
|---|---|---|
| Generate frontend types from assumptions | Field names wrong across the board | Define contract table first, derive types from it |
| Use language enums for API string values | Type assignment errors everywhere | Use string union types |
| Pass bare function references to data-fetching callbacks | Framework context object passed as argument, serialised as garbage | Wrap in arrow function |
| Access nested array `.length` on list items | Runtime crash (array only present on detail responses) | Use denormalised count field |
| Mix pagination styles (cursor vs offset) | Frontend and backend disagree on page shape | Pick one style, use everywhere |
| Skip type checking before deploy | Type errors become runtime crashes (bundlers skip type checks) | Run type checker, fix all errors |
| Use legacy CDN origin auth mechanisms | Conflicts with storage access controls | Use current recommended mechanism |
| Self-referencing resource loops in IaC | Dependency cycles | Flatten into explicit levels |
| Assume config key names match | Wrong resource accessed at runtime | Grep and diff every key |
| Restrict read access on shared reference data | Non-admin users can't load forms | Separate auth levels for read vs write |
| Seed data keys don't match frontend lookups | Silent empty dropdowns/selects | Audit every frontend lookup key against seed data |
| Deploy without running tests | Contract violations discovered at runtime in front of stakeholders | All backend and frontend tests must pass before every deploy |
| Test mock data uses assumed field names | Tests pass but app crashes with real API data | Mock data must use exact field names from Phase 1 contract |
| Skip role-based tests | Permission errors discovered during demo | Every role restriction needs a positive and negative test |

---

## When This Applies

- ✅ Any new full-stack project (frontend + backend + infrastructure)
- ✅ Any project with AI-generated or scaffolded code
- ✅ Any project where frontend and backend are built by different people or agents
- ✅ Any project with identity provider integration
- ❌ Backend-only services with no frontend
- ❌ Modifications to existing projects with established and tested contracts

---

## Integration with Design Phase Automation

This standard slots in between the design phase (`~/.kiro/settings/design-phase-automation.md`) and development:

1. **Design phase** → produces architecture docs, threat models, data model document
2. **Data contract** (this standard, Phase 1) → produces field mapping tables derived from the data model
3. **Build phases 2–6** (this standard) → produces working code verified against the contract
4. **Review & approval** → per design phase automation step 3

---

**Document Version:** 2.1
**Last Updated:** May 2, 2026
**Changes:** v2.0 — Rewritten to be technology-stack agnostic. v2.1 — Added privacy classification to Phase 1 data contract, security baseline to Phase 2 infrastructure, security smoke tests to Phase 6.
**Owner:** Architecture Team
**Next Review:** Quarterly
