# Azure Policy — Configuration compliance
# Azure equivalent of: AWS Config + conformance packs

# CIS Microsoft Azure Foundations Benchmark
resource "azurerm_subscription_policy_assignment" "cis" {
  count                = var.enable_policy ? 1 : 0
  name                 = "${var.project_name}-${var.environment}-cis"
  display_name         = "CIS Microsoft Azure Foundations Benchmark"
  subscription_id      = "/subscriptions/${var.subscription_id}"
  policy_definition_id = "/providers/Microsoft.Authorization/policySetDefinitions/1a5bb27d-173f-493e-9568-eb56638dde4d"

  identity {
    type = "SystemAssigned"
  }

  location = var.location
}

# Azure Security Benchmark
resource "azurerm_subscription_policy_assignment" "asb" {
  count                = var.enable_policy ? 1 : 0
  name                 = "${var.project_name}-${var.environment}-asb"
  display_name         = "Azure Security Benchmark"
  subscription_id      = "/subscriptions/${var.subscription_id}"
  policy_definition_id = "/providers/Microsoft.Authorization/policySetDefinitions/1f3afdf9-d0c9-4c3d-847f-89da613e70a8"

  identity {
    type = "SystemAssigned"
  }

  location = var.location
}

# Require encryption on storage accounts
resource "azurerm_subscription_policy_assignment" "storage_encryption" {
  count                = var.enable_policy ? 1 : 0
  name                 = "${var.project_name}-${var.environment}-storage-enc"
  display_name         = "Storage accounts should use customer-managed key for encryption"
  subscription_id      = "/subscriptions/${var.subscription_id}"
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/6fac406b-40ca-413b-bf8e-0bf964659c25"
}

# Require HTTPS on storage accounts
resource "azurerm_subscription_policy_assignment" "storage_https" {
  count                = var.enable_policy ? 1 : 0
  name                 = "${var.project_name}-${var.environment}-storage-https"
  display_name         = "Secure transfer to storage accounts should be enabled"
  subscription_id      = "/subscriptions/${var.subscription_id}"
  policy_definition_id = "/providers/Microsoft.Authorization/policyDefinitions/404c3081-a854-4457-ae30-26a93ef643f9"
}
