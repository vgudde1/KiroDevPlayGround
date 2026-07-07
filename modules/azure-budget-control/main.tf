resource "azurerm_consumption_budget_resource_group" "monthly" {
  name              = "${var.project_name}-${var.environment}-monthly-budget"
  resource_group_id = var.resource_group_id
  amount            = var.monthly_budget_limit
  time_grain        = "Monthly"

  time_period {
    start_date = var.budget_start_date
  }

  dynamic "notification" {
    for_each = var.alert_thresholds
    content {
      operator       = notification.value.operator
      threshold      = notification.value.threshold
      threshold_type = notification.value.threshold_type
      contact_emails = var.alert_email_addresses
      enabled        = true
    }
  }

  dynamic "filter" {
    for_each = length(var.filter_tags) > 0 ? [1] : []
    content {
      dynamic "tag" {
        for_each = var.filter_tags
        content {
          name   = tag.key
          values = tag.value
        }
      }
    }
  }
}
