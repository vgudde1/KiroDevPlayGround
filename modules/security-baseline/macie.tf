# Amazon Macie — Sensitive data discovery
# Per data-protection-standards.md: enabled in all accounts with S3 buckets
#
# GRACEFUL HANDLING: If Macie is already enabled (e.g. by org management account),
# we skip enablement but still configure export if sentinel bucket is provided.

data "external" "macie_status" {
  count = var.enable_macie ? 1 : 0

  program = ["bash", "-c", <<-EOT
    STATUS=$(aws macie2 get-macie-session --query 'status' --output text 2>/dev/null || echo "DISABLED")
    if [ "$STATUS" = "ENABLED" ] || [ "$STATUS" = "PAUSED" ]; then
      echo '{"enabled":"true"}'
    else
      echo '{"enabled":"false"}'
    fi
  EOT
  ]
}

locals {
  macie_already_enabled = var.enable_macie && try(data.external.macie_status[0].result["enabled"], "false") == "true"
}

resource "aws_macie2_account" "this" {
  count = var.enable_macie && !local.macie_already_enabled ? 1 : 0
}

resource "aws_macie2_classification_export_configuration" "this" {
  count = var.enable_macie && var.sentinel_s3_bucket_name != "" ? 1 : 0

  depends_on = [aws_macie2_account.this]

  s3_destination {
    bucket_name = var.sentinel_s3_bucket_name
    key_prefix  = "macie-findings/"
    kms_key_arn = aws_kms_key.commercially_sensitive.arn
  }
}
