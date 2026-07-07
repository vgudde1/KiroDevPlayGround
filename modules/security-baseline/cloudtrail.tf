# CloudTrail — API audit logging
# Per security-monitoring-standards.md: all regions, management + data events for S3/Lambda
# Skipped if no S3 bucket is provided (bucket must exist externally).

resource "aws_cloudtrail" "this" {
  # checkov:skip=CKV_AWS_252:Alerting via EventBridge→SNS, not CloudTrail→SNS directly
  # checkov:skip=CKV2_AWS_10:CloudWatch Logs integration is environment-gated (prod only) - see README
  count                         = var.cloudtrail_s3_bucket_name != "" ? 1 : 0
  name                          = "${var.project_name}-${var.environment}-trail"
  s3_bucket_name                = var.cloudtrail_s3_bucket_name
  s3_key_prefix                 = "cloudtrail"
  include_global_service_events = true
  is_multi_region_trail         = true
  enable_log_file_validation    = true
  kms_key_id                    = aws_kms_key.commercially_sensitive.arn

  dynamic "event_selector" {
    for_each = var.cloudtrail_enable_data_events ? [1] : []
    content {
      read_write_type           = "All"
      include_management_events = true

      data_resource {
        type   = "AWS::S3::Object"
        values = ["arn:aws:s3"]
      }

      data_resource {
        type   = "AWS::Lambda::Function"
        values = ["arn:aws:lambda"]
      }
    }
  }

  tags = merge(var.tags, {
    Name = "${var.project_name}-${var.environment}-trail"
  })
}
