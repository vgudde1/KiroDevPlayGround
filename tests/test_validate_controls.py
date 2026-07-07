"""Tests for validate_controls.py — CI security control validation.

Covers:
- check_evidence: file existence, content search, glob matching
- extract_control_ids_from_file: regex extraction from markdown
- determine_check: CSV row to check-type mapping
"""

import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".github" / "scripts"))
from validate_controls import check_evidence, determine_check, extract_control_ids_from_file


class TestCheckEvidenceFileExists:
    """Tests for the file_exists check type."""

    def test_found(self, tmp_path):
        (tmp_path / "CODEOWNERS").write_text("* @team")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_exists", "CODEOWNERS")
        assert ok is True
        assert "exists" in msg

    def test_not_found(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_exists", "MISSING")
        assert ok is False
        assert "NOT FOUND" in msg


class TestCheckEvidenceFileExistsAny:
    """Tests for the file_exists_any check type."""

    def test_first_match(self, tmp_path):
        (tmp_path / "modules").mkdir()
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_exists_any", ["modules", "infrastructure"])
        assert ok is True

    def test_second_match(self, tmp_path):
        (tmp_path / "infrastructure").mkdir()
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_exists_any", ["modules", "infrastructure"])
        assert ok is True

    def test_none_found(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_exists_any", ["missing1", "missing2"])
        assert ok is False
        assert "none of" in msg


class TestCheckEvidenceFileContains:
    """Tests for the file_contains check type."""

    def test_pattern_found_in_file(self, tmp_path):
        f = tmp_path / "ci.yml"
        f.write_text("uses: actions/checkout@abc123")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains", "ci.yml", "@")
        assert ok is True

    def test_pattern_missing_from_file(self, tmp_path):
        f = tmp_path / "ci.yml"
        f.write_text("nothing here")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains", "ci.yml", "id-token")
        assert ok is False

    def test_searches_directory(self, tmp_path):
        d = tmp_path / "workflows"
        d.mkdir()
        (d / "ci.yml").write_text("permissions:\n  id-token: write")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains", "workflows", "id-token")
        assert ok is True

    def test_file_not_found(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains", "nonexistent.yml", "pattern")
        assert ok is False
        assert "NOT FOUND" in msg


class TestCheckEvidenceFileContainsAny:
    """Tests for the file_contains_any check type."""

    def test_found_in_first_path(self, tmp_path):
        f = tmp_path / "config.tf"
        f.write_text('resource "aws_config_configuration_recorder" "this" {}')
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains_any", ["config.tf", "other.tf"], "aws_")
        assert ok is True

    def test_found_in_directory(self, tmp_path):
        d = tmp_path / "infrastructure"
        d.mkdir()
        (d / "main.tf").write_text('resource "aws_guardduty_detector" "this" {}')
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains_any", ["missing.tf", "infrastructure"], "aws_")
        assert ok is True

    def test_not_found_anywhere(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("file_contains_any", ["a.tf", "b.tf"], "aws_")
        assert ok is False


class TestCheckEvidenceGlobExists:
    """Tests for the glob_exists check type."""

    def test_found(self, tmp_path):
        sec = tmp_path / "docs" / "security"
        sec.mkdir(parents=True)
        (sec / "STRIDE-threat-model.md").write_text("# STRIDE")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("glob_exists", "docs/security/*STRIDE*")
        assert ok is True

    def test_not_found(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("glob_exists", "docs/security/*STRIDE*")
        assert ok is False


class TestCheckEvidenceDirHasFiles:
    """Tests for the dir_has_files check type."""

    def test_has_files(self, tmp_path):
        d = tmp_path / "docs" / "security"
        d.mkdir(parents=True)
        (d / "threat-model.md").write_text("content")
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("dir_has_files", "docs/security")
        assert ok is True

    def test_empty_dir(self, tmp_path):
        d = tmp_path / "docs" / "security"
        d.mkdir(parents=True)
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("dir_has_files", "docs/security")
        assert ok is False

    def test_missing_dir(self, tmp_path):
        with patch("validate_controls.PROJECT_ROOT", tmp_path):
            ok, msg = check_evidence("dir_has_files", "docs/security")
        assert ok is False


class TestExtractControlIds:
    """Tests for control ID extraction from markdown."""

    def test_extracts_multiple_ids(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("Implements DAT-001, IAM-003, and NET-016.")
        ids = extract_control_ids_from_file(f)
        assert ids == ["DAT-001", "IAM-003", "NET-016"]

    def test_no_ids(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("No control references here.")
        ids = extract_control_ids_from_file(f)
        assert ids == []

    def test_deduplicates(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("DAT-001 is referenced. DAT-001 again.")
        ids = extract_control_ids_from_file(f)
        assert ids == ["DAT-001"]

    def test_all_prefixes(self, tmp_path):
        f = tmp_path / "test.md"
        f.write_text("GOV-001 IAM-002 DAT-003 DET-004 LOG-005 VUL-006 IR-007 NET-008 PIP-009 CFG-010 AI-011 SC-012 ARC-013")
        ids = extract_control_ids_from_file(f)
        assert len(ids) == 13


class TestDetermineCheck:
    """Tests for CSV row to check-type mapping."""

    def test_terraform_reference(self):
        row = {"Terraform/Policy Reference": "modules/security-baseline (Config)", "AWS Implementation": "", "AWS Evidence": ""}
        check = determine_check(row)
        assert check is not None
        assert check[0] == "file_contains_any"

    def test_pipeline_trivy(self):
        row = {"Terraform/Policy Reference": "", "AWS Implementation": "Trivy in CI pipeline", "AWS Evidence": ""}
        check = determine_check(row)
        assert check is not None

    def test_codeowners(self):
        row = {"Terraform/Policy Reference": "", "AWS Implementation": "", "AWS Evidence": "CODEOWNERS file enforces review"}
        check = determine_check(row)
        assert check is not None

    def test_no_match_process_control(self):
        row = {"Terraform/Policy Reference": "N/A (process control)", "AWS Implementation": "Manual review", "AWS Evidence": ""}
        check = determine_check(row)
        assert check is None


class TestMain:
    """Tests for the main() orchestration function."""

    def test_missing_csv_returns_1(self, tmp_path, monkeypatch):
        monkeypatch.setattr("validate_controls.MAPPING_FILE", tmp_path / "nonexistent.csv")
        monkeypatch.setattr("sys.argv", ["validate_controls.py"])
        from validate_controls import main
        assert main() == 1

    def test_all_process_controls_pass(self, tmp_path, monkeypatch):
        csv_file = tmp_path / "mapping.csv"
        csv_file.write_text(
            "Control ID,Control Description,Terraform/Policy Reference,AWS Implementation,AWS Evidence\n"
            "GOV-001,Test control,N/A (process control),Manual,Manual\n"
        )
        monkeypatch.setattr("validate_controls.MAPPING_FILE", csv_file)
        monkeypatch.setattr("sys.argv", ["validate_controls.py"])
        from validate_controls import main
        assert main() == 0

    def test_strict_mode_fails_on_no_check(self, tmp_path, monkeypatch):
        csv_file = tmp_path / "mapping.csv"
        csv_file.write_text(
            "Control ID,Control Description,Terraform/Policy Reference,AWS Implementation,AWS Evidence\n"
            "GOV-001,Test,something unknown,nothing,nothing\n"
        )
        monkeypatch.setattr("validate_controls.MAPPING_FILE", csv_file)
        monkeypatch.setattr("sys.argv", ["validate_controls.py", "--strict"])
        from validate_controls import main
        assert main() == 1

    def test_verifiable_control_passes(self, tmp_path, monkeypatch):
        csv_file = tmp_path / "mapping.csv"
        csv_file.write_text(
            "Control ID,Control Description,Terraform/Policy Reference,AWS Implementation,AWS Evidence\n"
            "DET-001,GuardDuty,modules/security-baseline,GuardDuty,terraform\n"
        )
        (tmp_path / "modules" / "security-baseline").mkdir(parents=True)
        monkeypatch.setattr("validate_controls.MAPPING_FILE", csv_file)
        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        monkeypatch.setattr("sys.argv", ["validate_controls.py"])
        from validate_controls import main
        assert main() == 0

    def test_verifiable_control_fails(self, tmp_path, monkeypatch):
        csv_file = tmp_path / "mapping.csv"
        csv_file.write_text(
            "Control ID,Control Description,Terraform/Policy Reference,AWS Implementation,AWS Evidence\n"
            "DET-001,GuardDuty,modules/security-baseline,GuardDuty,terraform\n"
        )
        monkeypatch.setattr("validate_controls.MAPPING_FILE", csv_file)
        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        monkeypatch.setattr("sys.argv", ["validate_controls.py"])
        from validate_controls import main
        assert main() == 1


class TestRunTraceAdd:
    """Tests for ADD traceability checking."""

    def test_no_add_files_returns_0(self, tmp_path, monkeypatch):
        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import run_trace_add
        assert run_trace_add([]) == 0

    def test_add_with_matching_controls(self, tmp_path, monkeypatch):
        # Create an ADD file
        design_dir = tmp_path / "docs" / "design"
        design_dir.mkdir(parents=True)
        add_file = design_dir / "ADD-test.md"
        add_file.write_text("This implements DAT-001 for encryption.")

        # Create the evidence
        (tmp_path / "modules" / "security-baseline").mkdir(parents=True)

        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import run_trace_add

        rows = [{"Control ID": "DAT-001", "Control Description": "Encrypt", "Terraform/Policy Reference": "modules/security-baseline", "AWS Implementation": "", "AWS Evidence": ""}]
        assert run_trace_add(rows) == 0

    def test_add_with_process_control(self, tmp_path, monkeypatch):
        design_dir = tmp_path / "docs" / "design"
        design_dir.mkdir(parents=True)
        (design_dir / "ADD-test.md").write_text("Implements GOV-001.")

        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import run_trace_add

        rows = [{"Control ID": "GOV-001", "Control Description": "Governance", "Terraform/Policy Reference": "N/A (process control)", "AWS Implementation": "", "AWS Evidence": ""}]
        assert run_trace_add(rows) == 0

    def test_add_with_missing_evidence_fails(self, tmp_path, monkeypatch):
        design_dir = tmp_path / "docs" / "design"
        design_dir.mkdir(parents=True)
        (design_dir / "ADD-test.md").write_text("Implements DET-001.")

        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import run_trace_add

        rows = [{"Control ID": "DET-001", "Control Description": "GuardDuty", "Terraform/Policy Reference": "modules/security-baseline", "AWS Implementation": "", "AWS Evidence": ""}]
        assert run_trace_add(rows) == 1

    def test_add_with_unknown_control_id(self, tmp_path, monkeypatch):
        design_dir = tmp_path / "docs" / "design"
        design_dir.mkdir(parents=True)
        (design_dir / "ADD-test.md").write_text("Implements XXX-999.")

        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import run_trace_add

        rows = [{"Control ID": "DAT-001", "Control Description": "Encrypt", "Terraform/Policy Reference": "N/A (process control)", "AWS Implementation": "", "AWS Evidence": ""}]
        # Unknown IDs don't cause failure — only missing evidence does
        assert run_trace_add(rows) == 0


class TestFindAddFiles:
    """Tests for ADD file discovery."""

    def test_finds_add_in_design(self, tmp_path, monkeypatch):
        design_dir = tmp_path / "docs" / "design"
        design_dir.mkdir(parents=True)
        (design_dir / "ADD-my-project.md").write_text("# ADD")
        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import find_add_files
        assert len(find_add_files()) == 1

    def test_no_add_files(self, tmp_path, monkeypatch):
        monkeypatch.setattr("validate_controls.PROJECT_ROOT", tmp_path)
        from validate_controls import find_add_files
        assert find_add_files() == []
