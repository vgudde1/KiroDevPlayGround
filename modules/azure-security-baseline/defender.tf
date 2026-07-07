# Microsoft Defender for Cloud — Threat detection + vulnerability scanning
# Azure equivalent of: GuardDuty + Inspector + Security Hub

resource "azurerm_security_center_subscription_pricing" "vms" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "VirtualMachines"
}

resource "azurerm_security_center_subscription_pricing" "app_services" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "AppServices"
}

resource "azurerm_security_center_subscription_pricing" "storage" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "StorageAccounts"
}

resource "azurerm_security_center_subscription_pricing" "sql" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "SqlServers"
}

resource "azurerm_security_center_subscription_pricing" "key_vaults" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "KeyVaults"
}

resource "azurerm_security_center_subscription_pricing" "arm" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "Arm"
}

resource "azurerm_security_center_subscription_pricing" "containers" {
  count         = var.enable_defender ? 1 : 0
  tier          = "Standard"
  resource_type = "Containers"
}

# Auto-provisioning of Log Analytics agent
resource "azurerm_security_center_auto_provisioning" "this" {
  count          = var.enable_defender ? 1 : 0
  auto_provision = "On"
}

# Send Defender alerts to the Log Analytics workspace (→ Sentinel)
resource "azurerm_security_center_workspace" "this" {
  count        = var.enable_defender && local.workspace_id != "" ? 1 : 0
  scope        = "/subscriptions/${var.subscription_id}"
  workspace_id = local.workspace_id
}
