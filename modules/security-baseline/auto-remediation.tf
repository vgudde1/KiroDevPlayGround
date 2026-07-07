# Auto-remediation Lambda functions (DET-007, DET-008)
# Triggered by EventBridge when Security Hub detects public S3 or open SGs.

data "aws_iam_policy_document" "remediation_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "remediation" {
  name               = "${var.project_name}-${var.environment}-auto-remediation"
  assume_role_policy = data.aws_iam_policy_document.remediation_assume.json
  tags               = var.tags
}

resource "aws_iam_role_policy" "remediation" {
  name = "auto-remediation"
  role = aws_iam_role.remediation.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "S3Remediation"
        Effect   = "Allow"
        Action   = ["s3:PutBucketPublicAccessBlock", "s3:GetBucketPublicAccessBlock"]
        Resource = "arn:aws:s3:::*"
      },
      {
        Sid      = "SGRemediation"
        Effect   = "Allow"
        Action   = ["ec2:RevokeSecurityGroupIngress", "ec2:DescribeSecurityGroupRules"]
        Resource = "arn:aws:ec2:${data.aws_region.current.name}:${var.aws_account_id}:security-group/*"
      },
      {
        Sid      = "Logging"
        Effect   = "Allow"
        Action   = ["logs:CreateLogGroup", "logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Sid      = "Notify"
        Effect   = "Allow"
        Action   = "sns:Publish"
        Resource = aws_sns_topic.security_alerts.arn
      }
    ]
  })
}

# --- DET-007: Auto-block public S3 buckets ---

resource "aws_lambda_function" "remediate_public_s3" {
  # checkov:skip=CKV_AWS_117:Account-level remediation utility - calls AWS APIs only, VPC adds cost with no security benefit
  # checkov:skip=CKV_AWS_116:EventBridge handles retries - DLQ not needed for synchronous remediation
  # checkov:skip=CKV_AWS_115:Must not be concurrency-limited during security incidents
  # checkov:skip=CKV_AWS_50:Utility function - X-Ray tracing adds no diagnostic value
  # checkov:skip=CKV_AWS_272:Inline zip code managed in version control - code-signing not applicable
  # checkov:skip=CKV_AWS_173:No secrets in environment variables - uses IAM role permissions
  function_name = "${var.project_name}-${var.environment}-remediate-public-s3"
  role          = aws_iam_role.remediation.arn
  runtime       = "python3.12"
  handler       = "index.handler"
  timeout       = 30

  filename         = data.archive_file.remediate_public_s3.output_path
  source_code_hash = data.archive_file.remediate_public_s3.output_base64sha256

  environment {
    variables = {
      SNS_TOPIC_ARN = aws_sns_topic.security_alerts.arn
    }
  }

  tags = var.tags
}

data "archive_file" "remediate_public_s3" {
  type        = "zip"
  output_path = "${path.module}/.build/remediate_public_s3.zip"

  source {
    content  = <<-PYTHON
import boto3, json, os

s3 = boto3.client('s3')
sns = boto3.client('sns')

def handler(event, context):
    detail = event.get('detail', {})
    findings = detail.get('findings', [{}])
    for finding in findings:
        resources = finding.get('Resources', [])
        for resource in resources:
            if resource.get('Type') == 'AwsS3Bucket':
                bucket = resource['Id'].split(':')[-1]
                s3.put_public_access_block(
                    Bucket=bucket,
                    PublicAccessBlockConfiguration={
                        'BlockPublicAcls': True,
                        'IgnorePublicAcls': True,
                        'BlockPublicPolicy': True,
                        'RestrictPublicBuckets': True
                    }
                )
                msg = f"Auto-remediated: blocked public access on S3 bucket {bucket}"
                print(msg)
                sns.publish(TopicArn=os.environ['SNS_TOPIC_ARN'], Subject='S3 Auto-Remediation', Message=msg)
    return {'statusCode': 200}
PYTHON
    filename = "index.py"
  }
}

resource "aws_cloudwatch_event_rule" "public_s3" {
  name        = "${var.project_name}-${var.environment}-public-s3-remediate"
  description = "Trigger remediation when Security Hub detects public S3 bucket"

  event_pattern = jsonencode({
    source      = ["aws.securityhub"]
    detail-type = ["Security Hub Findings - Imported"]
    detail = {
      findings = {
        GeneratorId  = [{ prefix = "security-control/S3." }]
        Severity     = { Label = ["CRITICAL", "HIGH"] }
        Workflow     = { Status = ["NEW"] }
        Compliance   = { Status = ["FAILED"] }
      }
    }
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "public_s3" {
  rule      = aws_cloudwatch_event_rule.public_s3.name
  target_id = "remediate-public-s3"
  arn       = aws_lambda_function.remediate_public_s3.arn
}

resource "aws_lambda_permission" "public_s3" {
  statement_id  = "AllowEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.remediate_public_s3.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.public_s3.arn
}

# --- DET-008: Auto-remove open security group rules ---

resource "aws_lambda_function" "remediate_open_sg" {
  # checkov:skip=CKV_AWS_117:Account-level remediation utility - calls AWS APIs only, VPC adds cost with no security benefit
  # checkov:skip=CKV_AWS_116:EventBridge handles retries - DLQ not needed for synchronous remediation
  # checkov:skip=CKV_AWS_115:Must not be concurrency-limited during security incidents
  # checkov:skip=CKV_AWS_50:Utility function - X-Ray tracing adds no diagnostic value
  # checkov:skip=CKV_AWS_272:Inline zip code managed in version control - code-signing not applicable
  # checkov:skip=CKV_AWS_173:No secrets in environment variables - uses IAM role permissions
  function_name = "${var.project_name}-${var.environment}-remediate-open-sg"
  role          = aws_iam_role.remediation.arn
  runtime       = "python3.12"
  handler       = "index.handler"
  timeout       = 30

  filename         = data.archive_file.remediate_open_sg.output_path
  source_code_hash = data.archive_file.remediate_open_sg.output_base64sha256

  environment {
    variables = {
      SNS_TOPIC_ARN = aws_sns_topic.security_alerts.arn
    }
  }

  tags = var.tags
}

data "archive_file" "remediate_open_sg" {
  type        = "zip"
  output_path = "${path.module}/.build/remediate_open_sg.zip"

  source {
    content  = <<-PYTHON
import boto3, json, os

ec2 = boto3.client('ec2')
sns = boto3.client('sns')

ALLOWED_OPEN_PORTS = [80, 443]

def handler(event, context):
    detail = event.get('detail', {})
    findings = detail.get('findings', [{}])
    for finding in findings:
        resources = finding.get('Resources', [])
        for resource in resources:
            if resource.get('Type') == 'AwsEc2SecurityGroup':
                sg_id = resource['Id'].split('/')[-1]
                rules = ec2.describe_security_group_rules(
                    Filters=[{'Name': 'group-id', 'Values': [sg_id]}]
                )['SecurityGroupRules']
                for rule in rules:
                    if not rule.get('IsEgress') and rule.get('CidrIpv4') == '0.0.0.0/0':
                        port = rule.get('FromPort', 0)
                        if port not in ALLOWED_OPEN_PORTS:
                            ec2.revoke_security_group_ingress(
                                GroupId=sg_id,
                                SecurityGroupRuleIds=[rule['SecurityGroupRuleId']]
                            )
                            msg = f"Auto-remediated: removed 0.0.0.0/0 rule on port {port} from SG {sg_id}"
                            print(msg)
                            sns.publish(TopicArn=os.environ['SNS_TOPIC_ARN'], Subject='SG Auto-Remediation', Message=msg)
    return {'statusCode': 200}
PYTHON
    filename = "index.py"
  }
}

resource "aws_cloudwatch_event_rule" "open_sg" {
  name        = "${var.project_name}-${var.environment}-open-sg-remediate"
  description = "Trigger remediation when Security Hub detects open security group"

  event_pattern = jsonencode({
    source      = ["aws.securityhub"]
    detail-type = ["Security Hub Findings - Imported"]
    detail = {
      findings = {
        GeneratorId  = [{ prefix = "security-control/EC2." }]
        Severity     = { Label = ["CRITICAL", "HIGH"] }
        Workflow     = { Status = ["NEW"] }
        Compliance   = { Status = ["FAILED"] }
      }
    }
  })

  tags = var.tags
}

resource "aws_cloudwatch_event_target" "open_sg" {
  rule      = aws_cloudwatch_event_rule.open_sg.name
  target_id = "remediate-open-sg"
  arn       = aws_lambda_function.remediate_open_sg.arn
}

resource "aws_lambda_permission" "open_sg" {
  statement_id  = "AllowEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.remediate_open_sg.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.open_sg.arn
}
