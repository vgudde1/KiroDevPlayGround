# Security Hub — MANDATORY — Centralised findings and compliance scoring
# Per security-monitoring-standards.md: CIS Benchmarks + AWS Foundational Security Best Practices + NIST 800-53 rev 5
# Per cyber team gap analysis (May 2026): Security Hub must be enabled in all accounts.
# It is the aggregation point for GuardDuty, Inspector, Config, and Macie findings
# and the primary feed into MS Sentinel via S3 connector.
#
# IMPORTANT: AWS Config must be enabled and recording BEFORE Security Hub standards
# are enabled. Without Config, Security Hub cannot evaluate controls and will report
# Config.1 as failed. The depends_on below enforces this ordering.
#
# GRACEFUL HANDLING: If Security Hub is already enabled (e.g. by org management account),
# we skip creation and only manage standards subscriptions.

data "external" "securityhub_status" {
  program = ["bash", "-c", <<-EOT
    if aws securityhub describe-hub --region ${data.aws_region.current.name} >/dev/null 2>&1; then
      echo '{"enabled":"true"}'
    else
      echo '{"enabled":"false"}'
    fi
  EOT
  ]
}

locals {
  securityhub_already_enabled = data.external.securityhub_status.result["enabled"] == "true"
}

resource "aws_securityhub_account" "this" {
  count                    = local.securityhub_already_enabled ? 0 : 1
  enable_default_standards = false
  auto_enable_controls     = true
}

resource "aws_securityhub_standards_subscription" "cis" {
  depends_on    = [aws_securityhub_account.this, aws_config_configuration_recorder_status.this]
  standards_arn = "arn:aws:securityhub:${data.aws_region.current.id}::standards/cis-aws-foundations-benchmark/v/1.4.0"

  timeouts {
    create = "10m"
  }
}

resource "aws_securityhub_standards_subscription" "foundational" {
  depends_on    = [aws_securityhub_account.this, aws_config_configuration_recorder_status.this]
  standards_arn = "arn:aws:securityhub:${data.aws_region.current.id}::standards/aws-foundational-security-best-practices/v/1.0.0"

  timeouts {
    create = "10m"
  }
}

resource "aws_securityhub_standards_subscription" "nist_800_53" {
  depends_on    = [aws_securityhub_account.this, aws_config_configuration_recorder_status.this]
  standards_arn = "arn:aws:securityhub:${data.aws_region.current.id}::standards/nist-800-53/v/5.0.0"

  timeouts {
    create = "10m"
  }
}

data "aws_region" "current" {}
