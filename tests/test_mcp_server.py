"""Tests for the enterprise-governance MCP server tools.

Uses golden_tests.json as fixture data to validate all 5 MCP tools produce
correct outputs for known inputs.
"""

import json
import sys
from pathlib import Path

SERVER_DIR = Path(__file__).resolve().parent.parent / ".kiro" / "powers" / "enterprise-governance" / "server"
sys.path.insert(0, str(SERVER_DIR))

from main import (
    validate_github_action,
    get_vulnerability_sla,
    classify_field,
    get_security_requirements,
    get_placement_recommendation,
)

GOLDEN_TESTS = json.loads((SERVER_DIR / "data" / "tests" / "golden_tests.json").read_text())


class TestValidateGithubAction:
    """Tests for the validate_github_action MCP tool."""

    def test_approved_action_correct_version(self):
        result = validate_github_action("actions/checkout", "v7.0.0")
        assert result["approved"] is True
        assert result["version_mismatch"] is False
        assert result["correct_sha"] == "9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0"

    def test_approved_action_wrong_version(self):
        result = validate_github_action("actions/checkout", "v3.0.0")
        assert result["approved"] is True
        assert result["version_mismatch"] is True
        assert result["approved_version"] == "v7.0.0"

    def test_unknown_action(self):
        result = validate_github_action("some/unknown-action", "v1.0.0")
        assert result["approved"] is False
        assert "approved_actions" in result

    def test_all_golden_cases(self):
        for case in GOLDEN_TESTS["approved_actions"]:
            result = validate_github_action(**case["input"])
            for key, expected_val in case["expected"].items():
                assert result[key] == expected_val, f"Failed for {case['input']}: {key}={result.get(key)} != {expected_val}"


class TestGetVulnerabilitySla:
    """Tests for the get_vulnerability_sla MCP tool."""

    def test_critical(self):
        result = get_vulnerability_sla(9.5)
        assert result["severity"] == "Critical"
        assert result["remediation_sla"] == "24 hours"
        assert result["pipeline_behaviour"] == "Block deployment"

    def test_high(self):
        result = get_vulnerability_sla(8.5)
        assert result["severity"] == "High"
        assert result["remediation_sla"] == "7 calendar days"
        assert result["pipeline_behaviour"] == "Block deployment"

    def test_medium(self):
        result = get_vulnerability_sla(5.0)
        assert result["severity"] == "Medium"
        assert result["pipeline_behaviour"] == "Warn, allow deployment"

    def test_low(self):
        result = get_vulnerability_sla(2.0)
        assert result["severity"] == "Low"
        assert result["remediation_sla"] == "90 calendar days"

    def test_has_escalation_info(self):
        result = get_vulnerability_sla(9.0)
        assert "escalation" in result
        assert "50_percent" in result["escalation"]
        assert "75_percent" in result["escalation"]
        assert "100_percent" in result["escalation"]

    def test_all_golden_cases(self):
        for case in GOLDEN_TESTS["sla_table"]:
            result = get_vulnerability_sla(**case["input"])
            for key, expected_val in case["expected"].items():
                assert result[key] == expected_val, f"Failed for CVSS {case['input']['cvss_score']}: {key}"


class TestClassifyField:
    """Tests for the classify_field MCP tool."""

    def test_pii_field_azure(self):
        result = classify_field("customerEmail", True, "customer email address", "azure")
        assert result["classification"] == "customer-sensitive"
        assert "Key Vault" in result["encryption"]
        assert "HSM" in result["encryption"]

    def test_secret_field_aws(self):
        result = classify_field("apiSecret", False, "API secret key for external service", "aws")
        assert result["classification"] == "secret"
        assert "KMS" in result["encryption"]

    def test_default_classification(self):
        """Per data-protection-standards.md: default is commercially-sensitive."""
        result = classify_field("internalNotes", False, "internal processing notes", "azure")
        assert result["classification"] == "commercially-sensitive"

    def test_has_tagging(self):
        result = classify_field("email", True, "user email", "aws")
        assert "DataClassification" in result["tagging"]

    def test_golden_cases(self):
        for case in GOLDEN_TESTS["classify_field"]:
            result = classify_field(**case["input"])
            for key, expected_val in case["expected"].items():
                assert result[key] == expected_val, f"Failed for {case['input']['field_name']}: {key}={result.get(key)}"


class TestGetSecurityRequirements:
    """Tests for the get_security_requirements MCP tool."""

    def test_aws_with_resource(self):
        result = get_security_requirements("aws", "lambda")
        assert "mandatory_services" in result
        assert "network_requirements" in result
        assert "identity_requirements" in result
        assert "resource_specific" in result
        assert result["resource_specific"]["resource_type"] == "lambda"

    def test_azure_with_resource(self):
        result = get_security_requirements("azure", "function_app")
        assert "mandatory_services" in result
        assert "resource_specific" in result

    def test_without_resource(self):
        result = get_security_requirements("aws")
        assert "mandatory_services" in result
        assert "resource_specific" not in result

    def test_invalid_provider(self):
        result = get_security_requirements("gcp")
        assert "error" in result

    def test_golden_cases(self):
        for case in GOLDEN_TESTS["security_requirements"]:
            result = get_security_requirements(**case["input"])
            for key in case["expected_keys"]:
                assert key in result, f"Missing key '{key}' for {case['input']}"


class TestGetPlacementRecommendation:
    """Tests for the get_placement_recommendation MCP tool."""

    def test_azure_aligned(self):
        result = get_placement_recommendation("customer", "analytics", ["cosmos_db", "entra_id"], "commercially-sensitive")
        assert result["recommended_provider"] == "azure"
        assert result["recommended_location"] == "uksouth"
        assert result["confidence"] == "high"

    def test_aws_aligned(self):
        result = get_placement_recommendation("asset", "iot_pipeline", ["dynamodb", "lambda", "kinesis"], "unclassified")
        assert result["recommended_provider"] == "aws"
        assert result["recommended_location"] == "eu-west-2"

    def test_has_analysis_structure(self):
        result = get_placement_recommendation("customer", "api", ["cosmos_db"], "unclassified")
        assert "analysis" in result
        assert "lob_alignment" in result["analysis"]
        assert "data_gravity" in result["analysis"]
        assert "data_classification" in result["analysis"]

    def test_golden_cases(self):
        for case in GOLDEN_TESTS["placement"]:
            result = get_placement_recommendation(**case["input"])
            for key, expected_val in case["expected"].items():
                assert result[key] == expected_val, f"Failed for {case['input']['lob']}: {key}={result.get(key)}"
