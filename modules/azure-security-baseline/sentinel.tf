# Microsoft Sentinel — SIEM (native on Azure, no connectors needed)
# Azure equivalent of: Security Hub → EventBridge → S3 → Sentinel connector
# On Azure, Sentinel IS the native SIEM — no forwarding required

locals {
  create_workspace = var.log_analytics_workspace_id == ""
  workspace_id     = local.create_workspace ? azurerm_log_analytics_workspace.this[0].id : var.log_analytics_workspace_id
}

# Log Analytics workspace (create if not provided)
resource "azurerm_log_analytics_workspace" "this" {
  count               = local.create_workspace ? 1 : 0
  name                = "${var.project_name}-${var.environment}-logs"
  location            = var.location
  resource_group_name = var.resource_group_name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_analytics_retention_days

  tags = var.tags
}

# Enable Sentinel on the workspace
resource "azurerm_sentinel_log_analytics_workspace_onboarding" "this" {
  count                  = var.enable_sentinel ? 1 : 0
  workspace_id           = local.workspace_id
  customer_managed_key_enabled = false
}

# Sentinel data connector — Azure Active Directory (Entra ID)
resource "azurerm_sentinel_data_connector_azure_active_directory" "this" {
  count                      = var.enable_sentinel ? 1 : 0
  name                       = "entra-id"
  log_analytics_workspace_id = local.workspace_id
  depends_on                 = [azurerm_sentinel_log_analytics_workspace_onboarding.this]
}

# Sentinel data connector — Microsoft Defender for Cloud
resource "azurerm_sentinel_data_connector_azure_security_center" "this" {
  count                      = var.enable_sentinel && var.enable_defender ? 1 : 0
  name                       = "defender-for-cloud"
  log_analytics_workspace_id = local.workspace_id
  depends_on                 = [azurerm_sentinel_log_analytics_workspace_onboarding.this]
}

# Sentinel analytics rule — Brute force / credential attack
resource "azurerm_sentinel_alert_rule_scheduled" "brute_force" {
  count                      = var.enable_sentinel ? 1 : 0
  name                       = "brute-force-detection"
  display_name               = "Brute force attack detected"
  log_analytics_workspace_id = local.workspace_id
  severity                   = "High"
  query                      = <<-QUERY
    SigninLogs
    | where ResultType == "50126"
    | summarize FailureCount = count() by UserPrincipalName, IPAddress, bin(TimeGenerated, 5m)
    | where FailureCount > 10
  QUERY
  query_frequency            = "PT5M"
  query_period               = "PT5M"
  trigger_operator           = "GreaterThan"
  trigger_threshold          = 0
  enabled                    = true

  depends_on = [azurerm_sentinel_log_analytics_workspace_onboarding.this]
}

# Sentinel analytics rule — Privileged role assignment
resource "azurerm_sentinel_alert_rule_scheduled" "priv_role" {
  count                      = var.enable_sentinel ? 1 : 0
  name                       = "privileged-role-assignment"
  display_name               = "Privileged role assigned"
  log_analytics_workspace_id = local.workspace_id
  severity                   = "High"
  query                      = <<-QUERY
    AuditLogs
    | where OperationName has "Add member to role"
    | where TargetResources has "Global Administrator" or TargetResources has "Privileged Role Administrator"
  QUERY
  query_frequency            = "PT5M"
  query_period               = "PT5M"
  trigger_operator           = "GreaterThan"
  trigger_threshold          = 0
  enabled                    = true

  depends_on = [azurerm_sentinel_log_analytics_workspace_onboarding.this]
}
