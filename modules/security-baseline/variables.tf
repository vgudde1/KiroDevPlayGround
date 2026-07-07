variable "project_name" {
  description = "Project name used for resource naming and tagging"
  type        = string
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
}

variable "aws_account_id" {
  description = "AWS account ID"
  type        = string
}

variable "tags" {
  description = "Common tags applied to all resources"
  type        = map(string)
  default     = {}
}

# CloudTrail
variable "cloudtrail_s3_bucket_name" {
  description = "S3 bucket name for CloudTrail logs. Created externally (typically in a logging account)."
  type        = string
}

variable "cloudtrail_enable_data_events" {
  description = "Enable CloudTrail data events for S3 and Lambda"
  type        = bool
  default     = true
}

# VPC
variable "vpc_id" {
  description = "VPC ID for VPC endpoints and flow logs"
  type        = string
  default     = ""
}

variable "private_subnet_ids" {
  description = "Private subnet IDs for VPC endpoint placement"
  type        = list(string)
  default     = []
}

variable "private_route_table_ids" {
  description = "Route table IDs for S3/DynamoDB gateway endpoints"
  type        = list(string)
  default     = []
}

# KMS
variable "kms_key_administrators" {
  description = "IAM ARNs that can administer KMS keys"
  type        = list(string)
}

# Sentinel integration
variable "sentinel_s3_bucket_name" {
  description = "S3 bucket for security logs forwarded to MS Sentinel. Leave empty to skip."
  type        = string
  default     = ""
}

# Feature toggles
variable "enable_guardduty" {
  description = "Enable GuardDuty — all protections enabled by default (costs $0 when no matching resources exist)"
  type        = bool
  default     = true
}

# Security Hub is MANDATORY — no toggle. It is the central findings aggregator
# that feeds Sentinel and provides compliance scoring. Per cyber team gap analysis
# (May 2026): Security Hub must be enabled in all accounts.

variable "enable_config" {
  description = "Enable AWS Config. Must be true — Security Hub requires Config for control evaluation. Disabling this will cause Config.1 failure and most Security Hub controls to report no data."
  type        = bool
  default     = true

  validation {
    condition     = var.enable_config == true
    error_message = "AWS Config must be enabled (enable_config = true). Security Hub requires Config for control evaluation."
  }
}

variable "enable_inspector" {
  description = "Enable Amazon Inspector"
  type        = bool
  default     = true
}

variable "enable_macie" {
  description = "Enable Amazon Macie"
  type        = bool
  default     = true
}

variable "enable_vpc_endpoints" {
  description = "Enable VPC endpoints (requires vpc_id and private_subnet_ids)"
  type        = bool
  default     = false
}

variable "enable_vpc_flow_logs" {
  description = "Enable VPC Flow Logs (requires vpc_id)"
  type        = bool
  default     = false
}
