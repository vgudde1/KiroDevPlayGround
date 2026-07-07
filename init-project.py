#!/usr/bin/env python3
"""Initialise a new project from the SecureByDesign template.

Generates project-config.yaml interactively.
Works on Windows, macOS, and Linux with Python 3.11+.

Usage:
  python init-project.py        (Windows)
  python3 init-project.py       (macOS/Linux)
  ./init-project.sh             (macOS/Linux wrapper)
"""

import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

CONFIG_FILE = Path(__file__).resolve().parent / "project-config.yaml"
REPO_ROOT = Path(__file__).resolve().parent

# Items that only exist in the central template, not in downstream project repos.
# Downstream projects consume modules via git source and don't need template
# governance history. Skills, powers, settings, hooks, and workflows are KEPT.
TEMPLATE_ONLY_PATHS = [
    # Infrastructure modules (consumed via source = "git::..." in downstream terraform)
    "modules/",
    # Deployment scripts (platform team only)
    "scripts/",
    # Platform/central team guides (not relevant to project teams)
    "docs/guides/PLATFORM-TEAM-GUIDE.md",
    "docs/guides/SECURITY-INTEGRATION-GUIDE.md",
    "docs/guides/GOVERNANCE-ARCHITECTURE.md",
    # Template-specific decision records (project teams create their own)
    "docs/decisions/patching/",
    "docs/decisions/CAF-SECURE-BY-DESIGN-GAP-ANALYSIS.md",
    "docs/decisions/ENTERPRISE-GITHUB-DESIGN.md",
    "docs/decisions/azure-paas-guardrails-review.md",
    "docs/decisions/cyber-team-controls-review-response.md",
    "docs/decisions/template-sync-design.md",
    "docs/decisions/checkov-suppressions.md",
    "docs/decisions/ADR-patterns-as-reference-content.md",
    "docs/decisions/ADR-complexity-governance.md",
    "docs/decisions/ADR-ide-cli-compatibility.md",
]

# README is replaced, not deleted
PROJECT_README_TEMPLATE = "docs/requirements/README-PROJECT.md"


def prompt(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default


def prompt_yn(label: str, default: str = "n") -> bool:
    result = prompt(label, default)
    return result.lower() in ("y", "yes")


def remove_template_only_items() -> list[str]:
    """Remove items that only belong in the central template."""
    removed = []
    for path_str in TEMPLATE_ONLY_PATHS:
        path = REPO_ROOT / path_str
        if path.is_dir():
            shutil.rmtree(path)
            removed.append(path_str)
        elif path.is_file():
            path.unlink()
            removed.append(path_str)

    # Ensure docs/decisions/ exists with .gitkeep for project-specific decisions
    decisions_dir = REPO_ROOT / "docs/decisions"
    decisions_dir.mkdir(parents=True, exist_ok=True)
    (decisions_dir / ".gitkeep").touch()

    # Replace template README with project README template
    project_readme_src = REPO_ROOT / PROJECT_README_TEMPLATE
    readme_dest = REPO_ROOT / "README.md"
    if project_readme_src.exists():
        shutil.copy2(project_readme_src, readme_dest)
        removed.append("README.md (replaced with project template)")

    return removed


def strip_issue_creation_from_automerge() -> None:
    """Remove the issue-creation block from dependabot-auto-merge.yml for downstream repos.

    Downstream repos still skip auto-merge for infra files but don't create
    issues — that's the template/platform team's responsibility.
    """
    workflow = REPO_ROOT / ".github/workflows/dependabot-auto-merge.yml"
    if not workflow.exists():
        return
    content = workflow.read_text(encoding="utf-8")
    # Remove issues: write permission (not needed downstream)
    content = content.replace("  issues: write\n", "")
    workflow.write_text(content, encoding="utf-8")


def main() -> int:
    print("=== SecureByDesign Project Initialisation ===\n")

    is_template = prompt_yn(
        "Is this the CENTRAL TEMPLATE repo (not a downstream project)? (y/n)", "n"
    )
    if not is_template:
        print("\n  → Configuring as a downstream project repo.")
        print("    Template-only items (modules/, platform guides, governance tools)")
        print("    will be removed. Your project will consume these from the template.\n")
    else:
        print("\n  → Configuring as the central template. All items will be kept.\n")

    project_name = prompt("Project name")
    project_desc = prompt("Project description")
    owner = prompt("Owning team")
    cost_center = prompt("Cost centre")
    print()

    tech_lead = prompt("Tech lead email")
    finops = prompt("FinOps email")
    security = prompt("Security team email")
    print()

    provider = prompt("Cloud provider (aws/azure/both)", "aws")
    region = prompt("AWS region", "eu-west-2")
    azure_region = "uksouth"
    if provider in ("azure", "both"):
        azure_region = prompt("Azure region", "uksouth")
    print()

    print("--- Compliance (opt-in) ---")
    pci_dss = prompt("Does this project handle cardholder data (PCI DSS)? (y/n)", "n")
    pci_enabled = "true" if pci_dss.lower() == "y" else "false"
    print()

    print("--- Approval Groups (GitHub teams / emails) ---")
    arch_group = prompt("Architecture team (@org/team)", "@Severntrent/architecture-team")
    sec_group = prompt("Security team (@org/team)", "@Severntrent/security-team")
    sec_lead = prompt("Security architect email")
    ciso_email = prompt("CISO email")
    prod_reviewers = prompt(
        "Production deploy reviewers (@org/team, comma-separated)",
        "@Severntrent/security-team,@Severntrent/tech-leads",
    )

    # Build reviewers YAML list
    reviewers_yaml = "\n".join(f'      - "{r.strip()}"' for r in prod_reviewers.split(","))

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    config = f"""\
# Project Configuration — Single source of truth for project-specific values.
# All Terraform modules and CI/CD workflows read from this file.
# Generated by init-project.py on {timestamp}

project:
  name: "{project_name}"
  description: "{project_desc}"
  owner: "{owner}"
  cost_center: "{cost_center}"

contacts:
  tech_lead: "{tech_lead}"
  finops: "{finops}"
  security: "{security}"

cloud:
  provider: "{provider}"
  region: "{region}"
  azure_region: "{azure_region}"

tags:
  ManagedBy: "terraform"

# Optional compliance frameworks — enable only what applies to this project.
compliance:
  pci_dss: {pci_enabled}

# Approval authorities by type.
approvals:
  architecture:
    group: "{arch_group}"
    lead: "{tech_lead}"
  security:
    group: "{sec_group}"
    lead: "{sec_lead}"
    ciso: "{ciso_email}"
  product:
    owner: "{tech_lead}"
  finops:
    group: "{finops}"
    lead: "{finops}"
  production_deploy:
    required_reviewers:
{reviewers_yaml}
"""

    CONFIG_FILE.write_text(config, encoding="utf-8")

    print(f"\n✅ Created {CONFIG_FILE.name}\n")

    # Remove template-only items for downstream projects
    if not is_template:
        removed = remove_template_only_items()
        strip_issue_creation_from_automerge()
        if removed:
            print("🧹 Removed template-only items (consumed from central template):")
            for item in removed:
                print(f"    - {item}")
            print()

    print("Next steps:")
    print(f"  1. Review {CONFIG_FILE.name}")
    print("  2. Run: terraform init && terraform plan")
    print(f"  3. Commit: git add {CONFIG_FILE.name} && git commit -m 'Add project config'")
    return 0


if __name__ == "__main__":
    sys.exit(main())
