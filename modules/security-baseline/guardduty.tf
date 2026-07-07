# GuardDuty — Threat detection (ALL protections enabled)
# Per security-monitoring-standards.md: enabled in all regions with all protection types.
#
# RATIONALE (cyber team gap analysis, May 2026):
# All sub-features are enabled unconditionally because:
# 1. GuardDuty sub-features cost $0 when no matching resources exist
# 2. Enabling after resource deployment creates a detection gap
# 3. "Enable when needed" creates a race condition — the resource exists before protection
# 4. Malware Protection is complementary to endpoint AV (different detection layer)
#
# GRACEFUL HANDLING: If GuardDuty is already enabled (e.g. by org management account),
# we detect the existing detector and manage its features without trying to create a new one.

data "aws_guardduty_detector" "existing" {
  count = var.enable_guardduty ? 1 : 0
}

locals {
  guardduty_already_enabled = var.enable_guardduty && try(data.aws_guardduty_detector.existing[0].id, "") != ""
  guardduty_detector_id     = local.guardduty_already_enabled ? data.aws_guardduty_detector.existing[0].id : try(aws_guardduty_detector.this[0].id, "")
}

resource "aws_guardduty_detector" "this" {
  # checkov:skip=CKV2_AWS_3:Per-account enablement is correct - org-level handled by modules/org-policies
  count  = var.enable_guardduty && !local.guardduty_already_enabled ? 1 : 0
  enable = true

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-guardduty"
  })
}

resource "aws_guardduty_detector_feature" "s3_protection" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "S3_DATA_EVENTS"
  status      = "ENABLED"
}

resource "aws_guardduty_detector_feature" "eks_audit_logs" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "EKS_AUDIT_LOGS"
  status      = "ENABLED"
}

resource "aws_guardduty_detector_feature" "ebs_malware" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "EBS_MALWARE_PROTECTION"
  status      = "ENABLED"
}

resource "aws_guardduty_detector_feature" "lambda_protection" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "LAMBDA_NETWORK_LOGS"
  status      = "ENABLED"
}

resource "aws_guardduty_detector_feature" "rds_protection" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "RDS_LOGIN_EVENTS"
  status      = "ENABLED"
}

resource "aws_guardduty_detector_feature" "runtime_monitoring" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "RUNTIME_MONITORING"
  status      = "ENABLED"

  additional_configuration {
    name   = "ECS_FARGATE_AGENT_MANAGEMENT"
    status = "ENABLED"
  }

  additional_configuration {
    name   = "EC2_AGENT_MANAGEMENT"
    status = "ENABLED"
  }

  additional_configuration {
    name   = "EKS_ADDON_MANAGEMENT"
    status = "ENABLED"
  }
}

resource "aws_guardduty_detector_feature" "eks_runtime" {
  count       = var.enable_guardduty ? 1 : 0
  detector_id = local.guardduty_detector_id
  name        = "EKS_RUNTIME_MONITORING"
  status      = "ENABLED"

  additional_configuration {
    name   = "EKS_ADDON_MANAGEMENT"
    status = "ENABLED"
  }
}
