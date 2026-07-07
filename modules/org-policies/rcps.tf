# Resource Control Policies (RCPs)
# Per cyber team controls: CT.S3.PV.5, CT.S3.PV.6, CT.S3.PV.2, CT.KMS.PV.7
# RCPs enforce controls on resources regardless of which principal accesses them.

# --- S3: Require SSL/TLS ---
# CT.S3.PV.5
resource "aws_organizations_policy" "s3_require_tls" {
  name        = "s3-require-tls"
  description = "Require encryption in transit for all S3 operations"
  type        = "RESOURCE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyS3InsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = ["arn:aws:s3:::*", "arn:aws:s3:::*/*"]
        Condition = {
          Bool = {
            "aws:SecureTransport" = "false"
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- S3: Require KMS encryption on uploads ---
# CT.S3.PV.6
resource "aws_organizations_policy" "s3_require_kms" {
  name        = "s3-require-kms-encryption"
  description = "Require SSE-KMS for all S3 object uploads"
  type        = "RESOURCE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyS3UploadsWithoutKMS"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:PutObject"
        Resource  = "arn:aws:s3:::*/*"
        Condition = {
          StringNotEqualsIfExists = {
            "s3:x-amz-server-side-encryption" = "aws:kms"
          }
          Null = {
            "s3:x-amz-server-side-encryption" = "true"
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- KMS: Org-only access ---
# CT.KMS.PV.7
resource "aws_organizations_policy" "kms_org_only" {
  name        = "kms-org-only-access"
  description = "Restrict KMS key access to principals within the organization"
  type        = "RESOURCE_CONTROL_POLICY"

  content = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyKMSAccessOutsideOrg"
        Effect    = "Deny"
        Principal = "*"
        Action    = "kms:*"
        Resource  = "*"
        Condition = {
          StringNotEqualsIfExists = {
            "aws:PrincipalOrgID" = var.organization_id
          }
          BoolIfExists = {
            "aws:PrincipalIsAWSService" = "false"
          }
        }
      }
    ]
  })

  tags = var.tags
}

# --- Attach RCPs to target OUs ---
resource "aws_organizations_policy_attachment" "s3_tls" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.s3_require_tls.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "s3_kms" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.s3_require_kms.id
  target_id = each.value
}

resource "aws_organizations_policy_attachment" "kms_org" {
  for_each  = toset(var.target_ou_ids)
  policy_id = aws_organizations_policy.kms_org_only.id
  target_id = each.value
}
