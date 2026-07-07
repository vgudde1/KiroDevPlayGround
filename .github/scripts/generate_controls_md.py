#!/usr/bin/env python3
"""Generate control-standard-mapping.md from control-standard-mapping.csv.

Deterministic: same CSV always produces same MD. Run via hook on CSV edit
or manually to regenerate.

Usage:
  python3 generate_controls_md.py
"""

import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
CSV_FILE = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.csv"
MD_FILE = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.md"


def load_csv() -> list[dict]:
    with open(CSV_FILE, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def group_by_domain(rows: list[dict]) -> dict[str, list[dict]]:
    groups = defaultdict(list)
    for row in rows:
        domain = row.get("Domain", "Unknown")
        groups[domain].append(row)
    return dict(groups)


def domain_id_prefix(domain: str) -> str:
    """Extract the ID prefix from domain name, e.g. 'Governance & Risk' -> 'GOV'."""
    prefixes = {
        "Governance & Risk": "GOV",
        "Identity & Access": "IAM",
        "Data Protection": "DAT",
        "Threat Detection": "DET",
        "Logging & Monitoring": "LOG",
        "Vulnerability Management": "VUL",
        "Incident Response": "IR",
        "Network Security": "NET",
        "Secure Pipeline": "PIP",
        "Configuration Compliance": "CFG",
        "AI/ML Security": "AI",
        "Supply Chain": "SC",
        "Architecture Governance": "ARC",
    }
    return prefixes.get(domain, "???")


def generate_summary_table(grouped: dict[str, list[dict]]) -> str:
    lines = ["| Domain | Controls | Steering File(s) |", "|---|---|---|"]
    for domain, controls in grouped.items():
        prefix = domain_id_prefix(domain)
        steering_files = sorted(set(
            row.get("Steering File", "").strip()
            for row in controls if row.get("Steering File", "").strip()
        ))
        lines.append(f"| {domain} ({prefix}) | {len(controls)} | {', '.join(steering_files)} |")
    total = sum(len(c) for c in grouped.values())
    lines.append(f"| **Total** | **{total}** | |")
    return "\n".join(lines)


def generate_domain_table(domain: str, controls: list[dict]) -> str:
    prefix = domain_id_prefix(domain)
    lines = [
        f"## {domain} ({prefix})",
        "",
        "| ID | Control | NIST CSF 2.0 | NIST 800-53 | SOC 2 | NCSC CAF v4 | PCI DSS 4.0 | AWS Implementation | Azure Implementation |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for row in controls:
        cid = row.get("Control ID", "")
        desc = row.get("Control Description", "")
        nist_csf = row.get("NIST CSF 2.0", "")
        nist_800 = row.get("NIST 800-53 rev5", "")
        soc2 = row.get("SOC 2 TSC", "")
        ncsc = row.get("NCSC CAF v4", "")
        pci = row.get("PCI DSS 4.0", "")
        aws = row.get("AWS Implementation", "")
        azure = row.get("Azure Implementation", "")
        lines.append(f"| {cid} | {desc} | {nist_csf} | {nist_800} | {soc2} | {ncsc} | {pci} | {aws} | {azure} |")
    return "\n".join(lines)


def generate_standards_coverage(rows: list[dict]) -> str:
    """Count how many controls map to each standard."""
    nist_csf = sum(1 for r in rows if r.get("NIST CSF 2.0", "").strip())
    nist_800 = sum(1 for r in rows if r.get("NIST 800-53 rev5", "").strip())
    soc2 = sum(1 for r in rows if r.get("SOC 2 TSC", "").strip())
    cis = sum(1 for r in rows if r.get("CIS Benchmark", "").strip() and r.get("CIS Benchmark", "").strip() != "N/A")
    ncsc = sum(1 for r in rows if r.get("NCSC CAF v4", "").strip())
    pci = sum(1 for r in rows if r.get("PCI DSS 4.0", "").strip())

    lines = [
        "| Standard | Controls Mapped | Key Functions |",
        "|---|---|---|",
        f"| NIST CSF 2.0 | {nist_csf} | Govern, Identify, Protect, Detect, Respond |",
        f"| NIST 800-53 rev5 | {nist_800} | AC, AT, AU, CA, CM, CP, IA, IR, MP, PL, PM, RA, SA, SC, SI |",
        f"| SOC 2 Trust Service Criteria | {soc2} | CC1-CC9, availability, confidentiality |",
        f"| CIS Benchmarks (AWS + Azure) | {cis} | Identity, Logging, Monitoring, Networking, Storage |",
        f"| NCSC CAF v4 | {ncsc} | A (Managing risk), B (Protecting), C (Detecting), D (Minimising impact) |",
        f"| PCI DSS 4.0 | {pci} | Requirements 1-12 (opt-in via project-config.yaml) |",
    ]
    return "\n".join(lines)


def generate_md(rows: list[dict]) -> str:
    grouped = group_by_domain(rows)

    sections = [
        "# Control-to-Standard Mapping",
        "",
        f"**Version:** Auto-generated from CSV",
        f"**Last Regenerated:** {date.today().strftime('%B %d, %Y')}",
        "**Owner:** Security Team + Architecture Team",
        "**Source of Truth:** [`control-standard-mapping.csv`](control-standard-mapping.csv)",
        "",
        "---",
        "",
        "## Overview",
        "",
        "This document maps every security and governance control from the SecureByDesign steering files to industry standards. It serves as:",
        "",
        "- **Audit evidence** — shows auditors exactly how each standard requirement is met",
        "- **Gap analysis tool** — identifies coverage across NIST CSF 2.0, NIST 800-53 rev5, SOC 2, CIS, NCSC CAF v4, and PCI DSS 4.0",
        "- **Dual-cloud parity check** — ensures AWS and Azure implementations are equivalent",
        "- **Terraform validation reference** — links controls to IaC modules that enforce them",
        "",
        "> ⚠️ **This file is auto-generated from `control-standard-mapping.csv`.** Do not edit directly — edit the CSV and run `generate_controls_md.py` or save the CSV to trigger the regeneration hook.",
        "",
        "---",
        "",
        "## Summary",
        "",
        generate_summary_table(grouped),
        "",
        "---",
        "",
        "## Standards Coverage",
        "",
        generate_standards_coverage(rows),
        "",
        "---",
        "",
    ]

    for domain, controls in grouped.items():
        sections.append(generate_domain_table(domain, controls))
        sections.append("")
        sections.append("---")
        sections.append("")

    return "\n".join(sections)


def main():
    if not CSV_FILE.exists():
        print(f"ERROR: {CSV_FILE} not found")
        return 1

    rows = load_csv()
    if not rows:
        print("ERROR: CSV is empty")
        return 1

    md_content = generate_md(rows)
    MD_FILE.write_text(md_content, encoding="utf-8")
    print(f"OK: Generated {MD_FILE.relative_to(PROJECT_ROOT)} ({len(rows)} controls)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
