variable "organization_id" {
  description = "AWS Organization ID"
  type        = string
}

variable "target_ou_ids" {
  description = "OU IDs to attach policies to"
  type        = list(string)
}

variable "allowed_regions" {
  description = "AWS regions allowed for workloads"
  type        = list(string)
  default     = ["eu-west-2", "eu-west-1"]
}

variable "tags" {
  description = "Common tags"
  type        = map(string)
  default     = {}
}
