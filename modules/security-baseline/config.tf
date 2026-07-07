# AWS Config — Configuration compliance
# Per security-monitoring-standards.md: all resource types, CIS conformance packs
# Uses the AWS Config service-linked role per Config.1 / CIS 3.5
#
# GRACEFUL HANDLING: AWS allows only ONE config recorder per account. If one already
# exists (e.g. from org-level setup), we detect it and skip creation. Conformance
# packs and rules are still managed regardless.

data "external" "config_recorder_status" {
  count = var.enable_config ? 1 : 0

  program = ["bash", "-c", <<-EOT
    RECORDER=$(aws configservice describe-configuration-recorders --query 'ConfigurationRecorders[0].name' --output text 2>/dev/null || echo "None")
    if [ "$RECORDER" != "None" ] && [ "$RECORDER" != "" ]; then
      echo "{\"exists\":\"true\",\"name\":\"$RECORDER\"}"
    else
      echo '{"exists":"false","name":""}'
    fi
  EOT
  ]
}

locals {
  config_already_exists = var.enable_config && try(data.external.config_recorder_status[0].result["exists"], "false") == "true"
  config_recorder_name  = local.config_already_exists ? data.external.config_recorder_status[0].result["name"] : try(aws_config_configuration_recorder.this[0].name, "")
}

# If a recorder already exists, ensure it uses the service-linked role (Config.1 / CIS 3.5)
resource "terraform_data" "config_slr_fix" {
  count = local.config_already_exists ? 1 : 0

  provisioner "local-exec" {
    command = <<-EOT
      aws configservice put-configuration-recorder \
        --configuration-recorder '{"name":"${data.external.config_recorder_status[0].result["name"]}","roleARN":"arn:aws:iam::${var.aws_account_id}:role/aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig","recordingGroup":{"allSupported":true,"includeGlobalResourceTypes":true}}' \
        --region ${data.aws_region.current.name}
    EOT
  }
}

resource "aws_iam_service_linked_role" "config" {
  count            = var.enable_config && !local.config_already_exists ? 1 : 0
  aws_service_name = "config.amazonaws.com"
}

resource "aws_config_configuration_recorder" "this" {
  count    = var.enable_config && !local.config_already_exists ? 1 : 0
  name     = "${var.project_name}-${var.environment}-config"
  role_arn = "arn:aws:iam::${var.aws_account_id}:role/aws-service-role/config.amazonaws.com/AWSServiceRoleForConfig"

  recording_group {
    all_supported                 = true
    include_global_resource_types = true
  }

  depends_on = [aws_iam_service_linked_role.config]
}

resource "aws_config_delivery_channel" "this" {
  count          = var.enable_config && !local.config_already_exists ? 1 : 0
  name           = "${var.project_name}-${var.environment}-config"
  s3_bucket_name = var.cloudtrail_s3_bucket_name
  s3_key_prefix  = "config"
  depends_on     = [aws_config_configuration_recorder.this]
}

resource "aws_config_configuration_recorder_status" "this" {
  # checkov:skip=CKV2_AWS_45:Recorder IS enabled - Checkov cannot evaluate the count conditional statically
  count      = var.enable_config && !local.config_already_exists ? 1 : 0
  name       = aws_config_configuration_recorder.this[0].name
  is_enabled = true
  depends_on = [aws_config_delivery_channel.this]
}

# Conformance pack — CIS Benchmarks (deployed regardless of who created the recorder)
resource "aws_config_conformance_pack" "cis" {
  count = var.enable_config ? 1 : 0
  name  = "${var.project_name}-${var.environment}-cis-benchmark"

  template_body = <<-EOT
    AWSTemplateFormatVersion: "2010-09-09"
    Resources:
      S3BucketPublicReadProhibited:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: s3-bucket-public-read-prohibited
          Source:
            Owner: AWS
            SourceIdentifier: S3_BUCKET_PUBLIC_READ_PROHIBITED
      S3BucketPublicWriteProhibited:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: s3-bucket-public-write-prohibited
          Source:
            Owner: AWS
            SourceIdentifier: S3_BUCKET_PUBLIC_WRITE_PROHIBITED
      EncryptedVolumes:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: encrypted-volumes
          Source:
            Owner: AWS
            SourceIdentifier: ENCRYPTED_VOLUMES
      RdsStorageEncrypted:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: rds-storage-encrypted
          Source:
            Owner: AWS
            SourceIdentifier: RDS_STORAGE_ENCRYPTED
      S3BucketServerSideEncryptionEnabled:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: s3-bucket-server-side-encryption-enabled
          Source:
            Owner: AWS
            SourceIdentifier: S3_BUCKET_SERVER_SIDE_ENCRYPTION_ENABLED
      S3BucketSslRequestsOnly:
        Type: AWS::Config::ConfigRule
        Properties:
          ConfigRuleName: s3-bucket-ssl-requests-only
          Source:
            Owner: AWS
            SourceIdentifier: S3_BUCKET_SSL_REQUESTS_ONLY
  EOT

  depends_on = [aws_config_configuration_recorder_status.this]
}

# Required tags rule (GOV-013) — enforces DataClassification tag
resource "aws_config_config_rule" "required_tags" {
  count = var.enable_config ? 1 : 0
  name  = "${var.project_name}-${var.environment}-required-tags"

  source {
    owner             = "AWS"
    source_identifier = "REQUIRED_TAGS"
  }

  input_parameters = jsonencode({
    tag1Key = "DataClassification"
  })

  depends_on = [aws_config_configuration_recorder_status.this]
}
