---
name: "aws-governance"
displayName: "AWS Secure Build (SecureByDesign)"
description: "AWS-specific placement rules, project pitfalls, security baseline, and governance tools"
keywords: ["aws", "lambda", "dynamodb", "s3", "cognito", "guardduty", "security hub", "eu-west-2", "cloudtrail", "inspector", "ecs", "eks", "api gateway", "step functions", "eventbridge", "bedrock", "cloudfront", "websocket", "sqs", "kms"]
author: "Platform Team"
---

# AWS Governance

Loads AWS-specific steering and governance tools when working with AWS infrastructure or services.

## Steering Files to Load

When this power activates, include these files in context:

- `project-rules-aws.md` — AWS-specific pitfalls (Lambda, DynamoDB, S3, Cognito, API Gateway, Inspector, WebSocket, boto3)
- `technology-placement-steering-standards.md` — hosting/placement decisions
- `security-monitoring-standards.md` — security baseline and monitoring
- `data-protection-standards.md` — data classification and encryption

#[[file:.kiro/settings/project-rules-aws.md]]

## Available Tools (via enterprise-governance Power)
- `validate_github_action` — verify action SHAs in CI workflows
- `get_security_requirements(cloud_provider="aws")` — AWS mandatory services checklist
- `get_placement_recommendation` — hosting decision with LOB/gravity analysis
- `classify_field(cloud_provider="aws")` — classification with AWS encryption requirements
- `get_vulnerability_sla` — remediation timelines and pipeline gates
