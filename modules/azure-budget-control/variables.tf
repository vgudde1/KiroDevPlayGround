variable "project_name" {
  description = "Project name from the ADD"
  type        = string
}

variable "environment" {
  description = "Environment (dev/staging/prod)"
  type        = string
}

variable "resource_group_id" {
  description = "Resource group ID to scope the budget to"
  type        = string
}

variable "monthly_budget_limit" {
  description = "Monthly budget limit in the subscription currency from the ADD Cost Analysis section"
  type        = number
}

variable "budget_start_date" {
  description = "Budget start date in RFC3339 format (e.g. 2026-06-01T00:00:00Z). Defaults to first of current month."
  type        = string
  default     = null
}

variable "alert_email_addresses" {
  description = "Email addresses to receive budget alerts"
  type        = list(string)
}

variable "alert_thresholds" {
  description = "Budget alert thresholds"
  type = list(object({
    threshold      = number
    operator       = string # GreaterThan or GreaterThanOrEqualTo
    threshold_type = string # Actual or Forecasted
  }))
  default = [
    { threshold = 50, operator = "GreaterThan", threshold_type = "Actual" },
    { threshold = 80, operator = "GreaterThan", threshold_type = "Actual" },
    { threshold = 100, operator = "GreaterThan", threshold_type = "Actual" },
    { threshold = 120, operator = "GreaterThan", threshold_type = "Forecasted" },
  ]
}

variable "filter_tags" {
  description = "Optional tags to filter budget scope"
  type        = map(list(string))
  default     = {}
}
