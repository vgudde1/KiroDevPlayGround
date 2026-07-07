# security-baseline Module

Deploys all mandatory AWS detective and responsive security services per `security-monitoring-standards.md` and `data-protection-standards.md`.

## What's Included

| Service | File | Purpose |
|---|---|---|
| AWS GuardDuty | `guardduty.tf` | Threat detection — all protection types enabled |
| AWS Security Hub | `securityhub.tf` | Centralised findings — CIS + FSBP + NIST 800-53 |
| AWS Config | `config.tf` | Configuration compliance — all resource types |
| Amazon Inspector | `inspector.tf` | Vulnerability scanning — EC2, Lambda, ECR |
| Amazon Macie | `macie.tf` | Sensitive data discovery — S3 buckets |
| AWS CloudTrail | `cloudtrail.tf` | API audit logging — multi-region, data events |
| KMS Keys | `kms.tf` | Per-classification encryption keys (secret, customer-sensitive, commercially-sensitive) |
| EventBridge + SNS | `eventbridge.tf` | Security alerting and Sentinel forwarding |
| Auto-Remediation | `auto-remediation.tf` | Lambda functions to block public S3 and open SGs |
| VPC Endpoints | `vpc-endpoints.tf` | Zero Trust networking (S3, DynamoDB, KMS, etc.) |
| VPC Flow Logs | `vpc-endpoints.tf` | Network traffic logging |
| Declarative Policies | `declarative-policies.tf` | Account-level defaults (IMDSv2, EBS encryption, S3 block public) |
| IAM Access Analyzer | `declarative-policies.tf` | Unused access detection |

## Usage

```hcl
module "security_baseline" {
  source = "git::https://github.com/Severntrent/SecureByDesign.git//modules/security-baseline"

  project_name   = "my-project"
  environment    = "prod"
  aws_account_id = data.aws_caller_identity.current.account_id

  cloudtrail_s3_bucket_name     = "my-org-security-logs-123456789012"
  cloudtrail_enable_data_events = true
  kms_key_administrators        = ["arn:aws:iam::123456789012:role/SecurityAdmin"]

  # VPC (optional — omit for serverless-only)
  enable_vpc_endpoints    = true
  enable_vpc_flow_logs    = true
  vpc_id                  = module.vpc.vpc_id
  private_subnet_ids      = module.vpc.private_subnet_ids
  private_route_table_ids = module.vpc.private_route_table_ids

  sentinel_s3_bucket_name = "my-org-sentinel-ingest"

  tags = {
    Project     = "my-project"
    Environment = "prod"
    Owner       = "platform-team"
    CostCenter  = "engineering"
    ManagedBy   = "terraform"
  }
}
```

## Variables

| Variable | Required | Description |
|---|---|---|
| `project_name` | ✅ | Project name for resource naming |
| `environment` | ✅ | Environment (dev, staging, prod) |
| `aws_account_id` | ✅ | AWS account ID |
| `cloudtrail_s3_bucket_name` | ✅ | S3 bucket for CloudTrail logs |
| `kms_key_administrators` | ✅ | IAM ARNs that can administer KMS keys |
| `vpc_id` | — | VPC ID (required if enabling VPC endpoints/flow logs) |
| `private_subnet_ids` | — | Subnet IDs for VPC endpoint placement |
| `private_route_table_ids` | — | Route table IDs for gateway endpoints |
| `sentinel_s3_bucket_name` | — | S3 bucket for Sentinel integration |
| `enable_guardduty` | — | Enable GuardDuty (default: true) |
| `enable_config` | — | Enable Config (default: true, validation enforces true) |
| `enable_inspector` | — | Enable Inspector (default: true) |
| `enable_macie` | — | Enable Macie (default: true) |
| `enable_vpc_endpoints` | — | Enable VPC endpoints (default: false) |
| `enable_vpc_flow_logs` | — | Enable VPC Flow Logs (default: false) |

## Outputs

| Output | Description |
|---|---|
| `kms_key_secret_arn` | KMS key ARN for secret data |
| `kms_key_customer_sensitive_arn` | KMS key ARN for customer sensitive data |
| `kms_key_commercially_sensitive_arn` | KMS key ARN for commercially sensitive data |
| `security_alerts_sns_topic_arn` | SNS topic for PagerDuty subscription |
| `guardduty_detector_id` | GuardDuty detector ID |
| `config_recorder_id` | AWS Config recorder ID |

## Graceful Handling

The module detects pre-existing services (common when org-level controls exist) and skips creation while still managing configuration:

- **GuardDuty:** detects existing detector, manages features only
- **Security Hub:** detects existing enablement, manages standards subscriptions
- **AWS Config:** detects existing recorder, applies conformance packs
- **Macie:** detects existing enablement, configures export

## Relationship to org-policies

- **org-policies** = preventive guardrails (SCPs/RCPs) at the OU level
- **security-baseline** = detective + responsive controls per account

Both are required.
