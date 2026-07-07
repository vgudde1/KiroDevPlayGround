# Developer Guide

**Version:** 1.3  
**Last Updated:** June 28, 2026

This guide covers everything you need to start building with the SecureByDesign template — from installing prerequisites through daily development workflow. It supports both **Kiro IDE** and **Kiro CLI** users.

---

## Prerequisites

Install these once per machine:

| Tool | macOS | Windows | Why |
|---|---|---|---|
| **Git** | `brew install git` | `winget install Git.Git` | Version control |
| **Python 3.11+** | `brew install python@3.12` | `winget install Python.Python.3.12` | Scripts, validation, MCP server |
| **uv** | `curl -LsSf https://astral.sh/uv/install.sh \| sh` | `powershell -c "irm https://astral.sh/uv/install.ps1 \| iex"` | Python dependency management for Power tools |
| **Terraform** | `brew install terraform` | `winget install Hashicorp.Terraform` | Infrastructure modules |
| **Kiro IDE** or **Kiro CLI** | [kiro.dev/downloads](https://kiro.dev/downloads) | [kiro.dev/downloads](https://kiro.dev/downloads) | AI-assisted development |

**Optional but recommended:**
- `actionlint` — validates GitHub Actions workflows locally (`brew install actionlint` / `go install github.com/rhysd/actionlint/cmd/actionlint@latest`)

> **Windows PATH note:** After installing `uv` via PowerShell, it installs to `%USERPROFILE%\.local\bin`. If `uv --version` doesn't work in a new terminal, add that directory to your PATH or restart your terminal.

---

## First-Time Setup

### 1. Create your project from the template

All repositories must be created from an approved template (enforced via org policy). The naming convention is `[team]-[service]-[type]` in kebab-case.

```bash
# Via GitHub CLI (preferred)
gh repo create Severntrent/payments-checkout-api \
  --template Severntrent/KiroBookOfGuidance \
  --private \
  --clone
cd payments-checkout-api

# Or via GitHub UI:
#   1. Go to github.com/Severntrent/KiroBookOfGuidance
#   2. Click "Use this template" → "Create a new repository"
#   3. Owner: Severntrent, Name: [team]-[service]-[type], Visibility: Private
#   4. Clone locally: gh repo clone Severntrent/payments-checkout-api
```

**Naming standard:**

| Component | Values | Example |
|---|---|---|
| team | your delivery team or domain | `payments`, `platform`, `identity` |
| service | descriptive name | `checkout-api`, `user-portal` |
| type (optional) | `infra`, `docs`, `lib` | `payments-infra` |

> You cannot create repositories outside of templates — org policy enforces this. Ask your team lead if you need a new template type. See [Enterprise GitHub Design](../decisions/ENTERPRISE-GITHUB-DESIGN.md) §3 for full repository strategy.

### 2. Initialise the project

```bash
# macOS/Linux
./init-project.sh

# Windows (PowerShell or cmd)
python init-project.py
```

This generates `project-config.yaml` interactively. Both commands do the same thing — the `.sh` is a thin wrapper around the Python script.

### 3. Install MCP server dependencies

```bash
cd .kiro/powers/enterprise-governance/server
uv sync
cd ../../../..
```

This installs the `mcp[cli]` package needed by the governance Power tools. Only needed once — `uv` caches it after that.

### 4. Verify setup

```bash
# macOS/Linux
python3 verify-setup.py

# Windows
python verify-setup.py
```

This checks all 30 components (steering, skills, hooks, MCP registration, parser, data files, compliance, workflows) and reports pass/fail.

### 5. Enable Dependabot ecosystems for your project

Edit `.github/dependabot.yml` and uncomment the ecosystems your project uses:

| Your project uses | Uncomment |
|---|---|
| Python (pip/poetry) | `pip` ecosystem |
| JavaScript/TypeScript | `npm` ecosystem |
| Java (Maven) | `maven` ecosystem |
| Java (Gradle) | `gradle` ecosystem |
| Terraform | `terraform` ecosystem |
| Docker containers | `docker` ecosystem |

The `github-actions` ecosystem is always enabled. **You must enable at least one application ecosystem** — dependency scanning is mandatory per `vulnerability-management-standards.md`.

Update the `directory` field to match your project structure (e.g. `/backend` if your `pom.xml` lives there).

See [Dependency & Actions Management Runbook](DEPENDENCY-ACTIONS-RUNBOOK.md) for full patching process.

### 6. Install context Powers (Kiro IDE only)

In Kiro IDE, open the Powers panel and click "Add power from Local Path" for each:
- `.kiro/powers/enterprise-governance/`
- `.kiro/powers/aws-governance/`
- `.kiro/powers/azure-governance/`
- `.kiro/powers/design-governance/`
- `.kiro/powers/security-ops/`

These make Kiro smarter about what it loads — it automatically detects what you're working on from your conversation and loads only the relevant steering. You don't choose; Kiro does.

**Kiro CLI users:** Context Powers aren't supported in CLI mode. All steering files are available but loaded together. MCP tools work if `uv sync` has been run. File-event hooks (`.kiro/hooks/*.kiro.hook`) are IDE-only, but **agent hooks** (lifecycle-based: preToolUse, postToolUse, stop) work in both IDE and CLI.

**What activates which Power:**

| If you mention... | Power activates | What loads |
|---|---|---|
| AWS, Lambda, DynamoDB, S3, Cognito | `aws-governance` | AWS steering + project-rules |
| Azure, Entra, Key Vault, Function App | `azure-governance` | Azure steering + project-rules-azure |
| Design, architecture, ADD, STRIDE | `design-governance` | Design phase + architecture standards |
| Vulnerability, CVE, incident, pipeline | `security-ops` | Vulnerability + incident + pipeline standards |
| Governance, placement, classification, SLA, SHA | `enterprise-governance` | MCP tools + placement/data/monitoring steering |

---

## How Kiro Works in This Repo

### What's automatic (zero effort from you)

| Component | What it does | IDE | CLI |
|---|---|---|---|
| **Agents** | Pre-configured roles with tool restrictions, hooks, and focused context | ✅ | ✅ |
| **Steering files** | Governance standards loaded into every conversation | ✅ | ✅ |
| **Agent hooks** | Fire during AI tool use (security checks, test enforcement, drift detection) | ✅ | ✅ |
| **Skills** | Step-by-step workflows with gates | ✅ | ✅ |
| **MCP tools** | Deterministic governance lookups (SHAs, SLAs, classification) | ✅ | ✅ |
| **Context Powers** | Load only relevant steering based on keywords | ✅ | ❌ |
| **File-event hooks** | Fire on file changes (classify fields, validate actions, regenerate data) | ✅ | ❌ |

### The five mechanisms

```
Agents           Steering       Skills           Powers           Hooks
──────────────────────────────────────────────────────────────────────────────────►
"This role has   "You should"   "Follow these    "The tool        "This happens
 these rules                     steps"           returns X"       automatically"
 and tools"

Kiro (IDE+CLI)   Portable       Kiro-specific    Kiro-specific    Mixed (see above)
```

Additionally, `.kiro/patterns/` contains **advisory architecture patterns** (e.g. single-table DynamoDB, data contracts). These aren't enforced — skills prompt you to check them during design and build.

See [Governance Architecture](GOVERNANCE-ARCHITECTURE.md) for the full technical explanation.

---

## Agents — Choosing the Right One

Agents are pre-configured AI roles that enforce different governance postures depending on what you're doing. They ship with the template — every project inherits them automatically.

Switch agents with `/agent <name>` or `Shift+Tab` in Kiro.

### Available Agents

| Agent | When to use | What it enforces |
|---|---|---|
| `BookOfG` | General development (default) | All steering standards + skills loaded |
| `governed-builder` | Building features | Tests required, security guardrails, documentation mandated, design sync |
| `reviewer` | Reviewing code/PRs/architecture | Read-only — produces security findings against steering standards |
| `deployer` | Terraform plan/apply | Shell restricted to `terraform`/`checkov` only, security boundary checks |
| `onboarding` | New starter questions | Read-only — explains setup, governance, and workflows |

### Picking the right agent

- **Starting new work?** → `governed-builder`. Enforces the full build lifecycle (tests, docs, security, design sync).
- **Reviewing someone's PR?** → `reviewer`. Can't modify anything, only assess against standards.
- **Deploying infrastructure?** → `deployer`. Scoped to Terraform, blocks security anti-patterns.
- **Just joined the project?** → `onboarding`. Knows the guides, points you to the right docs.
- **General questions/exploration?** → `BookOfG` (default). Full access, all standards loaded.

### What the agent hooks enforce

When using `governed-builder` or `deployer`, these checks fire automatically during your conversation:

| Hook | Trigger | Effect |
|---|---|---|
| `security-boundary-check.py` | Before any file write | **Blocks** wildcard IAM, public access, unencrypted storage, hardcoded secrets |
| `require-tests-for-code.py` | Before writing source code | Warns if no corresponding test file exists |
| `detect-design-drift.py` | After writing model/route/infra files | Warns if changes may contradict the data contract |
| `check-document-history.py` | After writing markdown files | Warns if version/date metadata is missing, stale, or inconsistent between header and footer |
| `check-documentation.py` | After AI finishes responding | Checks that source files have module-level comments |
| `terraform-fmt-check.py` | After AI finishes responding (deployer only) | Checks Terraform formatting |

These hooks are different from file-event hooks (next section). Agent hooks run during your AI conversation in both IDE and CLI. They don't require any setup — they're defined in the agent configuration.

See [How Kiro Agents Work — ELI5](eli5-kiro-agents.md) for a full explanation of how agents, hooks, and skills fit together.

---

## Starting a New Project

After cloning and running `init-project.py`:

### 1. Write requirements

Create `docs/requirements/REQUIREMENTS-[project].md` using the template in `docs/requirements/REQUIREMENTS-TEMPLATE.md`.

### 2. Run the design phase

**Kiro CLI users:**

Ask Kiro: *"Run the design-phase skill using docs/requirements/REQUIREMENTS-myproject.md"*

This generates 12 design deliverables (ADD with architecture decisions, STRIDE, DREAD, C4, correctness properties, deployment docs, etc.) with gates between each.

**Kiro IDE users:**

Create a Feature Spec (Requirements-First workflow). The IDE generates requirements.md → design.md → tasks.md in `.kiro/specs/`. Your governance standards are automatically applied via the steering file.

Once design.md is complete, ask Kiro: *"Run the design-governance-sync skill"*

This produces the governance deliverables (STRIDE, DREAD, data contract, deployment docs, correctness properties) from your design.md and a recommendations document listing any gaps. The workflow is:

1. IDE generates design.md (governance-informed via steering)
2. Run `design-governance-sync` → flags gaps in recommendations doc
3. Vibe the recommendations into design.md
4. Re-run the skill → recommendations shrink
5. Repeat until zero blocking items → ready for ARB

### 3. Get architecture approval

The design-automation workflow creates a GitHub Issue for the Architecture Review Board when design docs are committed.

### 4. Build

Switch to the `governed-builder` agent (`/agent governed-builder`) then ask Kiro: *"Run the build-order skill"*

This enforces the 7-phase sequence:
1. **Data Contract** — field mapping, classification, validation rules, API schema
2. **CI/CD Pipeline** — workflows validated, actions SHA-pinned
3. **Infrastructure** — Terraform with security baseline
4. **Backend** — API implementation with tests
5. **Frontend** — UI with tests
6. **Seed Data** — test data matching the data contract
7. **Integration Test** — end-to-end verification

Each phase has a gate that must pass before proceeding. The `governed-builder` agent enforces test creation, security guardrails, and documentation at every step.

---

## GitHub Workflow

### Getting access

Your GitHub account is provisioned automatically via Entra ID (SCIM). On Day 1, you're in the `Severntrent` org. Team membership comes from your Entra ID group — ask your line manager if you can't access a repo.

- **Login:** https://github.com/orgs/Severntrent/sso or via myapps.microsoft.com
- **MFA:** Enforced at org level (your Entra ID MFA covers it)
- **Classic PATs:** Blocked org-wide. Use fine-grained PATs (90-day max, admin-approved) or `gh auth login`

### Local authentication (one-time)

```bash
gh auth login --hostname github.com
gh auth setup-git
```

### Branch and commit conventions

| Rule | Detail |
|---|---|
| Default branch | `main` — always deployable |
| Feature branches | `feature/JIRA-123-description` — max 2 working days |
| Fix branches | `fix/JIRA-456-description` — max 1 day |
| Force push to `main` | Blocked (no exceptions) |
| Direct push to `main` | Blocked — everything goes through a PR |
| Merge strategy | Squash and merge (enforced) |

**Commit message format:**
```
type(scope): description [JIRA-123]
```
Types: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `ci`, `chore`

### Pull request workflow

1. Push your branch: `git push -u origin feature/JIRA-123-description`
2. Create PR: `gh pr create --title "feat(scope): description [JIRA-123]"`
3. CI runs automatically (security scan, CodeQL, tests) — all must pass
4. CODEOWNERS assigns reviewers (security team auto-requested for IAM/KMS/WAF/Dockerfile changes)
5. At least 1 approval required (2 for platform/security repos)
6. Squash and merge — branch auto-deleted

### Deployment flow

```
PR merged to main
  → Deploys to dev (automatic)
  → Deploys to staging (automatic, after security gates pass)
  → Deploys to production (requires approval + 5 min wait)
```

### When security scanning blocks you

| Finding | What to do |
|---|---|
| **Secret detected** (push protection) | `git push` is blocked at the terminal. Run `git reset --soft HEAD~1`, remove the secret, recommit, rotate the credential, push again. Never bypass. |
| **Vulnerable dependency** | Update to the patched version |
| **CodeQL finding** (Critical/High) | Fix the code issue per the remediation guidance |
| **IaC misconfiguration** | Fix the Terraform issue per the finding |
| **Licence violation** (GPL) | Check with your tech lead |

### Copilot policy

If you have a Copilot seat: review all suggestions before accepting, don't paste secrets into Chat, normal PR review still applies, content exclusions prevent Copilot reading security infrastructure files.

### What you cannot do

- Push directly to `main`
- Create repositories (ask your team lead — repos come from templates)
- Change repo settings or branch protection
- Invite outside collaborators
- Make a repository public

---

## Day-to-Day Workflow

### What happens on every PR

```
Developer pushes branch
    → CI triggers:
        ├── Security scan (secrets, SCA, licence, IaC)
        ├── Control validation (verify controls are implemented)
        └── Module validation (Terraform validate + plan)
    → CODEOWNERS assigns reviewers
    → All checks must pass before merge
```

### What happens on merge to main

```
Merge to main
    → Same CI checks run again
    → Design automation (if requirements/design files changed):
        ├── Notify architect
        ├── Validate design against steering
        └── Create implementation tasks as GitHub Issues
```

### What Kiro does vs what you do

| Task | Kiro does | You do |
|---|---|---|
| Check approved action SHAs | ✅ Calls `validate_github_action` | Review the result |
| Classify data fields | ✅ Calls `classify_field` on model edits (hook) | Confirm classification is correct |
| Verify security baseline | ✅ Calls `get_security_requirements` | Deploy the Terraform module |
| Placement decision | ✅ Calls `get_placement_recommendation` | Confirm the recommendation |
| Vulnerability SLA | ✅ Calls `get_vulnerability_sla` | Remediate within the SLA |
| Design documents | ✅ Generates via design-phase skill | Review and approve |
| Build sequence | ✅ Enforces via build-order skill | Write the code |
| Security review | ✅ Runs checklist via security-review skill | Fix any gaps |
| Test enforcement | ✅ Agent hook warns/blocks untested code | Write the tests |
| Design drift detection | ✅ Agent hook flags contract/spec drift | Update docs or run governance-sync |
| Security guardrails | ✅ Agent hook blocks anti-patterns | Implement the compliant alternative |

---

## Environment-Specific Security Controls

The security baseline applies controls differently based on environment:

| Control | Dev/Test | Prod | Rationale |
|---|---|---|---|
| DynamoDB deletion protection | ❌ Off | ✅ On | Dev needs frequent tear-down |
| DynamoDB point-in-time recovery | ✅ On | ✅ On | Cheap, protects against bad data |
| CloudTrail KMS encryption | ✅ On | ✅ On | Zero cost difference |
| CloudTrail → CloudWatch Logs | ❌ Off | ✅ On | ~$0.50/GB, noisy in dev |
| GuardDuty all protections | ✅ On | ✅ On | $0 when no matching resources |
| WAF on API Gateway | ❌ Off | ✅ On | $5/month + per-request |
| VPC endpoints | Only if VPC exists | ✅ On | Cost per endpoint-hour |

---

## Using Power Tools Directly

Ask Kiro any of these — it calls the tool and returns a structured answer:

| Question | Tool called |
|---|---|
| "What's the approved SHA for actions/checkout v4.2.2?" | `validate_github_action` |
| "Classify the field customerPhone which contains a mobile number" | `classify_field` |
| "What security services do I need for an Azure Function App?" | `get_security_requirements` |
| "Where should I host a customer analytics service using Cosmos DB?" | `get_placement_recommendation` |
| "What's the SLA for a CVSS 8.5 vulnerability?" | `get_vulnerability_sla` |

---

## Skills Reference

Invoke by asking Kiro to run them:

| Skill | When to use | What it produces |
|---|---|---|
| `design-phase` | Starting a new solution (CLI) | 12 design deliverables with gates |
| `design-governance-sync` | After IDE spec design.md is complete, or resync after vibing | Governance docs from design.md + recommendations |
| `build-order` | Implementing a full-stack solution | 7-phase build with verification at each gate |
| `new-project` | Creating a new repo from template | Validated CI/CD, CODEOWNERS, branch protection |
| `security-review` | Before deployment or PR merge | Security checklist pass/fail |
| `compliance-assessment` | Steering change notification received | Impact assessment document for ARB |
| `patching-review` | Dependabot PR or action version update | Patching decision document |

---

## File-Event Hooks (Kiro IDE Only)

These fire automatically when files change — no action needed from you. They're separate from agent hooks (which fire during AI conversations and work in both IDE and CLI).

| Hook | Fires when | What happens |
|---|---|---|
| Regenerate Power data | `.kiro/settings/*.md` edited | Parser regenerates JSON for Power tools |
| Regenerate controls MD | `docs/compliance/control-standard-mapping.csv` edited | MD regenerated from CSV |
| Classify new fields | Model/schema files edited | Agent classifies new fields |
| Validate workflow actions | `.github/workflows/*.yml` edited | Agent verifies action SHAs |
| Placement check | New `.tf` files created | Agent checks provider alignment |
| Validate ADD controls | Design/infrastructure files edited | Agent checks control claims have evidence |

### Heavy editing sessions

During large refactors, `askAgent` hooks (classify, validate, placement, ADD controls) may fire repeatedly. The `runCommand` hooks (regenerate data, regenerate MD) are fast and harmless.

**To disable a hook temporarily:** Set `"enabled": false` in the hook file, or ask Kiro to disable it.

**To catch up after re-enabling:**
1. Re-enable the hook (`"enabled": true`)
2. Ask Kiro to run the validation manually:
   - "Classify all fields in the models I just edited"
   - "Validate all GitHub Actions in the workflows I changed"
   - "Run validate_controls.py --trace-add"

---

## CI Pipeline

| Workflow | When | What | Action needed |
|---|---|---|---|
| `ci.yml` | Every PR + merge | Calls security-scan, validates controls, validates Terraform modules | None — works out of the box |
| `security-scan.yml` | Called by ci.yml | Secrets (gitleaks), SCA (Trivy), licence check, IaC scan (Checkov) | None |
| `codeql.yml` | PRs + weekly | CodeQL SAST | Update `language` matrix for your project |
| `dependabot-auto-merge.yml` | Dependabot PRs | Auto-merges patch updates after CI passes | Requires branch protection |
| `container-scan.yml` | When enabled | Trivy image scan + SBOM generation | Uncomment in ci.yml when you have containers |
| `dast-scan.yml` | When enabled | OWASP ZAP baseline/full scan | Set `STAGING_URL` repo variable |
| `weekly-security.yml` | Weekly schedule | Full DAST scan | Set `STAGING_URL` repo variable |
| `design-automation.yml` | Requirements/design changes + labels | Notifies architect, validates design, creates tasks | Set `AWS_ROLE_ARN` for Bedrock |

---

## Maintaining the Control-Standard Mapping

The CSV (`docs/compliance/control-standard-mapping.csv`) is the source of truth. The MD is auto-generated.

**Adding a control:** Edit the CSV → save → hook regenerates MD → commit both.

**Verifying sync:**
```bash
python3 .github/scripts/check_controls_md_sync.py
```

**Validating controls are implemented:**
```bash
python3 .github/scripts/validate_controls.py           # All controls
python3 .github/scripts/validate_controls.py --trace-add  # ADD-specific claims
```

---

## Responding to Steering Changes

When the Architecture team updates a steering standard, they will notify your team (via GitHub notification, email, or Teams) and provide the updated steering file(s) for reference.

### Assessing the impact (without changing your project)

The goal at this stage is to understand what the change means for your project — not to implement anything yet.

1. **Save the new steering file(s) somewhere temporary** — do not overwrite your current `.kiro/settings/` files yet. Place them in a working location, e.g.:
   ```bash
   mkdir -p docs/decisions/steering-review
   # Copy or download the file(s) the Architecture team provided
   cp ~/Downloads/updated-technical-steering-standards.md docs/decisions/steering-review/
   ```

2. **Run the compliance assessment skill:**
   Ask Kiro: *"Run the compliance-assessment skill — the change is [describe what changed]. The updated steering file is at docs/decisions/steering-review/[filename].md"*

3. **Kiro compares your repo against the new requirements** and produces an impact assessment in `docs/decisions/`

4. **Review the generated impact assessment** — check effort estimates, gaps, and proposed responses are accurate

5. **Submit for ARB review:**
   - Commit the impact assessment (not the new steering file)
   - Create a PR with the `steering-change` label
   - Assign to ARB reviewers (listed in `project-config.yaml` → `approvals.architecture_review`)

6. **Clean up** — delete `docs/decisions/steering-review/` once the assessment is committed

> **Important:** Do not update your `.kiro/settings/` files until the ARB has approved your impact assessment and agreed a timeline for compliance.

### Updating your steering files

Once the ARB approves your impact assessment and you've implemented any required changes:

1. **Copy the new steering file(s) into `.kiro/settings/`**, replacing the old version:
   ```bash
   cp ~/Downloads/updated-technical-steering-standards.md .kiro/settings/technical-steering-standards.md
   ```

2. **Regenerate Power tool data** (if you're using Kiro IDE, the hook does this automatically):
   ```bash
   python3 .kiro/powers/enterprise-governance/server/parse_steering.py
   ```

3. **Verify nothing is broken:**
   ```bash
   python3 verify-setup.py
   ```

4. **Commit the updated steering file(s) and regenerated data** together in a single commit:
   ```bash
   git add .kiro/settings/ .kiro/powers/enterprise-governance/server/data/
   git commit -m "chore(steering): update to [steering-file] v[X.Y] [JIRA-XXX]"
   ```

5. **Push and merge** via your normal PR process — CI will validate everything still passes

---

## Troubleshooting

| Problem | Fix |
|---|---|
| MCP server won't start / "Connection closed" | Run `cd .kiro/powers/enterprise-governance/server && uv sync` to install dependencies |
| Power tool gives wrong answer | Run `python3 .kiro/powers/enterprise-governance/server/parse_steering.py` to regenerate data |
| File-event hook keeps firing | Set `"enabled": false` in the `.kiro.hook` file; re-enable when done |
| Agent hook blocking unexpectedly | Check `.kiro/hooks/scripts/` — the `security-boundary-check.sh` blocks on specific patterns. Review the false positive and adjust if needed. |
| Controls MD out of sync | Run `python3 .github/scripts/generate_controls_md.py` |
| validate_controls.py fails | A control claims evidence that doesn't exist — deploy the infrastructure or update the CSV |
| MCP server won't start | Check `uv` is installed: `uv --version` |
| Want to use Cursor/Copilot instead | Copy `.kiro/settings/*.md` to your AI tool's conventions folder — standards are portable markdown (agents and hooks won't work, but steering is portable) |

---

**Document Version:** 1.3  
**Last Updated:** June 28, 2026
