# budget-control Module

Deploys AWS Budget alerts per `technical-steering-standards.md` cost management requirements.

## Usage

```hcl
module "budget_control" {
  source = "git::https://github.com/Severntrent/SecureByDesign.git//modules/budget-control"

  project_name         = "my-project"
  environment          = "prod"
  monthly_budget_limit = 500

  alert_email_addresses = [
    "finops@example.com",
    "tech-lead@example.com",
  ]

  cost_filters = {
    TagKeyValue = ["user:Project$my-project"]
  }

  tags = {
    Project     = "my-project"
    Environment = "prod"
    ManagedBy   = "terraform"
  }
}
```

## Variables

| Variable | Required | Description |
|---|---|---|
| `project_name` | ✅ | Project name from the ADD |
| `environment` | ✅ | Environment (dev/staging/prod) |
| `monthly_budget_limit` | ✅ | Monthly limit in USD |
| `alert_email_addresses` | ✅ | Emails for budget alerts |
| `alert_thresholds` | — | Alert thresholds (default: 50%, 80%, 100% actual + 120% forecasted) |
| `cost_filters` | — | Optional filters to scope budget |
| `tags` | — | Resource tags |

## Default Alert Thresholds

| Threshold | Type | Notification |
|---|---|---|
| 50% | Actual | Email |
| 80% | Actual | Email |
| 100% | Actual | Email |
| 120% | Forecasted | Email |

Override via the `alert_thresholds` variable.
