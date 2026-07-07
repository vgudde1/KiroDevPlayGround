# EC2 Declarative Policies — Account-level security defaults
# Per cyber team controls: CT.EC2.PV.7, CT.EC2.PV.9, CT.EC2.PV.11
# These are zero-cost, account-level settings that prevent public exposure.

# Block public sharing of EBS snapshots
resource "aws_ebs_snapshot_block_public_access" "this" {
  state = "block-all-sharing"
}

# Block public sharing of AMIs
resource "aws_ec2_image_block_public_access" "this" {
  state = "block-new-sharing"
}

# Disable EC2 serial console access
resource "aws_ec2_serial_console_access" "this" {
  enabled = false
}

# Enforce IMDSv2 as account default for new instances
resource "aws_ec2_instance_metadata_defaults" "this" {
  http_tokens                 = "required"
  http_put_response_hop_limit = 1
  http_endpoint               = "enabled"
}

# Enable EBS encryption by default
resource "aws_ebs_encryption_by_default" "this" {
  enabled = true
}

# S3 Block Public Access at account level (DAT-009)
resource "aws_s3_account_public_access_block" "this" {
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# IAM Access Analyzer (GOV-010)
resource "aws_accessanalyzer_analyzer" "this" {
  analyzer_name = "${var.project_name}-${var.environment}-access-analyzer"
  type          = "ACCOUNT"

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-access-analyzer"
  })
}
