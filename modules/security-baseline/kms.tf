# KMS — Customer-managed keys per data classification level
# Per data-protection-standards.md: CMK for secret/customer-sensitive/commercially-sensitive
# Per Security Hub: Key policies must not grant account-wide access via root principal
# Pattern: EnableIAMPolicies with PrincipalAccount condition allows IAM-based delegation
# without making the key "publicly accessible". Services (Lambda, DynamoDB) get access
# via their IAM role policies, not the key policy directly.

resource "aws_kms_key" "secret" {
  description             = "${var.project_name}-${var.environment}-secret-data"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EnableIAMPolicies"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
        Condition = {
          StringEquals = { "aws:PrincipalAccount" = var.aws_account_id }
        }
      },
      {
        Sid       = "KeyAdministration"
        Effect    = "Allow"
        Principal = { AWS = var.kms_key_administrators }
        Action = [
          "kms:Create*", "kms:Describe*", "kms:Enable*", "kms:List*",
          "kms:Put*", "kms:Update*", "kms:Revoke*", "kms:Disable*",
          "kms:Get*", "kms:Delete*", "kms:TagResource", "kms:UntagResource",
          "kms:ScheduleKeyDeletion", "kms:CancelKeyDeletion"
        ]
        Resource = "*"
      }
    ]
  })

  tags = merge(var.tags, {
    Name               = "${var.project_name}-${var.environment}-secret"
    DataClassification = "secret"
  })
}

resource "aws_kms_alias" "secret" {
  name          = "alias/${var.project_name}-${var.environment}-secret"
  target_key_id = aws_kms_key.secret.key_id
}

resource "aws_kms_key" "customer_sensitive" {
  description             = "${var.project_name}-${var.environment}-customer-sensitive-data"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EnableIAMPolicies"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
        Condition = {
          StringEquals = { "aws:PrincipalAccount" = var.aws_account_id }
        }
      },
      {
        Sid       = "KeyAdministration"
        Effect    = "Allow"
        Principal = { AWS = var.kms_key_administrators }
        Action = [
          "kms:Create*", "kms:Describe*", "kms:Enable*", "kms:List*",
          "kms:Put*", "kms:Update*", "kms:Revoke*", "kms:Disable*",
          "kms:Get*", "kms:Delete*", "kms:TagResource", "kms:UntagResource",
          "kms:ScheduleKeyDeletion", "kms:CancelKeyDeletion"
        ]
        Resource = "*"
      }
    ]
  })

  tags = merge(var.tags, {
    Name               = "${var.project_name}-${var.environment}-customer-sensitive"
    DataClassification = "customer-sensitive"
  })
}

resource "aws_kms_alias" "customer_sensitive" {
  name          = "alias/${var.project_name}-${var.environment}-customer-sensitive"
  target_key_id = aws_kms_key.customer_sensitive.key_id
}

resource "aws_kms_key" "commercially_sensitive" {
  description             = "${var.project_name}-${var.environment}-commercially-sensitive-data"
  deletion_window_in_days = 30
  enable_key_rotation     = true

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "EnableIAMPolicies"
        Effect    = "Allow"
        Principal = { AWS = "arn:aws:iam::${var.aws_account_id}:root" }
        Action    = "kms:*"
        Resource  = "*"
        Condition = {
          StringEquals = { "aws:PrincipalAccount" = var.aws_account_id }
        }
      },
      {
        Sid       = "KeyAdministration"
        Effect    = "Allow"
        Principal = { AWS = var.kms_key_administrators }
        Action = [
          "kms:Create*", "kms:Describe*", "kms:Enable*", "kms:List*",
          "kms:Put*", "kms:Update*", "kms:Revoke*", "kms:Disable*",
          "kms:Get*", "kms:Delete*", "kms:TagResource", "kms:UntagResource",
          "kms:ScheduleKeyDeletion", "kms:CancelKeyDeletion"
        ]
        Resource = "*"
      },
      {
        Sid       = "AllowCloudTrail"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action = [
          "kms:GenerateDataKey*", "kms:DescribeKey"
        ]
        Resource = "*"
      }
    ]
  })

  tags = merge(var.tags, {
    Name               = "${var.project_name}-${var.environment}-commercially-sensitive"
    DataClassification = "commercially-sensitive"
  })
}

resource "aws_kms_alias" "commercially_sensitive" {
  name          = "alias/${var.project_name}-${var.environment}-commercially-sensitive"
  target_key_id = aws_kms_key.commercially_sensitive.key_id
}
