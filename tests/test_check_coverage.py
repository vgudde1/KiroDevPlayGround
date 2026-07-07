"""Tests for check-test-coverage.py — stop hook.

Covers:
- Language detection from project marker files
- Graceful handling when no language detected
- Graceful handling when tools not installed
"""

import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / ".kiro" / "hooks" / "scripts"))

# Import after path setup
import importlib
import importlib.util

HOOK_PATH = Path(__file__).resolve().parent.parent / ".kiro" / "hooks" / "scripts" / "check-test-coverage.py"
spec = importlib.util.spec_from_file_location("check_test_coverage", HOOK_PATH)
hook = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hook)


class TestDetectLanguage:
    """Tests for language detection from project markers."""

    def test_python_pyproject(self, tmp_path):
        (tmp_path / "pyproject.toml").write_text("[project]\nname='x'")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "python"

    def test_python_requirements(self, tmp_path):
        (tmp_path / "requirements.txt").write_text("pytest")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "python"

    def test_javascript(self, tmp_path):
        (tmp_path / "package.json").write_text('{"name":"x"}')
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "javascript"

    def test_go(self, tmp_path):
        (tmp_path / "go.mod").write_text("module example.com/x")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "go"

    def test_java_maven(self, tmp_path):
        (tmp_path / "pom.xml").write_text("<project/>")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "java-maven"

    def test_java_gradle(self, tmp_path):
        (tmp_path / "build.gradle").write_text("apply plugin: 'java'")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "java-gradle"

    def test_java_gradle_kts(self, tmp_path):
        (tmp_path / "build.gradle.kts").write_text("plugins { java }")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "java-gradle"

    def test_no_language(self, tmp_path):
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() is None

    def test_python_takes_priority(self, tmp_path):
        """When multiple markers exist, Python is detected first."""
        (tmp_path / "pyproject.toml").write_text("[project]")
        (tmp_path / "package.json").write_text("{}")
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.detect_language() == "python"


class TestHookExecution:
    """Tests for the hook running end-to-end."""

    def test_exits_zero_no_language(self, tmp_path):
        """Hook exits 0 silently when no language detected."""
        result = subprocess.run(
            [sys.executable, str(HOOK_PATH)],
            capture_output=True, text=True, timeout=10, cwd=tmp_path,
        )
        assert result.returncode == 0
        assert result.stdout == ""

    def test_runs_on_python_project(self, tmp_path):
        """Hook detects Python and attempts coverage on a minimal project."""
        (tmp_path / "pyproject.toml").write_text('[project]\nname="x"\n')
        (tmp_path / "tests").mkdir()
        (tmp_path / "tests" / "test_x.py").write_text("def test_pass(): pass\n")
        (tmp_path / "src.py").write_text("def add(a, b): return a + b\n")
        result = subprocess.run(
            [sys.executable, str(HOOK_PATH)],
            capture_output=True, text=True, timeout=30, cwd=str(tmp_path),
        )
        assert result.returncode == 0
        # Either reports coverage or warns tool not available
        assert "coverage" in result.stdout.lower() or "⚠️" in result.stdout


class TestRunPythonCoverage:
    """Tests for the Python coverage runner."""

    def test_returns_none_without_pytest(self, tmp_path):
        """Returns None when pytest is not available."""
        with patch.object(hook, "PROJECT_ROOT", tmp_path), \
             patch("shutil.which", return_value=None):
            assert hook.run_python_coverage() is None


class TestRunJsCoverage:
    """Tests for the JavaScript coverage runner."""

    def test_no_package_json_returns_none(self, tmp_path):
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.run_js_coverage() is None

    def test_no_test_script_returns_none(self, tmp_path):
        (tmp_path / "package.json").write_text('{"name":"x","scripts":{}}')
        with patch.object(hook, "PROJECT_ROOT", tmp_path):
            assert hook.run_js_coverage() is None


class TestRunGoCoverage:
    """Tests for the Go coverage runner."""

    def test_no_go_binary_returns_none(self, tmp_path):
        with patch.object(hook, "PROJECT_ROOT", tmp_path), \
             patch("shutil.which", return_value=None):
            assert hook.run_go_coverage() is None


class TestRunJavaMavenCoverage:
    """Tests for the Java Maven coverage runner."""

    def test_no_mvn_binary_returns_none(self, tmp_path):
        with patch.object(hook, "PROJECT_ROOT", tmp_path), \
             patch("shutil.which", return_value=None):
            assert hook.run_java_maven_coverage() is None


class TestRunJavaGradleCoverage:
    """Tests for the Java Gradle coverage runner."""

    def test_no_gradle_binary_returns_none(self, tmp_path):
        with patch.object(hook, "PROJECT_ROOT", tmp_path), \
             patch("shutil.which", return_value=None):
            # No gradlew in tmp_path either
            assert hook.run_java_gradle_coverage() is None
