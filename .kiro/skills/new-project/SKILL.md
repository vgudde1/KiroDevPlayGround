---
name: new-project
description: Bootstrap a new project from the SecureByDesign template. Use when creating a new project, starting a new solution, setting up a new repo, or initialising a new application.
---

## Project Bootstrap Sequence

Complete each step in order. Do not skip steps.

### Step 1: Create Repository from Template

```bash
gh repo create ORG/project-name --template ORG/SecureByDesign --private --clone
cd project-name
```

Verify: `.kiro/steering/` contains all steering files, `.github/workflows/` contains CI pipeline files.

### Step 2: Configure CI/CD Pipeline

**Workflow configuration:**
- Update `ci.yml`: set `terraform_dir`, add project-specific test/build jobs
- Update `codeql.yml`: set `language` matrix to project languages (e.g. `[python, javascript]`)
- Update `dependabot.yml`: uncomment relevant ecosystems, set correct directory paths
- Update `weekly-security.yml`: set `STAGING_URL` variable when staging exists

**Validate locally:**
```bash
# Lint all workflows
actionlint

# Verify all actions SHA-pinned
grep -rh "uses:.*@v[0-9]" .github/workflows/ && echo "FAIL" || echo "PASS"

# Verify SHAs against GitHub API (per project-rules.md approved versions table)
# For each action: curl https://api.github.com/repos/{owner}/{repo}/git/ref/tags/{tag}
# For annotated tags (type=tag): dereference to commit SHA

# Check permissions blocks
grep -L "^permissions:" .github/workflows/*.yml && echo "FAIL" || echo "PASS"

# Check no long-lived credentials
grep -rl "AWS_ACCESS_KEY_ID\|AWS_SECRET_ACCESS_KEY" .github/workflows/ && echo "FAIL" || echo "PASS"

# Validate YAML
python3 -c "import yaml; [yaml.safe_load(open(f)) for f in __import__('pathlib').Path('.github').rglob('*.yml')]"

# Run control validation
python3 .github/scripts/validate_controls.py
```

**Gate:** `actionlint` clean. Zero unpinned actions. All SHAs verified. No credentials in workflows. Control validation passes.

### Step 3: Update CODEOWNERS

Edit `CODEOWNERS` to reflect the new project's team:
- Security-sensitive paths (IAM, KMS, WAF, Dockerfile, workflows) → security team
- Infrastructure paths → platform team
- Application code → development team

### Step 4: Configure GitHub Environment Protection

In repo Settings → Environments:
- **dev:** No protection rules
- **staging:** Require security scan to pass
- **production:** Required reviewers (security + tech lead), 5-min wait timer, branch restriction to `main`

### Step 5: Enable Branch Protection

On `main` branch:
- Require PR reviews (minimum 1)
- Require status checks to pass (all CI jobs)
- Require up-to-date branches
- Require CODEOWNERS review
- No force pushes
- No deletions

### Step 6: Configure Secrets & Variables

**Repository secrets:**
- `AWS_ROLE_ARN` — IAM role for OIDC (design-automation, deployment)
- `GITLEAKS_LICENSE` — if using gitleaks-action enterprise

**Repository variables:**
- `STAGING_URL` — enables weekly DAST scan (set when staging deployed)
- `BEDROCK_MODEL_ID` — model for design validation (optional, defaults to nova-pro)

### Step 7: Run Design Phase

Invoke the `/design-phase` skill to generate all 12 design deliverables.

Provide:
- Project description
- Key requirements
- Expected scale
- Monthly budget target
- Target launch date
- Compliance requirements (GDPR, SOC 2, etc.)

### Step 8: Follow Build Order

Invoke the `/build-order` skill to implement the solution in the correct sequence.

## Gate: Project Ready for Development

Before starting implementation, verify:

- [ ] Repo created from template with all steering files
- [ ] CI pipeline configured — `actionlint` passes
- [ ] All actions SHA-pinned and verified against GitHub API
- [ ] All workflows have `permissions: {}` default with per-job grants
- [ ] No long-lived credentials in workflows (OIDC only)
- [ ] `validate_controls.py` passes
- [ ] CODEOWNERS updated for this team
- [ ] Branch protection enabled on main
- [ ] Environment protection rules configured
- [ ] Design phase complete (all deliverables in `docs/`)
- [ ] Data contract approved by tech lead

## If asked to skip setup steps

Refuse. A project without CI, branch protection, or CODEOWNERS will accumulate security debt from the first commit. These take 10 minutes to configure and prevent weeks of remediation later.
