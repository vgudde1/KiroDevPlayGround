# org-policies Module

Deploys organisation-level preventive controls (SCPs and RCPs) to AWS Organizations OUs.

These are deployed **once** by the platform team at the org level. They protect all accounts in the target OUs regardless of what individual accounts deploy.

## What's Included

### Service Control Policies (SCPs)
| Policy | Control Reference | What It Does |
|---|---|---|
| Region deny | CT.MULTISERVICE.PV.1 | Restricts workloads to allowed regions |
| EBS Direct API deny | CT.EC2.PV.4 | Blocks EBS snapshot direct read/write APIs |
| Root user deny | AWS-GR_RESTRICT_ROOT_USER | Blocks all root user actions |
| Lambda org-only | CT.LAMBDA.PV.2 | Prevents Lambda public access |
| KMS grant restriction | CT.KMS.PV.1 | Limits KMS grants to AWS services only |

### Resource Control Policies (RCPs)
| Policy | Control Reference | What It Does |
|---|---|---|
| S3 require TLS | CT.S3.PV.5 | Denies unencrypted S3 connections |
| S3 require KMS | CT.S3.PV.6 | Requires SSE-KMS on all uploads |
| KMS org-only | CT.KMS.PV.7 | Restricts KMS access to org principals |

## Usage

```hcl
module "org_policies" {
  source = "git::https://github.com/Severntrent/KiroBookOfGuidance.git//modules/org-policies"

  organization_id = "o-abc123def4"
  target_ou_ids   = ["ou-xxxx-workloads", "ou-xxxx-sandbox"]
  allowed_regions = ["eu-west-2", "eu-west-1"]

  tags = {
    ManagedBy = "terraform"
    Owner     = "platform-team"
  }
}
```

## Prerequisites

- Terraform must run with org management account credentials
- SCPs and RCPs must be enabled in AWS Organizations
- Target OUs must exist

## Relationship to security-baseline Module

- **org-policies** = preventive guardrails at the org level (platform team deploys once)
- **security-baseline** = detective + responsive controls per account (deployed in every account)

Both are required. Org policies prevent bad actions; the baseline detects drift and responds.
