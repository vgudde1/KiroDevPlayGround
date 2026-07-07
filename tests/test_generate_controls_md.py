"""Tests for generate_controls_md.py — control mapping markdown generation.

Covers:
- domain_id_prefix: domain name to prefix mapping
- group_by_domain: CSV row grouping
- generate_md: full markdown output structure
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".github" / "scripts"))
from generate_controls_md import domain_id_prefix, group_by_domain, generate_summary_table, generate_md


class TestDomainIdPrefix:
    """Tests for domain name to short prefix mapping."""

    def test_known_domains(self):
        assert domain_id_prefix("Governance & Risk") == "GOV"
        assert domain_id_prefix("Identity & Access") == "IAM"
        assert domain_id_prefix("Data Protection") == "DAT"
        assert domain_id_prefix("Threat Detection") == "DET"
        assert domain_id_prefix("Logging & Monitoring") == "LOG"
        assert domain_id_prefix("Vulnerability Management") == "VUL"
        assert domain_id_prefix("Incident Response") == "IR"
        assert domain_id_prefix("Network Security") == "NET"
        assert domain_id_prefix("Secure Pipeline") == "PIP"
        assert domain_id_prefix("Configuration Compliance") == "CFG"
        assert domain_id_prefix("AI/ML Security") == "AI"
        assert domain_id_prefix("Supply Chain") == "SC"
        assert domain_id_prefix("Architecture Governance") == "ARC"

    def test_unknown_domain(self):
        assert domain_id_prefix("Unknown Domain") == "???"


class TestGroupByDomain:
    """Tests for CSV row grouping by domain."""

    def test_groups_correctly(self):
        rows = [
            {"Domain": "Data Protection", "Control ID": "DAT-001"},
            {"Domain": "Data Protection", "Control ID": "DAT-002"},
            {"Domain": "Network Security", "Control ID": "NET-001"},
        ]
        grouped = group_by_domain(rows)
        assert len(grouped["Data Protection"]) == 2
        assert len(grouped["Network Security"]) == 1

    def test_empty_input(self):
        grouped = group_by_domain([])
        assert grouped == {}

    def test_missing_domain_key(self):
        rows = [{"Control ID": "X-001"}]
        grouped = group_by_domain(rows)
        assert "Unknown" in grouped


class TestGenerateSummaryTable:
    """Tests for the summary markdown table generation."""

    def test_produces_table(self):
        grouped = {
            "Data Protection": [
                {"Domain": "Data Protection", "Steering File": "data-protection-standards.md"},
                {"Domain": "Data Protection", "Steering File": "data-protection-standards.md"},
            ],
            "Network Security": [
                {"Domain": "Network Security", "Steering File": "technical-steering-standards.md"},
            ],
        }
        table = generate_summary_table(grouped)
        assert "| Data Protection" in table
        assert "| Network Security" in table
        assert "**3**" in table  # total


class TestGenerateMd:
    """Tests for the full markdown generation pipeline."""

    def test_produces_valid_structure(self):
        rows = [
            {
                "Domain": "Data Protection",
                "Control ID": "DAT-001",
                "Control Description": "Encrypt at rest",
                "Steering File": "data-protection-standards.md",
                "NIST CSF 2.0": "PR.DS-01",
                "NIST 800-53 rev5": "SC-28",
                "SOC 2 TSC": "CC6.1",
                "CIS Benchmark": "2.1",
                "NCSC CAF v4": "B4.a",
                "PCI DSS 4.0": "3.5",
                "AWS Implementation": "KMS CMK",
                "Azure Implementation": "Key Vault CMK",
            }
        ]
        md = generate_md(rows)
        assert "# Control-to-Standard Mapping" in md
        assert "DAT-001" in md
        assert "Encrypt at rest" in md
        assert "## Data Protection (DAT)" in md
        assert "## Summary" in md
        assert "## Standards Coverage" in md

    def test_multiple_domains(self):
        rows = [
            {"Domain": "Data Protection", "Control ID": "DAT-001", "Control Description": "Test",
             "Steering File": "a.md", "NIST CSF 2.0": "", "NIST 800-53 rev5": "", "SOC 2 TSC": "",
             "CIS Benchmark": "", "NCSC CAF v4": "", "PCI DSS 4.0": "", "AWS Implementation": "", "Azure Implementation": ""},
            {"Domain": "Network Security", "Control ID": "NET-001", "Control Description": "Test2",
             "Steering File": "b.md", "NIST CSF 2.0": "", "NIST 800-53 rev5": "", "SOC 2 TSC": "",
             "CIS Benchmark": "", "NCSC CAF v4": "", "PCI DSS 4.0": "", "AWS Implementation": "", "Azure Implementation": ""},
        ]
        md = generate_md(rows)
        assert "## Data Protection (DAT)" in md
        assert "## Network Security (NET)" in md
