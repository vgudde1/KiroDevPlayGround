# Amazon Inspector — Vulnerability scanning
# Per security-monitoring-standards.md: EC2, Lambda, ECR scanning

resource "aws_inspector2_enabler" "this" {
  count          = var.enable_inspector ? 1 : 0
  account_ids    = [var.aws_account_id]
  resource_types = ["EC2", "ECR", "LAMBDA"]
}
