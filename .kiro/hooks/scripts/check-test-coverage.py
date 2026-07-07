#!/usr/bin/env python3
"""check-test-coverage.py — stop hook.

Detects project language, runs the appropriate coverage tool, and warns
if coverage is below the threshold (80%). Supports Python, TypeScript/JS,
Go, and Java.

Exit 0 always (stop hooks inform, not block).
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

THRESHOLD = 80
PROJECT_ROOT = Path.cwd()


def detect_language() -> str | None:
    """Detect project language from marker files (supports subdirectory layouts)."""
    if (PROJECT_ROOT / "pyproject.toml").exists() or (PROJECT_ROOT / "requirements.txt").exists():
        return "python"
    if (PROJECT_ROOT / "backend" / "requirements.txt").exists():
        return "python"
    if (PROJECT_ROOT / "package.json").exists():
        return "javascript"
    if (PROJECT_ROOT / "frontend" / "package.json").exists():
        return "javascript"
    if (PROJECT_ROOT / "go.mod").exists():
        return "go"
    if (PROJECT_ROOT / "pom.xml").exists():
        return "java-maven"
    if (PROJECT_ROOT / "build.gradle").exists() or (PROJECT_ROOT / "build.gradle.kts").exists():
        return "java-gradle"
    return None


def run_python_coverage() -> float | None:
    """Run pytest --cov and return coverage percentage."""
    if not shutil.which("pytest"):
        return None
    # Determine test directory (supports backend/ subdirectory layout)
    if (PROJECT_ROOT / "backend" / "tests").exists():
        test_dir = "backend/tests"
        cov_source = "backend"
        cov_config = PROJECT_ROOT / "backend" / ".coveragerc"
    else:
        test_dir = "tests"
        cov_source = None  # Let pytest-cov use pyproject.toml [tool.coverage] or default
        cov_config = PROJECT_ROOT / ".coveragerc"
    try:
        cmd = ["pytest", "--cov", "--cov-report=json:coverage.json", "-q", "--no-header", test_dir]
        if cov_source:
            cmd[1:2] = [f"--cov={cov_source}"]
        if cov_config.exists():
            cmd.insert(1, f"--cov-config={cov_config}")
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        cov_file = PROJECT_ROOT / "coverage.json"
        if cov_file.exists():
            data = json.loads(cov_file.read_text())
            pct = data.get("totals", {}).get("percent_covered", 0)
            cov_file.unlink()
            return pct
    except (subprocess.TimeoutExpired, Exception):
        pass
    return None


def run_js_coverage() -> float | None:
    """Run npm test with coverage and return percentage."""
    pkg = PROJECT_ROOT / "package.json"
    if not pkg.exists():
        return None
    pkg_data = json.loads(pkg.read_text())
    scripts = pkg_data.get("scripts", {})
    if "test" not in scripts:
        return None
    try:
        result = subprocess.run(
            ["npm", "test", "--", "--coverage", "--coverageReporters=json-summary"],
            capture_output=True, text=True, timeout=120,
        )
        summary = PROJECT_ROOT / "coverage" / "coverage-summary.json"
        if summary.exists():
            data = json.loads(summary.read_text())
            total = data.get("total", {})
            lines = total.get("lines", {}).get("pct", 0)
            return lines
    except (subprocess.TimeoutExpired, Exception):
        pass
    return None


def run_go_coverage() -> float | None:
    """Run go test with coverage and return percentage."""
    if not shutil.which("go"):
        return None
    try:
        result = subprocess.run(
            ["go", "test", "-coverprofile=coverage.out", "./..."],
            capture_output=True, text=True, timeout=120,
        )
        cov_file = PROJECT_ROOT / "coverage.out"
        if cov_file.exists():
            tool_result = subprocess.run(
                ["go", "tool", "cover", "-func=coverage.out"],
                capture_output=True, text=True, timeout=30,
            )
            cov_file.unlink()
            for line in tool_result.stdout.strip().splitlines():
                if "total:" in line:
                    pct_str = line.split()[-1].rstrip("%")
                    return float(pct_str)
    except (subprocess.TimeoutExpired, ValueError, Exception):
        pass
    return None


def run_java_maven_coverage() -> float | None:
    """Run mvn test and parse JaCoCo CSV report."""
    if not shutil.which("mvn"):
        return None
    try:
        subprocess.run(
            ["mvn", "test", "-q"],
            capture_output=True, text=True, timeout=300,
        )
        csv_path = PROJECT_ROOT / "target" / "site" / "jacoco" / "jacoco.csv"
        if csv_path.exists():
            import csv
            total_missed = 0
            total_covered = 0
            with open(csv_path) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    total_missed += int(row.get("LINE_MISSED", 0))
                    total_covered += int(row.get("LINE_COVERED", 0))
            total = total_missed + total_covered
            return (total_covered / total * 100) if total > 0 else 0
    except (subprocess.TimeoutExpired, Exception):
        pass
    return None


def run_java_gradle_coverage() -> float | None:
    """Run gradle test and parse JaCoCo XML report."""
    gradle_cmd = "gradlew" if (PROJECT_ROOT / "gradlew").exists() else "gradle"
    if not shutil.which(gradle_cmd) and gradle_cmd == "gradle":
        return None
    try:
        subprocess.run(
            [f"./{gradle_cmd}" if gradle_cmd == "gradlew" else gradle_cmd, "test", "jacocoTestReport", "-q"],
            capture_output=True, text=True, timeout=300,
        )
        # Parse JaCoCo CSV if available
        csv_candidates = list(PROJECT_ROOT.glob("**/jacoco/jacoco.csv"))
        if csv_candidates:
            import csv
            total_missed = 0
            total_covered = 0
            with open(csv_candidates[0]) as f:
                reader = csv.DictReader(f)
                for row in reader:
                    total_missed += int(row.get("LINE_MISSED", 0))
                    total_covered += int(row.get("LINE_COVERED", 0))
            total = total_missed + total_covered
            return (total_covered / total * 100) if total > 0 else 0
    except (subprocess.TimeoutExpired, Exception):
        pass
    return None


def main():
    lang = detect_language()
    if not lang:
        sys.exit(0)

    coverage_runners = {
        "python": run_python_coverage,
        "javascript": run_js_coverage,
        "go": run_go_coverage,
        "java-maven": run_java_maven_coverage,
        "java-gradle": run_java_gradle_coverage,
    }

    runner = coverage_runners.get(lang)
    if not runner:
        sys.exit(0)

    pct = runner()
    if pct is None:
        print(f"⚠️ Could not determine test coverage for {lang} project — ensure test framework is configured")
        sys.exit(0)

    pct = round(pct, 1)
    if pct >= THRESHOLD:
        print(f"✅ Test coverage: {pct}% (threshold: {THRESHOLD}%)")
    else:
        print(
            f"❌ Test coverage: {pct}% — below {THRESHOLD}% threshold. "
            f"Add tests for uncovered lines before marking work complete."
        )

    sys.exit(0)


if __name__ == "__main__":
    main()
