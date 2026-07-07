# Azure Key Vault — Key management + secrets
# Per data-protection-standards.md: CMK for secret/customer-sensitive (premium/HSM), commercially-sensitive (standard)

resource "azurerm_key_vault" "secret" {
  # checkov:skip=CKV_AZURE_189:Private Endpoints added by consuming project's networking module
  # checkov:skip=CKV2_AZURE_32:Private Endpoints added by consuming project's networking module
  name                       = "${var.project_name}-${var.environment}-secret"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  tenant_id                  = var.tenant_id
  sku_name                   = "premium"
  purge_protection_enabled   = true
  soft_delete_retention_days = 90
  enable_rbac_authorization  = true

  network_acls {
    default_action = "Deny"
    bypass         = "AzureServices"
  }

  tags = merge(var.tags, {
    DataClassification = "secret"
  })
}

resource "azurerm_key_vault" "customer_sensitive" {
  # checkov:skip=CKV_AZURE_189:Private Endpoints added by consuming project's networking module
  # checkov:skip=CKV2_AZURE_32:Private Endpoints added by consuming project's networking module
  name                       = "${var.project_name}-${var.environment}-custsens"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  tenant_id                  = var.tenant_id
  sku_name                   = "premium"
  purge_protection_enabled   = true
  soft_delete_retention_days = 90
  enable_rbac_authorization  = true

  network_acls {
    default_action = "Deny"
    bypass         = "AzureServices"
  }

  tags = merge(var.tags, {
    DataClassification = "customer-sensitive"
  })
}

resource "azurerm_key_vault" "commercially_sensitive" {
  # checkov:skip=CKV_AZURE_189:Private Endpoints added by consuming project's networking module
  # checkov:skip=CKV2_AZURE_32:Private Endpoints added by consuming project's networking module
  name                       = "${var.project_name}-${var.environment}-commsens"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  tenant_id                  = var.tenant_id
  sku_name                   = "standard"
  purge_protection_enabled   = true
  soft_delete_retention_days = 90
  enable_rbac_authorization  = true

  network_acls {
    default_action = "Deny"
    bypass         = "AzureServices"
  }

  tags = merge(var.tags, {
    DataClassification = "commercially-sensitive"
  })
}

# Grant Key Vault Administrator to specified principals
resource "azurerm_role_assignment" "kv_admin_secret" {
  for_each             = toset(var.key_vault_administrators)
  scope                = azurerm_key_vault.secret.id
  role_definition_name = "Key Vault Administrator"
  principal_id         = each.value
}

resource "azurerm_role_assignment" "kv_admin_customer_sensitive" {
  for_each             = toset(var.key_vault_administrators)
  scope                = azurerm_key_vault.customer_sensitive.id
  role_definition_name = "Key Vault Administrator"
  principal_id         = each.value
}

resource "azurerm_role_assignment" "kv_admin_commercially_sensitive" {
  for_each             = toset(var.key_vault_administrators)
  scope                = azurerm_key_vault.commercially_sensitive.id
  role_definition_name = "Key Vault Administrator"
  principal_id         = each.value
}

# Diagnostic settings — send Key Vault audit logs to Log Analytics
resource "azurerm_monitor_diagnostic_setting" "kv_secret" {
  name                       = "kv-secret-diag"
  target_resource_id         = azurerm_key_vault.secret.id
  log_analytics_workspace_id = local.workspace_id

  enabled_log {
    category = "AuditEvent"
  }

  metric {
    category = "AllMetrics"
    enabled  = false
  }
}

resource "azurerm_monitor_diagnostic_setting" "kv_customer_sensitive" {
  name                       = "kv-customer-sensitive-diag"
  target_resource_id         = azurerm_key_vault.customer_sensitive.id
  log_analytics_workspace_id = local.workspace_id

  enabled_log {
    category = "AuditEvent"
  }

  metric {
    category = "AllMetrics"
    enabled  = false
  }
}

resource "azurerm_monitor_diagnostic_setting" "kv_commercially_sensitive" {
  name                       = "kv-commercially-sensitive-diag"
  target_resource_id         = azurerm_key_vault.commercially_sensitive.id
  log_analytics_workspace_id = local.workspace_id

  enabled_log {
    category = "AuditEvent"
  }

  metric {
    category = "AllMetrics"
    enabled  = false
  }
}
