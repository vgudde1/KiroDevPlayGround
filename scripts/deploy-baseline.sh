#!/usr/bin/env bash
set -euo pipefail

# SecureByDesign — Security Baseline Deployment Script
# Asks questions, creates state store, generates main.tf, runs terraform init/plan/apply.

RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'; NC='\033[0m'
info()  { echo -e "${GREEN}✓${NC} $1"; }
warn()  { echo -e "${YELLOW}⚠${NC} $1"; }
error() { echo -e "${RED}✗${NC} $1"; exit 1; }
ask()   { local var="$1" prompt="$2" default="${3:-}"
          if [[ -n "$default" ]]; then read -rp "$prompt [$default]: " val; eval "$var=\"${val:-$default}\""
          else read -rp "$prompt: " val; eval "$var=\"$val\""; fi; }

echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║   SecureByDesign — Security Baseline Deployment      ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# --- Cloud provider ---
echo "Which cloud provider?"
echo "  1) AWS"
echo "  2) Azure"
read -rp "Select [1/2]: " CLOUD_CHOICE
case "$CLOUD_CHOICE" in
  1) CLOUD="aws" ;;
  2) CLOUD="azure" ;;
  *) error "Invalid choice" ;;
esac

# --- Common questions ---
ask PROJECT_NAME "Project name (e.g. my-project)" ""
ask ENVIRONMENT "Environment (dev/staging/prod)" "prod"
ask REGION "Region" "$(if [[ $CLOUD == aws ]]; then echo eu-west-2; else echo uksouth; fi)"

# --- Deployment directory ---
ask DEPLOY_DIR "Deployment directory path" "$(pwd)/deployments/${PROJECT_NAME}-${ENVIRONMENT}"
mkdir -p "$DEPLOY_DIR"
info "Using deployment directory: $DEPLOY_DIR"

# ═══════════════════════════════════════════
# AWS Flow
# ═══════════════════════════════════════════
if [[ "$CLOUD" == "aws" ]]; then

  # Verify AWS credentials
  echo ""
  warn "Verifying AWS credentials..."
  if ! ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null); then
    error "Cannot reach AWS. Set AWS_PROFILE or authenticate first."
  fi
  info "Authenticated to account: $ACCOUNT_ID"

  ask ORG_PREFIX "Naming prefix for state store (e.g. myorg-platform)" ""
  STATE_BUCKET="${ORG_PREFIX}-tfstate-${ACCOUNT_ID}"
  LOCK_TABLE="${ORG_PREFIX}-tfstate-lock"

  # --- Create state store ---
  echo ""
  echo "Will create:"
  echo "  S3 bucket:      $STATE_BUCKET"
  echo "  DynamoDB table:  $LOCK_TABLE"

  # Warn if deployment directory has a main.tf with a different backend
  if [[ -f "$DEPLOY_DIR/main.tf" ]]; then
    EXISTING_BUCKET=$(grep -o 'bucket.*=.*"[^"]*"' "$DEPLOY_DIR/main.tf" | head -1 | grep -o '"[^"]*"' | tr -d '"' || echo "")
    EXISTING_TABLE=$(grep -o 'dynamodb_table.*=.*"[^"]*"' "$DEPLOY_DIR/main.tf" | head -1 | grep -o '"[^"]*"' | tr -d '"' || echo "")
    if [[ -n "$EXISTING_BUCKET" && "$EXISTING_BUCKET" != "$STATE_BUCKET" ]]; then
      warn "Existing main.tf uses bucket '$EXISTING_BUCKET' but you specified '$STATE_BUCKET'"
      read -rp "Overwrite? (y/n): " OVERWRITE
      [[ "$OVERWRITE" =~ ^[Yy] ]] || error "Aborted. Edit main.tf manually or choose a different directory."
    fi
  fi

  read -rp "Proceed? (y/n): " CONFIRM
  [[ "$CONFIRM" =~ ^[Yy] ]] || error "Aborted."

  if aws s3api head-bucket --bucket "$STATE_BUCKET" 2>/dev/null; then
    info "Bucket $STATE_BUCKET already exists — skipping."
  else
    aws s3api create-bucket --bucket "$STATE_BUCKET" --region "$REGION" \
      --create-bucket-configuration LocationConstraint="$REGION" >/dev/null
    aws s3api put-bucket-versioning --bucket "$STATE_BUCKET" \
      --versioning-configuration Status=Enabled
    aws s3api put-bucket-encryption --bucket "$STATE_BUCKET" \
      --server-side-encryption-configuration '{
        "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "aws:kms"}, "BucketKeyEnabled": true}]
      }'
    aws s3api put-public-access-block --bucket "$STATE_BUCKET" \
      --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
    info "Created S3 bucket: $STATE_BUCKET"
  fi

  if aws dynamodb describe-table --table-name "$LOCK_TABLE" --region "$REGION" >/dev/null 2>&1; then
    info "DynamoDB table $LOCK_TABLE already exists — skipping."
  else
    aws dynamodb create-table --table-name "$LOCK_TABLE" \
      --attribute-definitions AttributeName=LockID,AttributeType=S \
      --key-schema AttributeName=LockID,KeyType=HASH \
      --billing-mode PAY_PER_REQUEST --region "$REGION" >/dev/null
    info "Created DynamoDB table: $LOCK_TABLE"
    echo "  Waiting for table to become active..."
    aws dynamodb wait table-exists --table-name "$LOCK_TABLE" --region "$REGION"
    info "Table active."
  fi

  # --- Module source ---
  echo ""
  echo "Module source:"
  echo "  1) Remote (git::https://github.com/Severntrent/KiroBookOfGuidance.git)"
  echo "  2) Local path (for testing against local changes)"
  read -rp "Select [1/2]: " SOURCE_CHOICE
  if [[ "$SOURCE_CHOICE" == "2" ]]; then
    ask MODULE_SOURCE "Local path to modules/security-baseline" "$(cd "$(dirname "$0")/.." && pwd)/modules/security-baseline"
    MODULE_SOURCE="${MODULE_SOURCE/#\~/$HOME}"
  else
    MODULE_SOURCE="git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/security-baseline"
  fi

  # --- Module-specific questions ---
  echo ""
  ask CLOUDTRAIL_BUCKET "CloudTrail S3 bucket name (must already exist, or press enter to skip CloudTrail)" ""
  ask KMS_ADMIN_ARN "KMS admin ARN (e.g. arn:aws:iam::${ACCOUNT_ID}:root for account-wide IAM delegation)" "arn:aws:iam::${ACCOUNT_ID}:root"

  echo ""
  echo "Do you have a VPC to protect?"
  read -rp "(y/n): " HAS_VPC
  if [[ "$HAS_VPC" =~ ^[Yy] ]]; then
    ask VPC_ID "VPC ID" ""
    ask SUBNET_IDS "Private subnet IDs (comma-separated)" ""
    ask ROUTE_TABLE_IDS "Private route table IDs (comma-separated)" ""
    VPC_BLOCK=$(cat <<EOF

  enable_vpc_endpoints    = true
  enable_vpc_flow_logs    = true
  vpc_id                  = "$VPC_ID"
  private_subnet_ids      = [$(echo "$SUBNET_IDS" | sed 's/[^,]*/"&"/g')]
  private_route_table_ids = [$(echo "$ROUTE_TABLE_IDS" | sed 's/[^,]*/"&"/g')]
EOF
)
  else
    VPC_BLOCK=""
  fi

  # --- Generate main.tf ---
  cat > "$DEPLOY_DIR/main.tf" <<EOF
terraform {
  backend "s3" {
    bucket         = "$STATE_BUCKET"
    key            = "security-baseline/terraform.tfstate"
    region         = "$REGION"
    dynamodb_table = "$LOCK_TABLE"
    encrypt        = true
  }
}

provider "aws" {
  region = "$REGION"
}

data "aws_caller_identity" "current" {}

module "security_baseline" {
  source = "$MODULE_SOURCE"

  project_name   = "$PROJECT_NAME"
  environment    = "$ENVIRONMENT"
  aws_account_id = data.aws_caller_identity.current.account_id

  cloudtrail_s3_bucket_name = "$CLOUDTRAIL_BUCKET"

  kms_key_administrators = [
    "$KMS_ADMIN_ARN"
  ]
${VPC_BLOCK}

  tags = {
    Project     = "$PROJECT_NAME"
    Environment = "$ENVIRONMENT"
    ManagedBy   = "terraform"
  }
}
EOF
  info "Generated $DEPLOY_DIR/main.tf"

# ═══════════════════════════════════════════
# Azure Flow
# ═══════════════════════════════════════════
elif [[ "$CLOUD" == "azure" ]]; then

  # Verify Azure credentials
  echo ""
  warn "Verifying Azure credentials..."
  if ! SUB_ID=$(az account show --query id -o tsv 2>/dev/null); then
    error "Cannot reach Azure. Run 'az login' first."
  fi
  TENANT_ID=$(az account show --query tenantId -o tsv)
  info "Authenticated to subscription: $SUB_ID"

  ask ORG_PREFIX "Naming prefix for state store (lowercase, no hyphens, e.g. myorgplatform)" ""
  STORAGE_ACCOUNT="${ORG_PREFIX}tfstate"
  RG_NAME="rg-${ORG_PREFIX}-tfstate"
  CONTAINER="tfstate"

  # --- Create state store ---
  echo ""
  echo "Will create:"
  echo "  Resource group:   $RG_NAME"
  echo "  Storage account:  $STORAGE_ACCOUNT"
  echo "  Container:        $CONTAINER"
  read -rp "Proceed? (y/n): " CONFIRM
  [[ "$CONFIRM" =~ ^[Yy] ]] || error "Aborted."

  az group create --name "$RG_NAME" --location "$REGION" -o none
  az storage account create --name "$STORAGE_ACCOUNT" --resource-group "$RG_NAME" \
    --location "$REGION" --sku Standard_LRS --kind StorageV2 \
    --min-tls-version TLS1_2 --allow-blob-public-access false --https-only true -o none
  az storage container create --name "$CONTAINER" --account-name "$STORAGE_ACCOUNT" --auth-mode login -o none
  az lock create --name "DoNotDelete" --resource-group "$RG_NAME" --lock-type CanNotDelete -o none 2>/dev/null || true
  info "Created Azure state store."

  # --- Module source ---
  echo ""
  echo "Module source:"
  echo "  1) Remote (git::https://github.com/Severntrent/KiroBookOfGuidance.git)"
  echo "  2) Local path (for testing against local changes)"
  read -rp "Select [1/2]: " SOURCE_CHOICE
  if [[ "$SOURCE_CHOICE" == "2" ]]; then
    ask MODULE_SOURCE "Local path to modules/azure-security-baseline" "$(cd "$(dirname "$0")/.." && pwd)/modules/azure-security-baseline"
    MODULE_SOURCE="${MODULE_SOURCE/#\~/$HOME}"
  else
    MODULE_SOURCE="git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/azure-security-baseline"
  fi

  # --- Module-specific questions ---
  echo ""
  ask SECURITY_RG "Resource group for security resources" "rg-${PROJECT_NAME}-security-${ENVIRONMENT}"
  ask KV_ADMIN_OID "Key Vault admin Object ID (your user or group)" "$(az ad signed-in-user show --query id -o tsv 2>/dev/null || echo '')"

  echo ""
  echo "Do you have a VNet to protect?"
  read -rp "(y/n): " HAS_VNET
  if [[ "$HAS_VNET" =~ ^[Yy] ]]; then
    ask VNET_ID "VNet resource ID" ""
    ask AZ_SUBNET_IDS "Subnet IDs (comma-separated)" ""
    VNET_BLOCK=$(cat <<EOF

  enable_network_watcher = true
  vnet_id                = "$VNET_ID"
  subnet_ids             = [$(echo "$AZ_SUBNET_IDS" | sed 's/[^,]*/"&"/g')]
EOF
)
  else
    VNET_BLOCK=""
  fi

  # --- Generate main.tf ---
  cat > "$DEPLOY_DIR/main.tf" <<EOF
terraform {
  backend "azurerm" {
    resource_group_name  = "$RG_NAME"
    storage_account_name = "$STORAGE_ACCOUNT"
    container_name       = "$CONTAINER"
    key                  = "security-baseline/terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
  subscription_id = "$SUB_ID"
}

data "azurerm_client_config" "current" {}

resource "azurerm_resource_group" "security" {
  name     = "$SECURITY_RG"
  location = "$REGION"
}

module "azure_security_baseline" {
  source = "$MODULE_SOURCE"

  project_name        = "$PROJECT_NAME"
  environment         = "$ENVIRONMENT"
  location            = "$REGION"
  resource_group_name = azurerm_resource_group.security.name
  subscription_id     = data.azurerm_client_config.current.subscription_id
  tenant_id           = data.azurerm_client_config.current.tenant_id

  key_vault_administrators = [
    "$KV_ADMIN_OID"
  ]
${VNET_BLOCK}

  tags = {
    Project     = "$PROJECT_NAME"
    Environment = "$ENVIRONMENT"
    ManagedBy   = "terraform"
  }
}
EOF
  info "Generated $DEPLOY_DIR/main.tf"
fi

# ═══════════════════════════════════════════
# Terraform init / plan / apply
# ═══════════════════════════════════════════
echo ""
echo "────────────────────────────────────────"
echo "Running Terraform in $DEPLOY_DIR"
echo "────────────────────────────────────────"

cd "$DEPLOY_DIR"

echo ""
info "terraform init"
if ! terraform init; then
  error "terraform init failed. Check that the state store (bucket + DynamoDB table) exists and you have access."
fi

echo ""
info "terraform plan"
if ! terraform plan -out=tfplan; then
  error "terraform plan failed. Check the errors above. Common causes: missing DynamoDB lock table, invalid ARN in kms_key_administrators, or missing CloudTrail bucket."
fi

echo ""
echo "Review the plan above."
read -rp "Apply? (y/n): " APPLY_CONFIRM
if [[ "$APPLY_CONFIRM" =~ ^[Yy] ]]; then
  terraform apply tfplan
  info "Deployment complete!"
  echo ""
  echo "Validate with: ./scripts/validate-baseline.sh"
else
  warn "Plan saved to $DEPLOY_DIR/tfplan — run 'terraform apply tfplan' when ready."
fi
