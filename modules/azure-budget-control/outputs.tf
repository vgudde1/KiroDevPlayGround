output "budget_id" {
  description = "The ID of the Azure Consumption Budget"
  value       = azurerm_consumption_budget_resource_group.monthly.id
}

output "budget_name" {
  description = "The name of the Azure Consumption Budget"
  value       = azurerm_consumption_budget_resource_group.monthly.name
}

output "monthly_limit" {
  description = "The monthly budget limit"
  value       = var.monthly_budget_limit
}
