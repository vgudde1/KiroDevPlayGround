output "key_vault_secret_id" {
  description = "Key Vault ID for secret data"
  value       = azurerm_key_vault.secret.id
}

output "key_vault_secret_uri" {
  description = "Key Vault URI for secret data"
  value       = azurerm_key_vault.secret.vault_uri
}

output "key_vault_customer_sensitive_id" {
  description = "Key Vault ID for customer sensitive data (PII/GDPR)"
  value       = azurerm_key_vault.customer_sensitive.id
}

output "key_vault_customer_sensitive_uri" {
  description = "Key Vault URI for customer sensitive data (PII/GDPR)"
  value       = azurerm_key_vault.customer_sensitive.vault_uri
}

output "key_vault_commercially_sensitive_id" {
  description = "Key Vault ID for commercially sensitive data"
  value       = azurerm_key_vault.commercially_sensitive.id
}

output "key_vault_commercially_sensitive_uri" {
  description = "Key Vault URI for commercially sensitive data"
  value       = azurerm_key_vault.commercially_sensitive.vault_uri
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace ID (Sentinel)"
  value       = local.workspace_id
}

output "security_action_group_id" {
  description = "Action group ID for security alerts (subscribe PagerDuty/Opsgenie)"
  value       = azurerm_monitor_action_group.security.id
}
