output "budget_id" {
  description = "The ID of the AWS Budget"
  value       = aws_budgets_budget.monthly.id
}

output "budget_name" {
  description = "The name of the AWS Budget"
  value       = aws_budgets_budget.monthly.name
}

output "monthly_limit" {
  description = "The monthly budget limit in USD"
  value       = var.monthly_budget_limit
}
