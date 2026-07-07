# EventBridge — Automated security response
# Per security-monitoring-standards.md: auto-remediate public S3, open SGs, root login alerts

# SNS topic for security alerts
resource "aws_sns_topic" "security_alerts" {
  # checkov:skip=CKV_AWS_26:Alert metadata only (severity, resource ARN) - not PII/secrets. TLS in transit.
  name = "${var.project_name}-${var.environment}-security-alerts"
  tags = var.tags
}

# Rule: GuardDuty high/critical findings → SNS
resource "aws_cloudwatch_event_rule" "guardduty_high" {
  count       = var.enable_guardduty ? 1 : 0
  name        = "${var.project_name}-${var.environment}-guardduty-high"
  description = "GuardDuty high/critical findings"

  event_pattern = jsonencode({
    source      = ["aws.guardduty"]
    detail-type = ["GuardDuty Finding"]
    detail = {
      severity = [{ numeric = [">=", 7] }]
    }
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "guardduty_sns" {
  count     = var.enable_guardduty ? 1 : 0
  rule      = aws_cloudwatch_event_rule.guardduty_high[0].name
  target_id = "security-alerts"
  arn       = aws_sns_topic.security_alerts.arn
}

# Rule: Security Hub critical findings → SNS (always deployed — Security Hub is mandatory)
resource "aws_cloudwatch_event_rule" "securityhub_critical" {
  name        = "${var.project_name}-${var.environment}-securityhub-critical"
  description = "Security Hub critical findings"

  event_pattern = jsonencode({
    source      = ["aws.securityhub"]
    detail-type = ["Security Hub Findings - Imported"]
    detail = {
      findings = {
        Severity = { Label = ["CRITICAL"] }
        Workflow = { Status = ["NEW"] }
      }
    }
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "securityhub_sns" {
  rule      = aws_cloudwatch_event_rule.securityhub_critical.name
  target_id = "security-alerts"
  arn       = aws_sns_topic.security_alerts.arn
}

# Rule: Root account login → SNS
resource "aws_cloudwatch_event_rule" "root_login" {
  name        = "${var.project_name}-${var.environment}-root-login"
  description = "Root account console login"

  event_pattern = jsonencode({
    source      = ["aws.signin"]
    detail-type = ["AWS Console Sign In via CloudTrail"]
    detail = {
      userIdentity = { type = ["Root"] }
    }
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "root_login_sns" {
  rule      = aws_cloudwatch_event_rule.root_login.name
  target_id = "security-alerts"
  arn       = aws_sns_topic.security_alerts.arn
}

# Allow EventBridge to publish to SNS
resource "aws_sns_topic_policy" "security_alerts" {
  arn = aws_sns_topic.security_alerts.arn

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Sid       = "AllowEventBridge"
      Effect    = "Allow"
      Principal = { Service = "events.amazonaws.com" }
      Action    = "sns:Publish"
      Resource  = aws_sns_topic.security_alerts.arn
    }]
  })
}
