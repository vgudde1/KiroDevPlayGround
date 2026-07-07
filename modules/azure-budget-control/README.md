# azure-budget-control Module

Deploys Azure Consumption Budget alerts per `technical-steering-standards.md` cost management requirements.

## Usage

```hcl
module "azure_budget_control" {
  source = "git::https://github.com/Severntrent/SecureByDesign.git//modules/azure-budget-control"

  project_name         = "my-project"
  environment          = "prod"
  resource_group_id    = azurerm_resource_group.main.id
  monthly_budget_limit = 500

  alert_email_addresses = [
    "finops@example.com",
    "tech-lead@example.com",
  ]

  filter_tags = {
    Project = ["my-project"]
  }
}
```

## Variables

| Variable | Required | Description |
|---|---|---|
| `project_name` | ✅ | Project name from the ADD |
| `environment` | ✅ | Environment (dev/staging/prod) |
| `resource_group_id` | ✅ | Resource group ID to scope budget |
| `monthly_budget_limit` | ✅ | Monthly limit in subscription currency |
| `alert_email_addresses` | ✅ | Emails for budget alerts |
| `budget_start_date` | — | Start date in RFC3339 (default: first of current month) |
| `alert_thresholds` | — | Alert thresholds (default: 50%, 80%, 100% actual + 120% forecasted) |
| `filter_tags` | — | Optional tag filters to scope budget |

## Default Alert Thresholds

| Threshold | Type | Notification |
|---|---|---|
| 50% | Actual | Email |
| 80% | Actual | Email |
| 100% | Actual | Email |
| 120% | Forecasted | Email |

Override via the `alert_thresholds` variable.
