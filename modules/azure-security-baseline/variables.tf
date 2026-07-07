variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "uksouth"
}

variable "resource_group_name" {
  description = "Resource group for security baseline resources"
  type        = string
}

variable "subscription_id" {
  description = "Azure subscription ID"
  type        = string
}

variable "tags" {
  description = "Common tags applied to all resources"
  type        = map(string)
  default     = {}
}

# Log Analytics / Sentinel
variable "log_analytics_workspace_id" {
  description = "Existing Log Analytics workspace ID for Sentinel. Leave empty to create one."
  type        = string
  default     = ""
}

variable "log_analytics_retention_days" {
  description = "Log retention in days"
  type        = number
  default     = 90
}

# Key Vault
variable "key_vault_administrators" {
  description = "Object IDs of users/groups that can administer Key Vault"
  type        = list(string)
}

variable "tenant_id" {
  description = "Azure AD tenant ID"
  type        = string
}

# Network
variable "vnet_id" {
  description = "VNet ID for NSG flow logs. Leave empty to skip."
  type        = string
  default     = ""
}

variable "subnet_ids" {
  description = "Subnet IDs for private endpoints"
  type        = list(string)
  default     = []
}

# Feature toggles
variable "enable_defender" {
  description = "Enable Microsoft Defender for Cloud"
  type        = bool
  default     = true
}

variable "enable_sentinel" {
  description = "Enable Microsoft Sentinel on the Log Analytics workspace"
  type        = bool
  default     = true
}

variable "enable_policy" {
  description = "Enable Azure Policy assignments"
  type        = bool
  default     = true
}

variable "enable_network_watcher" {
  description = "Enable NSG flow logs (requires vnet_id)"
  type        = bool
  default     = false
}
