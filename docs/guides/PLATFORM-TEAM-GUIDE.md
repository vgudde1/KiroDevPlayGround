# Platform Team Guide

**Version:** 1.3  
**Last Updated:** June 19, 2026

This guide is for the team maintaining the SecureByDesign template, deploying security baselines, and managing organisation-level controls.

---

## Prerequisites

Before deploying the security baseline, complete these one-time setup steps.

### IAM / RBAC Requirements

#### AWS

The deploying principal (IAM role or user) needs these permissions:

- `AdministratorAccess` **or** a custom policy covering: GuardDuty, Security Hub, AWS Config, CloudTrail, Inspector, Macie, KMS, VPC, EventBridge, SNS, S3, Lambda, IAM (create roles/policies), CloudWatch Logs
- Must be in the **platform team** account (or the target account if deploying per-account baselines)
- Recommended: use an assumed role (e.g., `arn:aws:iam::<ACCOUNT_ID>:role/PlatformDeployer`) rather than long-lived credentials

#### Azure

The deploying principal (service principal or user) needs:

- `Owner` role on the target subscription (required to assign Azure Policy and Defender plans)
- `Key Vault Administrator` on the subscription (or add the deployer's Object ID to `key_vault_administrators`)
- Recommended: use a service principal with federated credentials for CI/CD

### Create the Terraform State Store

> ⚠️ **You must create the state store BEFORE running `terraform init`.** Terraform will fail if the backend bucket/container does not exist. Complete this section first, then proceed to the Deployment Procedure.

The state store must be restricted to the platform team — project teams should not have access.

#### AWS — S3 + DynamoDB

```bash
# First — ensure you're authenticated to the correct target account.
# Use ONE of these approaches:
export AWS_PROFILE=lab-account            # named profile from ~/.aws/config
# — or —
# export AWS_REGION=eu-west-2 AWS_ACCESS_KEY_ID=... AWS_SECRET_ACCESS_KEY=... AWS_SESSION_TOKEN=...

# Verify you're in the right account before proceeding:
aws sts get-caller-identity

# Variables — adjust the prefix and region to your org. The account ID is resolved automatically.
STATE_BUCKET="myorg-platform-tfstate-$(aws sts get-caller-identity --query Account --output text)"
LOCK_TABLE="myorg-platform-tfstate-lock"
REGION="eu-west-2"
#            ^^^^^^^^^^^^              ← replace "myorg-platform" with your org prefix
#                                      ← REGION: change if not eu-west-2

# Create S3 bucket (versioned, encrypted, private)
aws s3api create-bucket \
  --bucket "$STATE_BUCKET" \
  --region "$REGION" \
  --create-bucket-configuration LocationConstraint="$REGION"

aws s3api put-bucket-versioning \
  --bucket "$STATE_BUCKET" \
  --versioning-configuration Status=Enabled

aws s3api put-bucket-encryption \
  --bucket "$STATE_BUCKET" \
  --server-side-encryption-configuration '{
    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "aws:kms"}, "BucketKeyEnabled": true}]
  }'

aws s3api put-public-access-block \
  --bucket "$STATE_BUCKET" \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

# Create DynamoDB lock table
aws dynamodb create-table \
  --table-name "$LOCK_TABLE" \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST \
  --region "$REGION"
```

Backend configuration for your root module (replace `<ACCOUNT_ID>` with your actual AWS account ID from the command above):

```hcl
terraform {
  backend "s3" {
    bucket         = "myorg-platform-tfstate-<ACCOUNT_ID>"  # e.g. myorg-platform-tfstate-471112345678
    key            = "security-baseline/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "myorg-platform-tfstate-lock"
    encrypt        = true
  }
}
```

#### Azure — Storage Account

```bash
# Variables — adjust to your org
RG_NAME="rg-platform-tfstate"
STORAGE_ACCOUNT="myorgplatformtfstate"  # must be globally unique, lowercase, no hyphens
CONTAINER="tfstate"
LOCATION="uksouth"

# Create resource group
az group create --name "$RG_NAME" --location "$LOCATION"

# Create storage account (encrypted, no public access)
az storage account create \
  --name "$STORAGE_ACCOUNT" \
  --resource-group "$RG_NAME" \
  --location "$LOCATION" \
  --sku Standard_LRS \
  --kind StorageV2 \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false \
  --https-only true

# Create blob container
az storage container create \
  --name "$CONTAINER" \
  --account-name "$STORAGE_ACCOUNT" \
  --auth-mode login

# Lock the resource group to prevent accidental deletion
az lock create --name "DoNotDelete" --resource-group "$RG_NAME" --lock-type CanNotDelete
```

Backend configuration for your root module:

```hcl
terraform {
  backend "azurerm" {
    resource_group_name  = "rg-platform-tfstate"
    storage_account_name = "myorgplatformtfstate"
    container_name       = "tfstate"
    key                  = "security-baseline/terraform.tfstate"
  }
}
```

### Targeting a Specific Account / Subscription

#### AWS

Add a `provider` block to your root module. Use **one** of these approaches:

```hcl
# Option 1: Named profile (from ~/.aws/config)
provider "aws" {
  region  = "eu-west-2"
  profile = "lab-account"  # matches [profile lab-account] in ~/.aws/config
}

# Option 2: Assume a role into the target account
provider "aws" {
  region = "eu-west-2"
  assume_role {
    role_arn = "arn:aws:iam::471112345678:role/PlatformDeployer"
  }
}

# Option 3: Environment variables (useful in CI/CD)
# export AWS_PROFILE=lab-account
# — or —
# export AWS_ACCESS_KEY_ID=... AWS_SECRET_ACCESS_KEY=... AWS_SESSION_TOKEN=...
```

Verify you're targeting the correct account before running plan/apply:

```bash
aws sts get-caller-identity
```

#### Azure

```hcl
provider "azurerm" {
  features {}
  subscription_id = "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"  # target subscription
  # tenant_id     = "..."  # only needed if you have access to multiple tenants
}

# Or set via environment variable:
# export ARM_SUBSCRIPTION_ID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
```

Verify:

```bash
az account show --query '{name:name, id:id}' -o table
```

### External Dependencies (must exist before deploy)

| Dependency | AWS | Azure |
|---|---|---|
| **Logging bucket / account** | CloudTrail S3 bucket (typically in a central logging account) | — (Log Analytics workspace created by the module if not provided) |
| **VPC / VNet** (if applicable) | VPC ID, private subnet IDs, route table IDs | VNet ID, subnet IDs |
| **SNS email subscription** | Platform team email for security alerts | — (action group created by module) |
| **Org policies target OU** | OU ID for SCP/RCP attachment | — |

---

## Deployment Procedure

> **Quick start:** Run the interactive script — it handles everything (state store, `main.tf` generation, and `terraform init/plan/apply`) in one go:
> ```bash
> ./scripts/deploy-baseline.sh
> ```
> The script:
> 1. Asks which cloud provider (AWS or Azure)
> 2. Verifies your credentials and shows the target account/subscription
> 3. Creates the state store (S3 + DynamoDB or Azure Storage) — skips if already exists
> 4. Asks module-specific questions (CloudTrail bucket, KMS admin, VPC/VNet)
> 5. Offers local or remote module source (use **local** for testing changes, **remote** for production)
> 6. Generates `main.tf`
> 7. Runs `terraform init` → `plan` → `apply` (with confirmation before apply)
>
> The script is **idempotent** — safe to rerun. It skips resources that already exist and the module gracefully handles pre-existing services (see Troubleshooting below).

> **Prerequisite (manual path only):** If deploying manually without the script, create the state store bucket/container FIRST — `terraform init` will fail if it doesn't exist.

### Troubleshooting

#### "Already exists" errors (GuardDuty, Security Hub, Config, Macie)

The module **automatically detects** services already enabled in the account (e.g. by your org management account) and skips creation. It still manages configuration on top of them (GuardDuty features, Security Hub standards, Config conformance packs). No manual imports needed.

#### KMS "InvalidArnException"

The `kms_key_administrators` value must be an **IAM role ARN**, not an STS session ARN. If you're using AWS SSO, the correct format is:

```
arn:aws:iam::<ACCOUNT_ID>:role/aws-reserved/sso.amazonaws.com/AWSReservedSSO_<PermissionSetName>_<ID>
```

**Not** the `arn:aws:sts::...:assumed-role/...` format shown by `aws sts get-caller-identity`.

To find the correct ARN:

```bash
# List SSO roles in the account
aws iam list-roles --query "Roles[?starts_with(RoleName,'AWSReservedSSO')].Arn" --output table
```

#### Local module path — `~` not supported

Terraform does not expand `~`. Use the full absolute path when specifying a local module source:

```
/Users/yourname/KiroBookOfGuidance/modules/security-baseline   ✓
~/KiroBookOfGuidance/modules/security-baseline                  ✗
```

The script handles this automatically (expands `~` to your home directory before writing `main.tf`).

### Step 1 — Clone and create a root module

```bash
git clone https://github.com/Severntrent/KiroBookOfGuidance.git
cd KiroBookOfGuidance

# Create a deployment directory (not committed to the template repo)
mkdir -p deployments/<account-or-subscription>
cd deployments/<account-or-subscription>
```

Create a `main.tf` in this directory containing the backend block **and** the security baseline module. Here's a complete AWS example:

```hcl
terraform {
  backend "s3" {
    bucket         = "gp-platform-tfstate-<ACCOUNT_ID>"
    key            = "security-baseline/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "gp-platform-tfstate-lock"
    encrypt        = true
  }
}

provider "aws" {
  region = "eu-west-2"
  # profile = "lab-account"  # uncomment if using a named profile
}

data "aws_caller_identity" "current" {}

module "security_baseline" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/security-baseline"

  project_name   = "my-project"
  environment    = "prod"
  aws_account_id = data.aws_caller_identity.current.account_id

  cloudtrail_s3_bucket_name = "my-org-security-logs-${data.aws_caller_identity.current.account_id}"

  kms_key_administrators = [
    "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/PlatformDeployer"
    # If using AWS SSO, use the full IAM role path:
    # "arn:aws:iam::${data.aws_caller_identity.current.account_id}:role/aws-reserved/sso.amazonaws.com/AWSReservedSSO_AdministratorAccess_xxxxx"
  ]

  # VPC — set these if you have a VPC, otherwise leave enable_ flags as false
  # enable_vpc_endpoints = true
  # enable_vpc_flow_logs = true
  # vpc_id               = "vpc-xxx"
  # private_subnet_ids   = ["subnet-xxx"]
  # private_route_table_ids = ["rtb-xxx"]

  tags = {
    Project     = "my-project"
    Environment = "prod"
    ManagedBy   = "terraform"
  }
}
```

> **Note:** The `cloudtrail_s3_bucket_name` bucket must already exist (see External Dependencies table above). If you don't have a central logging bucket yet, create one first or use the account's default CloudTrail configuration temporarily.

### Step 2 — Initialise Terraform

```bash
terraform init
```

This downloads the module and configures the backend. You should see "Terraform has been successfully initialized".

### Step 3 — Plan

```bash
terraform plan -out=tfplan
```

Review the plan output. For a fresh deployment you should expect ~30–50 resources (AWS) or ~20–30 resources (Azure). Ensure no unexpected destroys.

### Step 4 — Apply

```bash
terraform apply tfplan
```

### Step 5 — Deploy org-level policies (AWS only, once from management account)

> **Who runs this:** Only the platform team, from the **AWS management account** (the root of your AWS Organisation). This is not run per-account — it's a one-time deployment that applies SCPs/RCPs to an entire OU.

> **Skip this step** if you don't manage the AWS Organisation or are only deploying to a single lab account without an OU structure.

```bash
mkdir -p deployments/org-policies
cd deployments/org-policies
```

Create `main.tf`:

```hcl
terraform {
  backend "s3" {
    bucket         = "gp-platform-tfstate-<MANAGEMENT_ACCOUNT_ID>"
    key            = "org-policies/terraform.tfstate"
    region         = "eu-west-2"
    dynamodb_table = "gp-platform-tfstate-lock"
    encrypt        = true
  }
}

provider "aws" {
  region = "eu-west-2"
  # Must be authenticated to the management account
}

module "org_policies" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/org-policies"

  target_ou_id = "ou-xxxx-xxxxxxxx"  # Your target OU ID (find in AWS Organizations console)
}
```

Find your OU ID: AWS Console → Organizations → Accounts → click the OU → copy the ID (format: `ou-xxxx-xxxxxxxx`).

Then deploy:

```bash
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### Step 6 — Deploy budget controls

Deploy per-account/subscription alongside or after the security baseline:

```bash
cd deployments/<account-or-subscription>/budget
terraform init && terraform plan -out=tfplan && terraform apply tfplan
```

---

## Validation

> **Quick start:** Run the validation script from your deployment directory:
> ```bash
> ./scripts/validate-baseline.sh
> ```
> It checks all services, KMS keys, SNS topics, and Terraform drift in one pass.

The manual checks below are for reference or debugging individual services.

### AWS Validation

```bash
# GuardDuty — should return detector with status ENABLED
aws guardduty list-detectors --query 'DetectorIds[0]' --output text | \
  xargs -I {} aws guardduty get-detector --detector-id {} --query 'Status'

# Security Hub — should return ENABLED
aws securityhub describe-hub --query 'HubArn'

# AWS Config — should show recorder recording
aws configservice describe-configuration-recorder-status \
  --query 'ConfigurationRecordersStatus[0].recording'

# CloudTrail — should show IsLogging: true
aws cloudtrail get-trail-status --name "security-baseline-trail" \
  --query 'IsLogging'

# Inspector — should show ENABLED for EC2 and Lambda
aws inspector2 batch-get-account-status \
  --query 'accounts[0].resourceState.{ec2:ec2.status,lambda:lambda.status}'

# Macie — should return ENABLED
aws macie2 get-macie-session --query 'status'

# KMS keys — list and confirm 3 keys exist (secret, customer-sensitive, commercially-sensitive)
aws kms list-aliases --query 'Aliases[?starts_with(AliasName, `alias/security-baseline`)].[AliasName]' --output table

# SNS — confirm subscription
aws sns list-subscriptions-by-topic \
  --topic-arn "$(terraform output -raw security_alerts_sns_topic_arn)" \
  --query 'Subscriptions[].Endpoint'
```

### Azure Validation

```bash
# Defender for Cloud — should show Standard tier for all resource types
az security pricing list --query "[].{name:name, tier:pricingTier}" -o table

# Azure Policy — list assignments on the subscription
az policy assignment list --query "[?contains(displayName,'CIS') || contains(displayName,'ASB')].{name:displayName, state:enforcementMode}" -o table

# Sentinel — confirm workspace exists and Sentinel is enabled
az monitor log-analytics workspace show \
  --resource-group "rg-<project>-security-<env>" \
  --workspace-name "law-<project>-<env>" \
  --query '{name:name, retentionDays:retentionInDays}'

az sentinel onboarding-state show \
  --resource-group "rg-<project>-security-<env>" \
  --workspace-name "law-<project>-<env>"

# Key Vaults — confirm 3 vaults exist
az keyvault list --resource-group "rg-<project>-security-<env>" \
  --query "[].{name:name, sku:properties.sku.name}" -o table

# Activity Log diagnostic settings — should route to Log Analytics
az monitor diagnostic-settings subscription list \
  --query "[].{name:name, workspace:workspaceId}" -o table
```

### Quick Smoke Test (both platforms)

After validation, confirm Terraform state is consistent:

```bash
terraform plan
# Expected output: "No changes. Your infrastructure matches the configuration."
```

---

## Deploying the AWS Security Baseline

Each AWS account gets the security baseline via Terraform:

```hcl
module "security_baseline" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/security-baseline"

  project_name = "my-project"
  environment  = "prod"

  cloudtrail_s3_bucket_name = "my-org-cloudtrail-${data.aws_caller_identity.current.account_id}"
  vpc_id                    = module.networking.vpc_id
  sns_email_endpoint        = "security-alerts@example.com"

  tags = {
    Project     = "my-project"
    Environment = "prod"
    ManagedBy   = "terraform"
  }
}
```

This deploys: GuardDuty (all 7 protections), Security Hub (CIS + FSBP), AWS Config, CloudTrail, Inspector, Macie, KMS keys (per classification level), VPC endpoints, VPC Flow Logs, EventBridge auto-remediation, SNS alerting, and declarative policies.

---

## Deploying the Azure Security Baseline

Each Azure subscription gets the baseline:

```hcl
module "azure_security_baseline" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/azure-security-baseline"

  project_name        = "my-project"
  environment         = "prod"
  location            = "uksouth"
  resource_group_name = azurerm_resource_group.security.name
  tenant_id           = data.azurerm_client_config.current.tenant_id

  tags = {
    Project     = "my-project"
    Environment = "prod"
    ManagedBy   = "terraform"
  }
}
```

This deploys: Defender for Cloud (Standard tier), Azure Policy (CIS + ASB), Activity Log diagnostics, Key Vaults (per classification level), NSG Flow Logs, Sentinel with connectors, and alert action groups.

---

## Deploying Organisation-Level Policies

Deployed once from the management account by the platform team:

```hcl
module "org_policies" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/org-policies"

  target_ou_id = "ou-xxxx-xxxxxxxx"
}
```

This deploys SCPs and RCPs: region deny, EBS direct API deny, root user deny, Lambda org-only access, KMS grant restriction, S3 TLS enforcement, S3 KMS encryption, KMS org-only access.

See `modules/org-policies/README.md` for the full list.

---

## Budget Control

### AWS

```hcl
module "budget" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/budget-control"

  project_name         = "my-project"
  monthly_budget_limit = 5000  # From ADD Cost Analysis
  alert_email          = "tech-lead@example.com"
  environment          = "prod"
}
```

### Azure

```hcl
module "azure_budget" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/azure-budget-control"

  project_name         = "my-project"
  monthly_budget_limit = 5000
  resource_group_id    = azurerm_resource_group.main.id
  alert_email          = "tech-lead@example.com"
}
```

Both alert at 50%, 80%, 100% (actual) and 120% (forecast).

---

## Setting Up Sentinel Connectors (AWS)

AWS logs flow to Sentinel via: Security Hub → EventBridge → S3 → Sentinel data connector.

1. Deploy the security baseline (creates EventBridge rules and S3 delivery)
2. In Azure Portal → Sentinel → Data connectors → Amazon Web Services S3
3. Configure the S3 bucket ARN and IAM role (cross-account)
4. Enable the connector

Zscaler and BeyondTrust have native Sentinel connectors — enable them in the Sentinel data connectors panel.

---

## Creating Repos from Template

Repos must follow the naming standard `[team]-[service]-[type]` in kebab-case and be created from an approved template (enforced via org ruleset). See [Enterprise GitHub Design](../decisions/ENTERPRISE-GITHUB-DESIGN.md) §3 for full policy.

For developers:

```bash
gh repo create Severntrent/[team]-[service]-[type] \
  --template Severntrent/KiroBookOfGuidance \
  --private \
  --clone
```

Or via GitHub UI: Go to `KiroBookOfGuidance` → "Use this template" → "Create a new repository" → Owner: `Severntrent`, Visibility: Private.

After creation, the developer follows the [Developer Guide](DEVELOPER-GUIDE.md).

---

## Managing Agents

Agents in `.kiro/agents/` ship with the template. Every project created from this template inherits them. Manage them here — downstream teams get updates via `template-sync.yml`.

### Shipped agents

| Agent | File | Purpose | Tools |
|---|---|---|---|
| `BookOfG` | `BookOfG.json` | Default — all steering + skills | All |
| `governed-builder` | `governed-builder.json` | Build with enforcement | All (shell restricted) |
| `reviewer` | `reviewer.json` | Read-only security/arch review | Read, grep, glob, code |
| `deployer` | `deployer.json` | Terraform operations | Read, write (.tf only), shell (terraform/checkov only) |
| `onboarding` | `onboarding.json` | New starter guidance | Read, grep, glob |

### Hook scripts (`.kiro/hooks/scripts/`)

These are referenced by agents and run as lifecycle hooks:

| Script | Used by | Trigger | Behaviour |
|---|---|---|---|
| `security-boundary-check.py` | governed-builder, deployer | preToolUse (write) | Blocks wildcard IAM, public access, unencrypted storage, hardcoded secrets (exit 2) |
| `require-tests-for-code.py` | governed-builder | preToolUse (write) | Warns when source code written without test file |
| `detect-design-drift.py` | governed-builder | postToolUse (write) | Warns when model/route/infra changes drift from data contract |
| `check-document-history.py` | governed-builder | postToolUse (write) | Warns when markdown version/date metadata is missing, stale, or inconsistent between header/footer |
| `check-documentation.py` | governed-builder | stop | Checks module-level documentation on modified source files |
| `terraform-fmt-check.py` | deployer | stop | Checks Terraform formatting |

### Adding a new agent

1. Create `.kiro/agents/<name>.json` — see existing agents for the format
2. Define: `name`, `description`, `prompt`, `tools`, `allowedTools`, `resources`, `hooks`
3. Test locally: `kiro-cli chat` then `/agent <name>`
4. Commit to the template repo — downstream projects pick it up via template sync

### Customising agents per project

Downstream projects can override template agents by creating a file with the same name in their `.kiro/agents/`. Local agents take precedence over template agents.

If a project needs stricter or more permissive rules:
1. Copy the template agent to the project's `.kiro/agents/`
2. Modify the prompt, tools, or hooks as needed
3. Document the override reason in an ADR

### Adding a new hook script

1. Create `.kiro/hooks/scripts/<name>.py` (Python 3 for cross-platform compatibility — works on Windows, Linux, macOS)
2. Hook receives JSON on stdin with `hook_event_name`, `tool_name`, `tool_input`
3. Exit 0 = allow, Exit 2 = block (preToolUse only — message via stderr), other = warning
4. Reference it in the agent's `hooks` section as `"python3 .kiro/hooks/scripts/<name>.py"`
5. Test: `echo '{"tool_input":{"path":"test.ts","content":"..."}}' | python3 .kiro/hooks/scripts/<name>.py`

### Governance decisions

| Decision | Rationale |
|---|---|
| Hook scripts warn, not block (most hooks) | Blocking too aggressively interrupts flow; warnings feed back to the AI which self-corrects |
| `security-boundary-check.sh` blocks (exit 2) | Security anti-patterns are never acceptable — hard block is appropriate |
| Reviewer/onboarding are read-only | Separation of concern — assessment agents cannot accidentally modify the codebase |
| Deployer restricts shell via `denyByDefault` | Infrastructure commands are high-impact — allowlist is safer than denylist |

---

## Quarterly Activities

| Activity | Owner | Reference |
|---|---|---|
| Threat model review (all production systems) | Security Architect | design-phase-automation.md |
| Tabletop exercise (rotate scenarios) | CISO | incident-response-standards.md |
| Access review (IAM, BeyondTrust, Cognito/Entra) | Security Team | security-governance-standards.md |
| Sentinel alert tuning (false positive review) | Security Team | security-monitoring-standards.md |
| Vulnerability backlog review | Tech Leads | vulnerability-management-standards.md |
| Security exception review (renew or remediate) | Security Architect | security-governance-standards.md |
| Standards review (new services, trends) | Architecture Team | technical-steering-standards.md |
| Control mapping review (new controls/standards) | Security + Architecture | docs/compliance/control-standard-mapping.md |
| Checkov suppression review | Security Architect | docs/decisions/checkov-suppressions.md |

---

## Kiro IDE and CLI Compatibility

The template supports developers using **Kiro IDE** (spec-driven workflow) and **Kiro CLI** (skill-driven workflow) against the same repo. The architecture is documented in `docs/decisions/ADR-ide-cli-compatibility.md`.

### How it works

| Component | Kiro CLI reads from | Kiro IDE reads from |
|---|---|---|
| Governance standards | `.kiro/settings/*.md` (via BookOfG agent) | `.kiro/steering/project-governance.md` (file references into settings) |
| Agents | `.kiro/agents/*.json` (switch with `/agent`) | `.kiro/agents/*.json` (switch with `/agent` or Shift+Tab) |
| Skills | `.kiro/skills/` (invoked directly) | `.kiro/skills/` (instructed via steering file) |
| Powers / MCP tools | `.kiro/powers/` (loaded by agent) | `.kiro/powers/` (keyword-activated) |
| File-event hooks | Not supported | `.kiro/hooks/` (fire on file events) |
| Agent hooks | `.kiro/hooks/scripts/` (fire on tool use and response) | `.kiro/hooks/scripts/` (fire on tool use and response) |
| Specs | Not used | `.kiro/specs/` (IDE's built-in workflow) |

### The bridge file

`.kiro/steering/project-governance.md` is the bridge. It:
- References the 3 core standards (project-rules, technical-steering, data-protection) so they load in IDE context
- Instructs the IDE to follow skills when relevant work is detected
- Points IDE users at `docs/requirements/` so specs don't contradict approved requirements

### Known limitations

| Limitation | Impact | Mitigation |
|---|---|---|
| IDE spec workflow is not customisable | IDE always generates requirements.md → design.md → tasks.md in `.kiro/specs/` | `design-governance-sync` skill produces governance deliverables from design.md |
| `fileMatch` steering broken in Spec mode ([kirodotdev/Kiro#884](https://github.com/kirodotdev/Kiro/issues/884)) | Only `inclusion: always` works during spec generation | project-governance.md uses `always` inclusion |
| IDE doesn't auto-invoke skills | Skills only fire when user asks or steering instructs | Steering file contains explicit instructions to follow skills |

### Maintaining the bridge

When you update steering standards:
1. If the change affects the 3 core standards (project-rules, technical-steering, data-protection) — IDE users get it automatically via file references
2. If you add a new skill — add a reference to it in `.kiro/steering/project-governance.md`
3. If you add a new settings file — consider whether it needs always-on loading (add to steering) or keyword-triggered loading (covered by powers)

---

## Customisation

### Adding org-specific steering rules

Add a new `.md` file to `.kiro/settings/` — Kiro picks it up automatically. No configuration needed.

### Changing security tooling

If you switch from Zscaler to another proxy, or BeyondTrust to another PAM tool, update `security-monitoring-standards.md` and `incident-response-standards.md`. The Terraform modules don't reference these tools directly.

### Adjusting vulnerability SLAs

Edit the remediation SLA table in `vulnerability-management-standards.md`. The Power tool data regenerates automatically via hook. Update pipeline gate severity levels in `security-scan.yml` if you want to change what blocks a PR.

### Adding AWS Config rules

Add rules to the conformance pack in `modules/security-baseline/config.tf`. They deploy to every account using the module.

### Adding controls to the mapping

Edit `docs/compliance/control-standard-mapping.csv` → hook regenerates the MD → commit both. See [Developer Guide](DEVELOPER-GUIDE.md#maintaining-the-control-standard-mapping) for details.

### Updating steering and notifying teams

1. Update the steering file in this template repo
2. Merge to main
3. Notify project teams (GitHub notification, email, or Teams)
4. Teams run the `compliance-assessment` skill to produce impact assessments
5. ARB reviews and approves/rejects

### Managing GitHub Actions versions

> **Full process:** See [Dependency & Actions Management Runbook](DEPENDENCY-ACTIONS-RUNBOOK.md) for the complete end-to-end process covering all dependency types, SLAs, roles, and governance checks.

When Dependabot raises a major version PR on a downstream repo:

1. Run the `patching-review` skill — it researches the change, verifies SHAs, and produces a decision document in `docs/decisions/patching/`
2. Review and approve the decision document
3. Update template workflows with new SHAs
4. Update `approved_actions.json`
5. Tag a release — downstream repos are notified automatically via `template-sync.yml`

Patch versions auto-merge via `dependabot-auto-merge.yml`. No action needed — **except for workflow file changes**.

#### Workflow file and Dockerfile bumps require manual merge

GitHub does not allow the `GITHUB_TOKEN` to merge PRs that modify `.github/workflows/` files. Additionally, Dockerfile digest changes alter what executable code runs in production containers. Both are classified as **executable infrastructure** per Secure by Design.

When Dependabot proposes a patch bump to an action SHA (e.g. `actions/checkout` in `codeql.yml`) or a base image digest in a Dockerfile, the auto-merge workflow will:
1. Detect the workflow file or Dockerfile change
2. Post a comment explaining manual merge is required
3. Create an issue with step-by-step instructions
4. Skip the auto-merge step

**To merge these PRs:**
1. Run the `patching-review` skill to verify the SHA/digest and assess the change
2. Approve the decision document
3. Merge manually via the GitHub UI or `gh pr merge`

This is by design — it ensures all executable infrastructure modifications pass through human review with cryptographic verification, per `secure-pipeline-standards.md`.

#### Required label setup

Create the `manual-merge-required` label in each repo using this template:

```bash
gh label create "manual-merge-required" --description "PR requires manual merge (workflow file change)" --color "D93F0B"
```

The auto-merge workflow uses this label when creating issues for workflow file bumps.

### Template-sync GitHub App setup (one-time)

The `template-sync.yml` workflow in downstream repos needs read access to this repo's `approved_actions.json`. Set up once at the org level:

1. **Create GitHub App** — Org Settings → Developer settings → GitHub Apps → New
   - Name: `template-sync-reader`
   - Permissions: Repository contents → Read-only
   - Where can this app be installed: Only on this account
   - No webhooks needed
2. **Install the App** on KiroBookOfGuidance only
3. **Add org-level Actions secrets** (Settings → Secrets and variables → Actions):
   - `TEMPLATE_APP_ID` — the numeric app ID
   - `TEMPLATE_APP_PRIVATE_KEY` — the `.pem` private key contents
   - Visibility: All repositories (or selected repos)

Once configured, every repo created from the template will automatically have the weekly drift check working.

### Overriding for a specific project

Per `technical-steering-standards.md`, any standard can be overridden with:
1. An architecture decision in the ADD documenting the exception
2. Approval at the appropriate level (Tech Lead → Solution Architect → Technical Director)
3. A sunset plan if the exception is temporary

---

**Document Version:** 1.3  
**Last Updated:** June 19, 2026
