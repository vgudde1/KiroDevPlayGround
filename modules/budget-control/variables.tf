variable "project_name" {
  description = "Project name from the ADD"
  type        = string
}

variable "environment" {
  description = "Environment (dev/staging/prod)"
  type        = string
}

variable "monthly_budget_limit" {
  description = "Monthly budget limit in USD from the ADD Cost Analysis section"
  type        = number
}

variable "alert_email_addresses" {
  description = "Email addresses to receive budget alerts"
  type        = list(string)
}

variable "alert_thresholds" {
  description = "Budget alert thresholds as percentages"
  type = list(object({
    threshold  = number
    comparison = string # GREATER_THAN
    type       = string # ACTUAL or FORECASTED
  }))
  default = [
    { threshold = 50, comparison = "GREATER_THAN", type = "ACTUAL" },
    { threshold = 80, comparison = "GREATER_THAN", type = "ACTUAL" },
    { threshold = 100, comparison = "GREATER_THAN", type = "ACTUAL" },
    { threshold = 120, comparison = "GREATER_THAN", type = "FORECASTED" },
  ]
}

variable "cost_filters" {
  description = "Optional cost filters to scope the budget (e.g. by tag, service, or linked account)"
  type        = map(list(string))
  default     = {}
}

variable "tags" {
  description = "Tags to apply to resources"
  type        = map(string)
  default     = {}
}
