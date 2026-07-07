"""Enterprise Governance MCP Server — Tier 1 Tools.

Provides deterministic governance lookups and decision support.
Data sourced from generated JSON files (derived from steering markdown).
"""

import json
import logging
import sys
from pathlib import Path
from mcp.server.fastmcp import FastMCP

# Force all logging to stderr so it doesn't corrupt the stdio JSON-RPC stream
logging.basicConfig(stream=sys.stderr, level=logging.WARNING)

DATA_DIR = Path(__file__).resolve().parent / "data"

mcp = FastMCP("enterprise-governance")


def _load(filename: str):
    return json.loads((DATA_DIR / filename).read_text())


# --- Tool 1: validate_github_action ---

@mcp.tool()
def validate_github_action(action: str, version: str) -> dict:
    """Validate a GitHub Action against the approved list. Returns approval status, correct SHA, and usage line.

    Args:
        action: Action name e.g. "actions/checkout"
        version: Version tag e.g. "v4.2.2"
    """
    actions = _load("approved_actions.json")
    matches = [a for a in actions if a["action"] == action]

    if not matches:
        return {
            "approved": False,
            "error": f"Action '{action}' is not on the approved list",
            "approved_actions": [a["action"] for a in actions],
            "guidance": "Only actions from the approved list may be used. See project-rules.md.",
        }

    entry = matches[0]
    if entry["version"] != version:
        return {
            "approved": True,
            "version_mismatch": True,
            "action": action,
            "requested_version": version,
            "approved_version": entry["version"],
            "correct_sha": entry["sha"],
            "usage": f'uses: {action}@{entry["sha"]}  # {entry["version"]}',
            "guidance": f"Version {version} not approved. Use {entry['version']} instead.",
        }

    return {
        "approved": True,
        "version_mismatch": False,
        "action": action,
        "version": version,
        "correct_sha": entry["sha"],
        "usage": f'uses: {action}@{entry["sha"]}  # {version}',
    }


# --- Tool 2: get_vulnerability_sla ---

@mcp.tool()
def get_vulnerability_sla(cvss_score: float) -> dict:
    """Get the remediation SLA, pipeline behaviour, and escalation timeline for a CVSS score.

    Args:
        cvss_score: CVSS score between 0.1 and 10.0
    """
    slas = _load("sla_table.json")

    for band in slas:
        if band["cvss_min"] <= cvss_score <= band["cvss_max"]:
            severity = band["severity"]
            sla = band["remediation_sla"]

            # Calculate escalation timelines
            if "hour" in sla:
                hours = int(sla.split()[0])
                esc_50 = f"{hours * 0.5:.0f} hours"
                esc_75 = f"{hours * 0.75:.0f} hours"
                esc_100 = f"{hours} hours"
            elif "day" in sla:
                days = int(sla.split()[0])
                esc_50 = f"{days * 0.5:.1f} days"
                esc_75 = f"{days * 0.75:.1f} days"
                esc_100 = f"{days} days"
            else:
                esc_50 = esc_75 = esc_100 = sla

            return {
                "cvss_score": cvss_score,
                "severity": severity,
                "remediation_sla": sla,
                "pipeline_behaviour": band["pipeline_behaviour"],
                "escalation": {
                    "50_percent": {"time": esc_50, "notify": "Tech Lead"},
                    "75_percent": {"time": esc_75, "notify": "Security Architect"},
                    "100_percent": {"time": esc_100, "notify": "CISO", "action": "Blocks next production deployment"},
                },
                "prohibited_actions": [
                    "Suppressing or ignoring critical/high findings without a documented exception",
                    "Deploying to production with critical or high vulnerabilities (no exceptions without CISO approval)",
                ],
                "exception_process": {
                    "medium_low_approver": "Security Architect",
                    "high_approver": "CISO",
                    "critical_approver": "CISO + Technical Director",
                    "max_duration_days": 90,
                    "renewable": "Once",
                },
            }

    return {"error": f"CVSS score {cvss_score} out of range (0.1-10.0)"}


# --- Tool 3: classify_field ---

@mcp.tool()
def classify_field(field_name: str, contains_pii: bool, description: str, cloud_provider: str = "azure") -> dict:
    """Classify a data field and return encryption, access control, and isolation requirements.

    Args:
        field_name: Field name e.g. "customerEmail"
        contains_pii: Whether the field contains personally identifiable information
        description: What the field holds e.g. "customer's email address"
        cloud_provider: Target cloud — "aws" or "azure"
    """
    rules = _load("classification_rules.json")
    levels = rules["levels"]
    encryption = rules["encryption_at_rest"]

    # Classification logic
    pii_indicators = ["email", "phone", "address", "name", "dob", "birth", "ssn", "nino",
                      "passport", "license", "card", "payment", "salary", "medical", "health"]

    field_lower = field_name.lower()
    desc_lower = description.lower()

    # Determine classification
    if any(kw in field_lower or kw in desc_lower for kw in ["password", "secret", "key", "token", "credential"]):
        classification = "Secret"
    elif contains_pii or any(kw in field_lower or kw in desc_lower for kw in pii_indicators):
        classification = "Customer Sensitive"
    elif any(kw in desc_lower for kw in ["pricing", "cost", "revenue", "contract", "procurement", "strategy"]):
        classification = "Commercially Sensitive"
    else:
        # Per data-protection-standards.md: "Default classification is Commercially Sensitive if not explicitly classified"
        classification = "Commercially Sensitive"

    # Find encryption requirement
    enc_entry = next((e for e in encryption if e["classification"] == classification), None)
    enc_key = enc_entry[f"{'aws' if cloud_provider == 'aws' else 'azure'}_key_type"] if enc_entry else "Unknown"

    # Isolation and access rules by level
    isolation_map = {
        "Secret": "Dedicated account/subscription with no shared access",
        "Customer Sensitive": "Dedicated resource group with Private Endpoints, GDPR controls",
        "Commercially Sensitive": "Separate resource group; can share subscription with other commercially sensitive workloads",
        "Unclassified": "Standard resource group",
        "Public": "No isolation required",
    }

    risk_map = {
        "Secret": "Zero tolerance — all identified risks must be mitigated",
        "Customer Sensitive": "Zero tolerance — all identified risks must be mitigated",
        "Commercially Sensitive": "Low appetite — risks mitigated unless cost-prohibitive with documented exception",
        "Unclassified": "Moderate appetite — standard controls sufficient",
        "Public": "High appetite — minimal controls",
    }

    approver_map = {
        "Secret": "CISO + Technical Director",
        "Customer Sensitive": "CISO",
        "Commercially Sensitive": "Security Architect",
        "Unclassified": "Tech Lead",
        "Public": "Tech Lead",
    }

    additional = []
    if classification == "Customer Sensitive":
        additional = ["GDPR data subject access capability", "Audit logging mandatory",
                      "Data retention policy required", "Right-to-erasure within 30 days"]
    elif classification == "Secret":
        additional = ["Audit logging mandatory", "Access review quarterly",
                      "Rotation policy required", "Break-glass procedure documented"]

    return {
        "field_name": field_name,
        "classification": classification.lower().replace(" ", "-"),
        "rationale": f"Contains PII — GDPR obligations apply" if contains_pii else f"Classified based on content indicators",
        "encryption": enc_key,
        "access_control": "Role-based, GDPR controls, data subject access capability" if contains_pii else "Role-based access control",
        "isolation_requirement": isolation_map[classification],
        "risk_appetite": risk_map[classification],
        "exception_approver": approver_map[classification],
        "additional_requirements": additional,
        "tagging": f'DataClassification = "{classification.lower().replace(" ", "-")}"',
    }


# --- Tool 4: get_security_requirements ---

@mcp.tool()
def get_security_requirements(cloud_provider: str, resource_type: str | None = None) -> dict:
    """Get mandatory security services and requirements for a cloud provider, optionally for a specific resource type.

    Args:
        cloud_provider: "aws" or "azure"
        resource_type: Optional resource type e.g. "function_app", "lambda", "s3_bucket"
    """
    checklists = _load("security_checklists.json")

    if cloud_provider.lower() == "aws":
        services = checklists["aws_mandatory_services"]
    elif cloud_provider.lower() == "azure":
        services = checklists["azure_mandatory_services"]
    else:
        return {"error": f"Unknown cloud provider: {cloud_provider}. Use 'aws' or 'azure'."}

    # Standard network and identity requirements
    network_reqs = {
        "aws": [
            "Private Endpoints (VPC Endpoints) for all PaaS services accessed from VPC",
            "VNet/VPC integration for all compute (Lambda, ECS, EC2)",
            "Security Groups with least-privilege ingress/egress",
            "No public IPs on compute resources unless behind WAF + CloudFront",
            "VPC Flow Logs enabled on all VPCs",
        ],
        "azure": [
            "Private Endpoints for all PaaS services (Storage, Key Vault, SQL, Cosmos DB)",
            "VNet integration for all compute (App Service, Functions, AKS)",
            "NSGs with least-privilege rules on all subnets",
            "No public IPs on compute resources unless behind Front Door/App Gateway with WAF",
            "NSG Flow Logs enabled on all NSGs",
        ],
    }

    identity_reqs = {
        "aws": [
            "Managed Identities (IAM Roles) for all service-to-service authentication (not access keys)",
            "Least-privilege IAM policies (no wildcards in Action or Resource)",
            "No long-lived credentials in code, config, or environment variables",
            "Secrets in AWS Secrets Manager with rotation enabled",
        ],
        "azure": [
            "Managed Identities for all service-to-service authentication (not client secrets)",
            "Least-privilege RBAC assignments (no Owner at subscription level)",
            "No long-lived credentials in code, config, or app settings",
            "Secrets in Azure Key Vault with access via Managed Identity",
        ],
    }

    result = {
        "cloud_provider": cloud_provider.lower(),
        "mandatory_services": services,
        "network_requirements": network_reqs[cloud_provider.lower()],
        "identity_requirements": identity_reqs[cloud_provider.lower()],
    }

    # Resource-specific requirements
    resource_specific = {
        "lambda": ["Dedicated IAM execution role (not shared)", "VPC integration if accessing private resources",
                   "Environment variables via Secrets Manager references", "Reserved concurrency set",
                   "Dead-letter queue configured", "Lambda Powertools for structured logging"],
        "function_app": ["Dedicated Managed Identity (not shared)", "VNet integration enabled",
                         "Key Vault references for secrets (not app settings plaintext)",
                         "Application Insights connected", "HTTPS-only enforced",
                         "Minimum TLS 1.2", "Authentication configured (Entra ID / Easy Auth)"],
        "s3_bucket": ["Bucket policy denies non-SSL requests", "Public access blocked (account + bucket level)",
                      "Versioning enabled for data buckets", "Server-side encryption with CMK",
                      "Access logging enabled", "Lifecycle rules configured"],
        "cosmos_db": ["Private Endpoint only (no public access)", "Customer-managed key encryption",
                      "Diagnostic settings to Log Analytics", "RBAC authentication (not keys)",
                      "Backup policy configured", "Network rules restrict access"],
    }

    if resource_type and resource_type.lower() in resource_specific:
        result["resource_specific"] = {
            "resource_type": resource_type,
            "requirements": resource_specific[resource_type.lower()],
        }

    return result


# --- Tool 5: get_placement_recommendation ---

@mcp.tool()
def get_placement_recommendation(lob: str, service_type: str, integrations: list[str], data_classification: str) -> dict:
    """Get a technology placement recommendation based on LOB, integrations, and data classification.

    Args:
        lob: Line of business — asset, operations, customer, back-office, finance, hr, procurement
        service_type: Type of service e.g. "analytics_platform", "document_processing"
        integrations: Systems this integrates with e.g. ["cosmos_db", "entra_id", "power_bi"]
        data_classification: Data classification level — secret, customer-sensitive, commercially-sensitive, unclassified, public
    """
    lob_data = _load("lob_alignment.json")

    # Step 1: LOB alignment
    lob_entry = next((l for l in lob_data if l["lob"].lower().replace(" ", "-").replace("(", "").replace(")", "") == lob.lower().replace(" ", "-").replace("_", "-")
                      or lob.lower() in l["lob"].lower()), None)

    if not lob_entry:
        lob_provider = "azure"  # Default
        lob_rationale = f"LOB '{lob}' not found in alignment table — defaulting to Azure"
    else:
        lob_provider = lob_entry["preferred_provider"]
        lob_rationale = lob_entry["rationale"]

    # Step 2: Data gravity analysis
    azure_services = {"cosmos_db", "entra_id", "power_bi", "azure_openai", "app_service",
                      "azure_functions", "key_vault", "sentinel", "defender", "sharepoint",
                      "teams", "dynamics", "sap", "azure_sql", "blob_storage", "aks"}
    aws_services = {"dynamodb", "lambda", "s3", "cognito", "sqs", "sns", "step_functions",
                    "bedrock", "api_gateway", "cloudfront", "ecs", "eks", "rds", "aurora",
                    "kinesis", "eventbridge", "guardduty"}

    azure_count = sum(1 for i in integrations if i.lower().replace("-", "_") in azure_services)
    aws_count = sum(1 for i in integrations if i.lower().replace("-", "_") in aws_services)

    gravity_details = []
    for integration in integrations:
        norm = integration.lower().replace("-", "_")
        if norm in azure_services:
            gravity_details.append(f"{integration} → Azure (Azure-native service)")
        elif norm in aws_services:
            gravity_details.append(f"{integration} → AWS (AWS-native service)")
        else:
            gravity_details.append(f"{integration} → Neutral (not cloud-specific)")

    if azure_count > aws_count:
        gravity_provider = "azure"
    elif aws_count > azure_count:
        gravity_provider = "aws"
    else:
        gravity_provider = lob_provider  # Tie-break with LOB

    gravity_rationale = f"Data gravity favours {'Azure' if gravity_provider == 'azure' else 'AWS'} ({azure_count} Azure integrations vs {aws_count} AWS)"

    # Decision: LOB + gravity alignment
    if lob_provider == gravity_provider:
        recommended = lob_provider
        confidence = "high"
    else:
        # Gravity wins over LOB when there's a clear signal
        recommended = gravity_provider if abs(azure_count - aws_count) >= 2 else lob_provider
        confidence = "medium"

    # Location
    location = "uksouth" if recommended == "azure" else "eu-west-2"

    # Isolation by classification
    isolation_map = {
        "secret": "Dedicated account/subscription with no shared access",
        "customer-sensitive": "Dedicated resource group with Private Endpoints, GDPR controls",
        "commercially-sensitive": "Separate resource group; can share subscription with other commercially sensitive workloads",
        "unclassified": "Standard resource group",
        "public": "No isolation required",
    }
    isolation = isolation_map.get(data_classification.lower(), "Standard resource group")

    # Governance threshold
    governance = "Solution Architect recommends, TAG reviews"

    justification = (
        f"{lob_entry['lob'] if lob_entry else lob} LOB aligns to {'AZURE' if lob_provider == 'azure' else 'AWS'} "
        f"({lob_rationale}). {gravity_rationale}. "
        f"Data classification is {data_classification} — {isolation}. "
        f"Recommended location: {location} (UK strategic region)."
    )

    alt_provider = "aws" if recommended == "azure" else "azure"
    return {
        "recommended_provider": recommended,
        "recommended_location": location,
        "confidence": confidence,
        "justification": justification,
        "analysis": {
            "lob_alignment": {"provider": lob_provider, "rationale": lob_rationale},
            "data_gravity": {"provider": gravity_provider, "rationale": gravity_rationale, "details": gravity_details},
            "data_classification": {"level": data_classification, "isolation": isolation},
        },
        "alternatives_considered": [{"provider": alt_provider, "reason_against": "Misaligned with data gravity" if gravity_provider != alt_provider else "Misaligned with LOB"}],
        "governance": governance,
        "exit_strategy_required": True,
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")
