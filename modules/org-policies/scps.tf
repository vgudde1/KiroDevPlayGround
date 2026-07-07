# Service Control Policies (SCPs)
# Per cyber team controls and SecureByDesign gap analysis (May 2026)
# These are deployed at the OU level by the platform team.

# --- Region Deny SCP ---
# CT.MULTISERVICE.PV.1 / AWS-GR_REGION_DENY
resource "aws_organizations_policy" "region_deny" {
  name        = "region-deny"
  description = "Deny access to AWS services outside allowed regions"
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyOutsideAllowedRegions"
        Effect    = "Deny"
        NotAction = [
          "a4b:*", "acm:*", "aws-marketplace-management:*",
          "aws-marketplace:*", "aws-portal:*", "budgets:*",
          "ce:*", "chime:*", "cloudfront:*", "config:*",
          "cur:*", "directconnect:*", "ec2:DescribeRegions",
          "ec2:DescribeTransitGateways", "ec2:DescribeVpnGateways",
          "fms:*", "globalaccelerator:*", "health:*", "iam:*",
          "importexport:*", "kms:*", "mobileanalytics:*",
          "networkmanager:*", "organizations:*", "pricing:*",
          "route53:*", "route53domains:*", "route53-recovery-cluster:*",
          "route53-recovery-control-config:*", "route53-recovery-readiness:*",
          "s3:GetBucketLocation", "s3:ListAllMyBuckets",
          "shield:*", "sts:*", "support:*", "trustedadvisor:*",
          "waf-regional:*", "waf:*", "wafv2:*", "wellarchitected:*"
        ]
        Resource = "*"
        Condition = {
          StringNotEquals = {
            "aws:RequestedRegion" = var.allowed_regions
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- Deny EBS Direct APIs ---
# CT.EC2.PV.4
resource "aws_organizations_policy" "deny_ebs_direct_apis" {
  name        = "deny-ebs-direct-apis"
  description = "Block EBS direct APIs (snapshot get/put/list changed blocks)"
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "DenyEBSDirectAPIs"
        Effect   = "Deny"
        Action   = ["ebs:GetSnapshotBlock", "ebs:ListChangedBlocks", "ebs:ListSnapshotBlocks", "ebs:PutSnapshotBlock", "ebs:StartSnapshot", "ebs:CompleteSnapshot"]
        Resource = "*"
      }
    ]
  })

  tags = var.tags
}

# --- Restrict Root User ---
# AWS-GR_RESTRICT_ROOT_USER
resource "aws_organizations_policy" "deny_root_actions" {
  name        = "deny-root-user-actions"
  description = "Deny all actions by root user except essential account management"
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyRootUser"
        Effect    = "Deny"
        Action    = "*"
        Resource  = "*"
        Condition = {
          StringLike = {
            "aws:PrincipalArn" = "arn:aws:iam::*:root"
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- Lambda Org-Only Access ---
# CT.LAMBDA.PV.2
resource "aws_organizations_policy" "lambda_org_only" {
  name        = "lambda-org-only-access"
  description = "Require Lambda function policies to grant access only within the org"
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "DenyLambdaPublicPolicy"
        Effect   = "Deny"
        Action   = ["lambda:AddPermission", "lambda:CreateFunctionUrlConfig"]
        Resource = "arn:aws:lambda:*:*:function:*"
        Condition = {
          StringNotEqualsIfExists = {
            "lambda:FunctionUrlAuthType" = "AWS_IAM"
          }
          "ForAnyValue:StringNotLike" = {
            "lambda:Principal" = [
              "arn:aws:iam::*:*",
              "*.amazonaws.com"
            ]
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- KMS Grant Restriction ---
# CT.KMS.PV.1
resource "aws_organizations_policy" "kms_grant_restriction" {
  name        = "kms-grant-service-only"
  description = "Require KMS grants to be issued only to AWS services"
  type        = "SERVICE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "DenyKMSGrantsToNonServices"
        Effect   = "Deny"
        Action   = "kms:CreateGrant"
        Resource = "*"
        Condition = {
          Bool = {
            "kms:GrantIsForAWSResource" = "false"
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- Attach SCPs to target OUs ---
resource "aws_organizations_policy_attachment" "region_deny" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.region_deny.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "deny_ebs_direct" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.deny_ebs_direct_apis.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "deny_root" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.deny_root_actions.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "lambda_org_only" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.lambda_org_only.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "kms_grant" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.kms_grant_restriction.id
  target_id = each.value
}
