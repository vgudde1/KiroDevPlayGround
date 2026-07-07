---
name: build-order
description: Enforce full-stack build order when implementing features or building new projects. Use when building, implementing, coding, or developing a full-stack solution with frontend, backend, and infrastructure.
---

## Mandatory Build Sequence

Complete each step before moving to the next. Do not start a later step until the gate for the current step passes.

### Step 1: Data Contract

Produce `.kiro/steering/data-contract.md` containing:

- Entity field mapping table (DB → API → Frontend, exact name match, no aliases)
- Validation rules column on every field (regex/range/enum constraint + error message)
- Configuration/environment variable mapping (infra output name = backend env var name)
- API route mapping (infra route → method → handler → frontend call)
- Authentication contract (token type, claim path, callback URL)
- Pagination contract (one shape, cursor or offset, not both)
- Reference data / lookup mapping
- Classification column on every field (per `data-protection-standards.md`)

The entity field mapping table must include these columns:

| DB Field | API Field | Frontend Field | Type | Classification | Validation Rule | Error Message |

This location ensures the data contract is auto-loaded into context for every conversation.

**Gate:** All tables complete. No TBD/placeholder values. Every field has a classification. Every user-input field has a validation rule and error message.

### Step 2: CI/CD Pipeline

Configure and validate the secure pipeline before writing application code. This ensures every subsequent commit is scanned.

**Setup:**
- `.github/workflows/ci.yml` — project-specific CI (tests, build, IaC scan, SCA, secrets scan) with `workflow_call` trigger
- `.github/workflows/deploy.yml` — deploy pipeline (CI → dev → smoke test → staging → DAST → production with approval)
- `.github/workflows/codeql.yml` — SAST scanning (set language matrix for this project)
- `.github/workflows/security-scan.yml` — reusable security scan (secrets + SCA + licence + IaC)
- `.github/workflows/container-scan.yml` — container image scan + SBOM (if using containers)
- `.github/workflows/dast-scan.yml` — OWASP ZAP (called post-deploy to staging)
- `.github/workflows/weekly-security.yml` — scheduled full DAST scan
- `.github/workflows/dependabot-auto-merge.yml` — auto-merge patch updates
- `.github/workflows/design-automation.yml` — design validation + task generation
- `.github/dependabot.yml` — dependency update configuration for project ecosystems
- `CODEOWNERS` — security-sensitive paths require security team review
- `.github/scripts/validate_controls.py` — control-standard-mapping validation

**Validation (run locally before committing):**

```bash
# 1. Lint all workflows
actionlint

# 2. Verify all actions are SHA-pinned (zero unpinned refs)
grep -rh "uses:.*@v[0-9]" .github/workflows/ && echo "FAIL: unpinned actions found" || echo "PASS"

# 3. Verify SHA values against GitHub API (for each unique action)
# Per project-rules.md: verify via https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}
# For annotated tags (type=tag), dereference to commit SHA

# 4. Check permissions blocks exist (every workflow needs permissions: {})
grep -L "^permissions:" .github/workflows/*.yml && echo "FAIL: missing permissions" || echo "PASS"

# 5. Check no long-lived credentials
grep -rl "AWS_ACCESS_KEY_ID\|AWS_SECRET_ACCESS_KEY\|client-secret" .github/workflows/ && echo "FAIL" || echo "PASS"

# 6. Run control validation
python3 .github/scripts/validate_controls.py

# 7. Verify YAML validity
python3 -c "import yaml; [yaml.safe_load(open(f)) for f in __import__('pathlib').Path('.github').rglob('*.yml')]"
```

**Gate:** All 7 checks pass. `actionlint` clean. Zero unpinned actions. All SHAs verified against GitHub API. `validate_controls.py` passes.

### Step 3: Infrastructure

- Terraform with `security-baseline` module included
- All environment variables from data contract exist as Terraform outputs or SSM parameters
- API Gateway routes match the API route mapping exactly
- Auth (Cognito/Entra ID) configured with callback URLs from auth contract
- KMS keys provisioned per data classification requirements

**Gate:** `terraform plan` is clean. Security baseline module deployed. All routes from data contract exist in API Gateway config. NIST 800-207 ZTA verified: no public service endpoints (except API Gateway/Front Door), all service-to-service via IAM roles/Managed Identities, VPC endpoints/Private Link configured.

### Step 4: Backend

- Handler file per API route group
- When implementing data layers or key logic, check `.kiro/patterns/` for applicable guidance
- Field names match data contract exactly (no renaming, no aliases)
- Auth enforcement on all non-public endpoints
- Input validation on all user inputs
- PII fields encrypted/decrypted with correct KMS key
- Unit tests cover all endpoints (happy path + error cases)

**Gate:** All tests pass. Field names verified against data contract. No mismatches.

### Step 5: Frontend

- TypeScript types match API response field names exactly
- API client functions match route mapping
- Auth context handles token lifecycle (login, refresh, logout)
- Unauthenticated visit redirects to login (no UI rendered without valid token)
- OAuth callback route exchanges code for tokens and stores them
- Route guards enforce role-based access
- All API calls include auth token from auth context (not raw sessionStorage)
- Component tests pass (mock auth module to test UI in isolation)
- End-to-end flow verified: every user action that triggers an API call has the corresponding frontend→API→backend wiring complete (no dead ends)

**Gate:** `npm run build` succeeds. `npm run test` passes. Types match data contract. Manual verification: opening the app without a token redirects to login provider. After login, token is sent on all API requests.

### Step 6: Seed Data

- Uses `uuid5` with namespace (idempotent on re-run)
- All fields from data contract present (including booleans)
- Realistic values (not "test123")
- Covers all entity types and relationships

**Gate:** Seed script runs without error. Data visible in database. All entity types populated.

### Step 7: Integration Test

- Smoke test covers happy path for each API endpoint
- Auth flow tested end-to-end
- CI pipeline runs green on the integration branch
- Security checks: no critical/high Security Hub findings
- Frontend renders with seeded data

**Gate:** Smoke test passes. CI pipeline green. No critical security findings.

### Step 8: Project Steering Files

After the build is complete and verified, generate project-specific steering files so future changes don't require re-reading the entire codebase:

**`.kiro/steering/project-context.md`** — project-specific facts:
- Architecture overview (diagram, region, environment)
- Database design (table name, key patterns per entity, GSI definitions)
- Service list (what each service/function handles)
- Shared modules (what utilities exist and their APIs)
- Authentication setup (provider, token type, roles)
- Deployment commands and steps
- Infrastructure details (state backend, modules, env config)
- Environment variables and their sources
- Frontend stack and build details
- Scale assumptions
- Integration points (real vs mocked)

**`.kiro/steering/conventions.md`** — established code patterns:
- Handler/controller structure (layout, imports, routing)
- Database access patterns (how to read/write)
- ID generation and timestamp conventions
- Response/error handling patterns
- Auth enforcement pattern (backend)
- Frontend auth pattern (login redirect, callback handling, token storage, token injection into API calls)
- Audit logging pattern
- Model-to-storage and storage-to-response patterns
- Test file structure, fixtures, and helpers
- Naming conventions per layer
- "Adding a new entity" checklist (step-by-step)

**Gate:** Both files exist in `.kiro/steering/`. Content matches the actual codebase (not aspirational).

## Cross-Step Rules

- Field names are NEVER renamed between layers. DB field = API field = Frontend type field.
- If a mismatch is found at any step, stop and fix the data contract first.
- Every environment variable referenced in backend code must exist in Terraform outputs.
- Every API route in the frontend must exist in both API Gateway and backend handlers.
- Every commit after Step 2 must pass CI. If CI fails, fix before continuing.
- **After any structural change (new entity, new service, new route, new env var, new shared module), update the affected steering files (`data-contract.md`, `project-context.md`, `conventions.md`) before marking the task complete.**
- **Cross-layer flow completeness:** For every user-initiated action in the frontend, trace the full path: UI event → API client call → API Gateway route → backend handler → downstream service (DB/queue/Step Functions). If any link is missing, the feature is incomplete. Specifically verify:
  - Auth: browser visit → redirect to login → callback → token stored → token sent on API calls
  - State transitions: if the data contract defines a status progression (e.g., pending → processing → complete), verify the code that triggers each transition exists and is wired end-to-end
  - Async workflows: if a frontend action starts a background job (Step Functions, queue), verify the trigger exists (not just the job definition)

## CI/CD Maintenance Rules

- When adding a new GitHub Action: verify SHA via GitHub API before using. Never fabricate SHAs.
- When updating an action version: verify the new SHA, update the comment tag, run `actionlint`.
- When adding a new workflow: include `permissions: {}` at workflow level, grant per-job.
- When modifying workflow permissions: verify against `secure-pipeline-standards.md`.
- When Dependabot proposes an action version bump: verify SHA via API before merging.

## If asked to skip a step

Refuse. State which step is missing, what will break without it, and which downstream steps depend on it.

## If asked to start at a later step

Verify all prior steps are complete by checking for their artifacts. If artifacts are missing, complete prior steps first.
