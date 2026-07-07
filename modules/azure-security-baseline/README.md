# azure-security-baseline Module

Deploys all mandatory Azure security services per `security-monitoring-standards.md` and `data-protection-standards.md`.

## What's Included

| Service | File | Purpose |
|---|---|---|
| Microsoft Defender for Cloud | `defender.tf` | Threat detection + vulnerability assessment (Standard tier) |
| Azure Policy | `policy.tf` | CIS Azure Foundations + Azure Security Benchmark |
| Microsoft Sentinel | `sentinel.tf` | SIEM with Entra ID + Defender connectors |
| Azure Key Vault (×3) | `keyvault.tf` | Per-classification vaults (secret, customer-sensitive, commercially-sensitive) |
| Activity Log | `network.tf` | Administrative, Security, Alert, Policy to Log Analytics |
| NSG Flow Logs | `network.tf` | Network traffic logging |
| Monitor Action Group | `network.tf` | Security alerting (PagerDuty subscription point) |

## Usage

```hcl
module "azure_security_baseline" {
  source = "git::https://github.com/Severntrent/SecureByDesign.git//modules/azure-security-baseline"

  project_name        = "my-project"
  environment         = "prod"
  location            = "uksouth"
  resource_group_name = azurerm_resource_group.security.name
  subscription_id     = data.azurerm_client_config.current.subscription_id
  tenant_id           = data.azurerm_client_config.current.tenant_id

  key_vault_administrators = [data.azurerm_client_config.current.object_id]

  enable_network_watcher = true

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
| `project_name` | ✅ | Project name for resource naming |
| `environment` | ✅ | Environment (dev, staging, prod) |
| `location` | — | Azure region (default: uksouth) |
| `resource_group_name` | ✅ | Resource group for security resources |
| `subscription_id` | ✅ | Azure subscription ID |
| `tenant_id` | ✅ | Azure AD tenant ID |
| `key_vault_administrators` | ✅ | Object IDs that can administer Key Vault |
| `log_analytics_workspace_id` | — | Existing workspace ID (creates one if empty) |
| `log_analytics_retention_days` | — | Log retention (default: 90) |
| `enable_defender` | — | Enable Defender for Cloud (default: true) |
| `enable_sentinel` | — | Enable Sentinel (default: true) |
| `enable_policy` | — | Enable Azure Policy (default: true) |
| `enable_network_watcher` | — | Enable NSG flow logs (default: false) |

## Outputs

| Output | Description |
|---|---|
| `key_vault_secret_id` / `_uri` | Key Vault for secret data |
| `key_vault_customer_sensitive_id` / `_uri` | Key Vault for customer sensitive data |
| `key_vault_commercially_sensitive_id` / `_uri` | Key Vault for commercially sensitive data |
| `log_analytics_workspace_id` | Log Analytics workspace (Sentinel) |
| `security_action_group_id` | Action group for PagerDuty subscription |

## Key Vault Configuration

All vaults are created with:

- Premium SKU (HSM-backed)
- Purge protection enabled (90-day retention)
- RBAC authorization (not access policies)
- Network deny-default with Azure Services bypass
- Private Endpoints added by consuming project's networking module
