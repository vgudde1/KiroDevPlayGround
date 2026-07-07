# Network security — NSG flow logs + Activity Log
# Azure equivalent of: VPC Flow Logs + CloudTrail

# Activity Log — send subscription-level audit events to Log Analytics
# Azure equivalent of CloudTrail (management events)
resource "azurerm_monitor_diagnostic_setting" "activity_log" {
  name                       = "${var.project_name}-${var.environment}-activity-log"
  target_resource_id         = "/subscriptions/${var.subscription_id}"
  log_analytics_workspace_id = local.workspace_id

  enabled_log {
    category = "Administrative"
  }

  enabled_log {
    category = "Security"
  }

  enabled_log {
    category = "Alert"
  }

  enabled_log {
    category = "Policy"
  }

  metric {
    category = "AllMetrics"
    enabled  = false
  }
}

# NSG Flow Logs (requires Network Watcher)
resource "azurerm_network_watcher" "this" {
  count               = var.enable_network_watcher ? 1 : 0
  name                = "${var.project_name}-${var.environment}-nw"
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

resource "azurerm_storage_account" "flow_logs" {
  # checkov:skip=CKV2_AZURE_38:Flow logs are ephemeral network telemetry - soft-delete adds cost with no recovery value
  # checkov:skip=CKV2_AZURE_33:Internal infrastructure storage - not accessed by applications
  # checkov:skip=CKV2_AZURE_47:Default already denies blob anonymous access
  # checkov:skip=CKV2_AZURE_40:Network Watcher uses managed identity - no shared keys distributed
  # checkov:skip=CKV2_AZURE_1:Flow logs are Unclassified data - Microsoft-managed encryption sufficient
  # checkov:skip=CKV2_AZURE_41:No SAS tokens generated for this storage account
  count                    = var.enable_network_watcher ? 1 : 0
  name                     = replace("${var.project_name}${var.environment}flow", "-", "")
  location                 = var.location
  resource_group_name      = var.resource_group_name
  account_tier             = "Standard"
  account_replication_type = "LRS"
  min_tls_version          = "TLS1_2"

  tags = var.tags
}

# Action group for security alerts (Azure equivalent of SNS topic)
resource "azurerm_monitor_action_group" "security" {
  name                = "${var.project_name}-${var.environment}-security-alerts"
  resource_group_name = var.resource_group_name
  short_name          = "SecAlerts"
  tags                = var.tags
}

# Alert: Resource deletions in production
resource "azurerm_monitor_activity_log_alert" "resource_delete" {
  count               = var.environment == "prod" ? 1 : 0
  name                = "${var.project_name}-${var.environment}-resource-delete"
  resource_group_name = var.resource_group_name
  location            = "global"
  scopes              = ["/subscriptions/${var.subscription_id}"]

  criteria {
    operation_name = "Microsoft.Resources/subscriptions/resourceGroups/delete"
    category       = "Administrative"
  }

  action {
    action_group_id = azurerm_monitor_action_group.security.id
  }

  tags = var.tags
}
