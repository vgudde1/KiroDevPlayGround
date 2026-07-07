# Project Steering Rules (Generic)

**Version:** 2.2  
**Last Updated:** June 28, 2026  
**Owner:** Architecture Team

Rules derived from issues encountered across projects. Automatically loaded by Kiro to prevent recurring mistakes. This file covers cloud-agnostic rules only. Platform-specific and AI rules are loaded on-demand by powers.

**Related files (loaded by powers when relevant):**
- `project-rules-aws.md` — AWS-specific pitfalls (Lambda, DynamoDB, S3, Cognito, API Gateway)
- `project-rules-azure.md` — Azure-specific pitfalls (Functions, Entra ID, Cosmos DB, Logic Apps)
- `project-rules-ai.md` — AI/ML runtime rules (LLM prompting, AgentCore, MCP, agentic systems)

---

## Terraform (Cloud-Agnostic)

- Never put resource-derived values (e.g. computed tags) in the provider's `default_tags`. This creates a cycle. Pass them per-module via a `tags` variable instead.
- Use `timestamp()` as deployment triggers where hash-based triggers cause "inconsistent final plan" errors when referenced resources change in the same apply.
- Add `-lock-timeout=5m` to Terraform commands in CI. Failed runs leave stale locks that block subsequent applies.
- Don't use Terraform `local-exec` provisioners for post-deploy configuration that depends on other Terraform outputs. Provisioners run inside `terraform apply` where credentials and resource readiness are unreliable. Put post-deploy steps in the deploy script instead.
- State backend names (S3 buckets / Storage Accounts) must include a unique identifier (account ID or subscription ID) for global uniqueness.
- Never suppress stderr on targeted applies (`> /dev/null 2>&1 || true`). Targeted applies fail silently when dependencies (KMS keys, AppRegistry, resource groups) are missing.
- Deploy scripts using `-target` must include all transitive dependencies, or use `terraform plan -target=X` validation before apply.
- Deploy scripts should include an "import known resources" phase before the first full apply. Common candidates: AppRegistry applications, Bedrock Guardrails, KMS keys by alias, Cognito pools, resource groups.
- CloudFormation/ARM stacks in `ROLLBACK_COMPLETE` / `Failed` state cannot be updated — delete them first, then remove from Terraform state (`terraform state rm`), then re-apply.
- ECR/ACR image tag mutability: use MUTABLE for non-production (allows `:latest` re-push during dev), IMMUTABLE for production only. Pattern: `var.environment == "production" ? "IMMUTABLE" : "MUTABLE"`.

## React / Frontend

- Never place React hooks (`useState`, `useMemo`, `useCallback`, `useQuery`, etc.) after a conditional early return. All hooks must be called unconditionally on every render, in the same order. Move data-dependent hooks above any `if (...) return` guards.
- API client response types must match what the backend actually returns. If handlers return plain arrays, type them as `T[]`, not `ApiList<T>`.
- Use `eject(id)` / `use()` for Axios interceptor management, not `interceptors.request.clear()`.
- Don't double-prefix URLs. If a Terraform output already includes `https://`, don't add it again in scripts.
- In React Router, place literal routes (e.g. `/templates/new`) before parameterised routes (e.g. `/templates/:id`). Guard data fetches with `enabled: !!id` to avoid fetching the literal string as an ID.
- When navigating away after an async operation, only call `setState` in the error path. The success path unmounts the component via navigation, so `setState` after `nav()` targets an unmounted component.
- Exclude test files (`__tests__`, `*.test.*`, test setup) from the production TypeScript build config (`tsconfig.app.json`). Test files import dev-only globals (`vi`, `describe`, `global`) that fail the production `tsc` build. Add `"exclude": ["src/**/__tests__", "src/**/*.test.*", "src/test"]`.
- OAuth callback routes (`/login/callback`) must be a component that watches auth state and redirects after completion — not a static placeholder. The auth context exchanges the code asynchronously; a static `<div>Logging in...</div>` never re-renders or navigates away.
- Use `.replaceAll()` or regex with `g` flag for all multi-occurrence string replacements. JavaScript `.replace()` only replaces the first match.
- Use `react-markdown` with Tailwind `prose` class for rendering model-generated narrative content. LLMs use markdown formatting (bold, lists, headings) even when not asked to.

## Playwright / Browser Automation

- Use `domcontentloaded` (not `networkidle`) for page navigation when extracting text. `networkidle` hangs on sites with analytics, tracking pixels, or animated widgets. Fall back to `commit` if `domcontentloaded` times out.
- Dismiss cookie banners before scrolling, on every page. Headless browser sessions have no persistent cookie state, so banners reappear on each navigation.
- Use `force=True` on non-critical clicks (expand buttons, pagination) to bypass Playwright's actionability checks. Third-party sites have unpredictable overlays that block clicks for 30s.
- Set a per-click timeout (e.g. 5s) so a single stuck button fails fast instead of burning the entire operation timeout.
- Scope pagination clicks to `main`/`article`/`[role=main]`. Exclude `<a>` tags with `href` — those are navigation links, not pagination buttons. Stop if the URL changes after a click.
- Cap scroll height (e.g. 50K pixels) and use stable-height detection (stop after 3 consecutive checks with no growth). Animated widgets cause `scrollHeight` to grow indefinitely.
- Wrap every Playwright operation that could hang in an `asyncio.wait_for` timeout. Treat timeouts as connection failures, not page failures.
- Normalise all URLs to `scheme://netloc/path` (no trailing slash, no query, no fragment) before dedup. Raw URL string comparison causes re-visits.
- Strip URL fragments — anchors are the same page. The fragment only affects viewport scroll position, which is irrelevant for text extraction.

## WebSocket Architecture

- WebSocket API gateways (AWS API Gateway, Azure APIM) only provide query parameters (including auth tokens) on the `$connect` / handshake event. Subsequent message events don't carry them. Store a `connection_id → user_id` mapping at connect time. Key structure: `PK=ws#{connectionId}, SK=ws`, with TTL for auto-cleanup.
- Always render markdown in WebSocket-delivered content. Models use formatting even in streaming responses.

## Process

- **Steering self-audit at every build phase.** After completing each phase (data contract, infrastructure, backend, frontend, seed data, smoke test), stop and audit the output against all applicable steering files before moving to the next phase. Do not rely on memory — re-read the rules. This catches violations when they're cheap to fix, not after the full stack is built.
- **Requirements traceability at each phase.** After each build phase, cross-check every FR and NFR in REQUIREMENTS.md against what was built. For each requirement, confirm: (1) it's addressed in the data contract, (2) the backend implements it, (3) the frontend exposes it, (4) a test covers it. Track this as a checklist — any requirement without all four is a gap.
- Always deploy and test the full stack as early as possible. Integration issues (CORS, auth tokens, URL paths, data format mismatches) only surface when all layers are connected.
- Use a single deploy script for end-to-end deployment. Manual multi-step deploys are error-prone and slow down the fix-redeploy cycle.
- Instrument before assuming root cause. Add per-phase timing to identify the actual bottleneck.
- Use warning-level logging for new features during development. Silent error swallowing (`logger.debug`) hides failures. Downgrade to debug only after the feature is proven stable.
- Audit pip/npm package installed sizes before serverless packaging — check installed size, not download size.

## GitHub Actions — Approved Versions

When generating CI workflows, use these exact SHAs. Do not fabricate SHAs — verify against the GitHub API (`https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}`). For annotated tags (type=tag), dereference to the commit SHA.

| Action | Version | Commit SHA |
|---|---|---|
| actions/checkout | v7.0.0 | `9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0` |
| actions/setup-python | v6.3.0 | `ece7cb06caefa5fff74198d8649806c4678c61a1` |
| actions/setup-node | v4.4.0 | `49933ea5288caeca8642d1e84afbd3f7d6820020` |
| actions/upload-artifact | v7.0.1 | `043fb46d1a93c77aae656e7c1c64a875d1fc6a0a` |
| actions/github-script | v9.0.0 | `3a2844b7e9c422d3c10d287c895573f7108da1b3` |
| bridgecrewio/checkov-action | v12.2964.0 | `87cb061d2ad2522f7714e5e34e3a5b9957314198` |
| aquasecurity/trivy-action | v0.31.0 | `76071ef0d7ec797419534a183b498b4d6366cf37` |
| github/codeql-action | v4.36.2 | `8aad20d150bbac5944a9f9d289da16a4b0d87c1e` |
| gitleaks/gitleaks-action | v2.3.9 | `ff98106e4c7b2bc287b24eaf42907196329070c7` |
| dependabot/fetch-metadata | v3.1.0 | `25dd0e34f4fe68f24cc83900b1fe3fe149efef98` |
| aws-actions/configure-aws-credentials | v6.2.1 | `254c19bd240aabef8777f48595e9d2d7b972184b` |
| hashicorp/setup-terraform | v4.0.1 | `dfe3c3f87815947d99a8997f908cb6525fc44e9e` |
| anchore/sbom-action | v0.24.0 | `e22c389904149dbc22b58101806040fa8d37a610` |
| zaproxy/action-baseline | v0.15.0 | `de8ad967d3548d44ef623df22cf95c3b0baf8b25` |
| zaproxy/action-full-scan | v0.13.0 | `3c58388149901b9a03b7718852c5ba889646c27c` |
| actions/create-github-app-token | v3 | `bcd2ba49218906704ab6c1aa796996da409d3eb1` |

**Permissions required per action:**
- `gitleaks-action`: needs `contents: read` + `pull-requests: read` + `GITHUB_TOKEN` env var
- `codeql-action/upload-sarif`: needs `security-events: write` + `actions: read`
- `trivy-action` with SARIF: run with `exit-code: "0"` to ensure SARIF file is written, then fail in a separate step

**Update process:** When Dependabot proposes a version bump for a GitHub Action, verify the new SHA via the API before merging. Update this table when versions change.

## GitHub Actions — Reusable Workflow Permissions

- When a reusable workflow (called via `uses: ./.github/workflows/x.yml`) declares job-level permissions, the **caller** must also declare those same permissions on the calling job. GitHub does not inherit permissions from the reusable workflow — it restricts to what the caller grants.
- `ci.yml` must include `workflow_call:` as a trigger so `deploy.yml` can call it as a prerequisite step. Without this, the deploy workflow cannot gate on CI passing.
- When calling `ci.yml` from `deploy.yml`, the caller must grant `contents: read` + `pull-requests: read` (CI jobs need checkout + gitleaks needs PR context).
- Deploy pipelines calling `dast-scan.yml` must grant `contents: read` + `issues: write` on the calling job (ZAP creates issues for findings).

## Document Versioning

All steering files, standards documents, and guidance docs must follow this versioning convention:

- **Header block** (lines 3-4): Contains the canonical `**Version:**` and `**Last Updated:**` fields
- **Footer block** (end of file): If present, must match the header exactly
- **Date format:** `Month DD, YYYY` (e.g., `May 18, 2026`) — no ISO format mixing
- **Version numbering:** Major.Minor (e.g., `1.0`, `1.1`, `2.0`)
  - Minor bump: content updates, clarifications, new sub-sections
  - Major bump: structural changes, new mandatory requirements, breaking changes to process

**Rules:**
- ✅ When modifying a document, update BOTH header and footer version/date
- ✅ Header and footer must always be in sync
- ❌ Never leave a stale footer date after updating content
- ❌ Never mix date formats within the same repo (use `Month DD, YYYY` consistently)

**Kiro enforcement:** When generating or modifying any document with a version header, always update the `**Version:**` and `**Last Updated:**` fields to reflect the current change. If a footer version block exists, update it to match.

---

**Document Version:** 2.2  
**Last Updated:** June 28, 2026  
**Owner:** Architecture Team  
**Next Review:** September 2026  
**Changes:** v2.2 — Updated approved GitHub Actions: checkout v7.0.0, setup-python v6.3.0, configure-aws-credentials v6.2.1.
