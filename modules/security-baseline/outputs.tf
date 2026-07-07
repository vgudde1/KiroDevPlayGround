output "kms_key_secret_arn" {
  description = "ARN of the KMS key for secret data"
  value       = aws_kms_key.secret.arn
}

output "kms_key_customer_sensitive_arn" {
  description = "ARN of the KMS key for customer sensitive data (PII/GDPR)"
  value       = aws_kms_key.customer_sensitive.arn
}

output "kms_key_commercially_sensitive_arn" {
  description = "ARN of the KMS key for commercially sensitive data"
  value       = aws_kms_key.commercially_sensitive.arn
}

output "security_alerts_sns_topic_arn" {
  description = "SNS topic ARN for security alerts (subscribe PagerDuty/Opsgenie)"
  value       = aws_sns_topic.security_alerts.arn
}

output "guardduty_detector_id" {
  description = "GuardDuty detector ID"
  value       = var.enable_guardduty ? local.guardduty_detector_id : ""
}

output "config_recorder_id" {
  description = "AWS Config recorder ID"
  value       = var.enable_config ? local.config_recorder_name : ""
}
