#!/usr/bin/env python3
"""Verify SecureByDesign template setup is working correctly.

Run after cloning from template to confirm all components are functional.

Usage:
  python3 verify-setup.py      (macOS/Linux)
  python verify-setup.py       (Windows)
"""

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
PASS = "✅"
FAIL = "❌"
WARN = "⚠️"

results = []


def check(name, passed, detail=""):
    results.append((name, passed, detail))
    icon = PASS if passed else FAIL
    print(f"  {icon} {name}" + (f" — {detail}" if detail else ""))


def section(title):
    print(f"\n{'─' * 40}")
    print(f"  {title}")
    print(f"{'─' * 40}")


def main():
    print("=" * 50)
    print("  SecureByDesign Setup Verification")
    print("=" * 50)

    # --- Steering Files ---
    section("Steering Files (.kiro/settings/)")
    settings_dir = PROJECT_ROOT / ".kiro" / "settings"
    md_files = list(settings_dir.glob("*.md"))
    check("Settings directory exists", settings_dir.is_dir())
    check(f"Steering files found ({len(md_files)})", len(md_files) >= 14, f"expected 14, found {len(md_files)}")

    # --- Skills ---
    section("Skills (.kiro/skills/)")
    skills_dir = PROJECT_ROOT / ".kiro" / "skills"
    expected_skills = ["build-order", "design-phase", "new-project", "security-review"]
    for skill in expected_skills:
        skill_file = skills_dir / skill / "SKILL.md"
        check(f"Skill: {skill}", skill_file.exists())

    # --- Hooks ---
    section("Hooks (.kiro/hooks/)")
    hooks_dir = PROJECT_ROOT / ".kiro" / "hooks"
    hook_files = list(hooks_dir.glob("*.kiro.hook"))
    check("Hooks directory exists", hooks_dir.is_dir())
    check(f"Hook files found ({len(hook_files)})", len(hook_files) >= 5, f"expected 5+, found {len(hook_files)}")

    # --- MCP Registration ---
    section("MCP Server Registration")
    mcp_json = PROJECT_ROOT / ".kiro" / "settings" / "mcp.json"
    check("mcp.json exists", mcp_json.exists())
    if mcp_json.exists():
        config = json.loads(mcp_json.read_text())
        has_server = "enterprise-governance" in config.get("mcpServers", {})
        check("enterprise-governance server registered", has_server)

    # --- uv Available ---
    section("Prerequisites")
    try:
        result = subprocess.run(["uv", "--version"], capture_output=True, text=True, timeout=5)
        check("uv installed", result.returncode == 0, result.stdout.strip())
    except (FileNotFoundError, subprocess.TimeoutExpired):
        check("uv installed", False, "Install: curl -LsSf https://astral.sh/uv/install.sh | sh")

    version = f"Python {sys.version.split()[0]}"
    major_minor = sys.version_info[:2]
    check("Python 3.11+", major_minor >= (3, 11), version)

    # --- Parser ---
    section("Deterministic Parser")
    parser = PROJECT_ROOT / ".kiro" / "powers" / "enterprise-governance" / "server" / "parse_steering.py"
    check("parse_steering.py exists", parser.exists())
    if parser.exists():
        result = subprocess.run(
            [sys.executable, str(parser)],
            capture_output=True, text=True, cwd=PROJECT_ROOT, timeout=10
        )
        check("Parser runs successfully", result.returncode == 0, result.stdout.strip().split("\n")[-1] if result.stdout else result.stderr[:80])

    # --- Generated Data Files ---
    section("Generated Data Files")
    data_dir = PROJECT_ROOT / ".kiro" / "powers" / "enterprise-governance" / "server" / "data"
    expected_files = ["approved_actions.json", "sla_table.json", "classification_rules.json",
                      "security_checklists.json", "lob_alignment.json", "manifest.json"]
    for f in expected_files:
        path = data_dir / f
        if path.exists():
            try:
                data = json.loads(path.read_text())
                non_empty = len(data) > 0 if isinstance(data, list) else len(data.keys()) > 0
                check(f"{f}", non_empty, f"{len(data)} entries" if isinstance(data, list) else "OK")
            except json.JSONDecodeError:
                check(f"{f}", False, "invalid JSON")
        else:
            check(f"{f}", False, "missing")

    # --- MCP Server Syntax ---
    section("MCP Server")
    main_py = PROJECT_ROOT / ".kiro" / "powers" / "enterprise-governance" / "server" / "main.py"
    check("main.py exists", main_py.exists())
    if main_py.exists():
        result = subprocess.run(
            [sys.executable, "-c", f"import ast; ast.parse(open(r'{main_py}').read()); print('OK')"],
            capture_output=True, text=True, timeout=5
        )
        check("main.py syntax valid", result.returncode == 0)

    # Check if uv sync has been run
    server_dir = PROJECT_ROOT / ".kiro" / "powers" / "enterprise-governance" / "server"
    venv_exists = (server_dir / ".venv").is_dir()
    check("MCP dependencies installed (uv sync)", venv_exists,
          "OK" if venv_exists else "Run: cd .kiro/powers/enterprise-governance/server && uv sync")

    # --- Control Mapping ---
    section("Compliance")
    csv_file = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.csv"
    md_file = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.md"
    check("control-standard-mapping.csv exists", csv_file.exists())
    check("control-standard-mapping.md exists", md_file.exists())

    if csv_file.exists():
        result = subprocess.run(
            [sys.executable, str(PROJECT_ROOT / ".github" / "scripts" / "validate_controls.py")],
            capture_output=True, text=True, cwd=PROJECT_ROOT, timeout=10
        )
        check("validate_controls.py passes", result.returncode == 0)

    if csv_file.exists() and md_file.exists():
        sync_script = PROJECT_ROOT / ".github" / "scripts" / "check_controls_md_sync.py"
        if sync_script.exists():
            result = subprocess.run(
                [sys.executable, str(sync_script)],
                capture_output=True, text=True, cwd=PROJECT_ROOT, timeout=10
            )
            check("CSV↔MD in sync", result.returncode == 0)

    # --- CI Workflows ---
    section("CI Workflows")
    workflows = ["ci.yml", "security-scan.yml", "codeql.yml", "dependabot-auto-merge.yml"]
    for wf in workflows:
        check(f"{wf}", (PROJECT_ROOT / ".github" / "workflows" / wf).exists())

    # --- Summary ---
    print(f"\n{'=' * 50}")
    passed = sum(1 for _, p, _ in results if p)
    failed = sum(1 for _, p, _ in results if not p)
    print(f"  Results: {passed} passed, {failed} failed")
    if failed == 0:
        print(f"  {PASS} All checks passed — setup is complete")
    else:
        print(f"  {FAIL} Some checks failed — see above")
        print(f"\n  Failed items:")
        for name, p, detail in results:
            if not p:
                print(f"    • {name}" + (f" — {detail}" if detail else ""))
    print(f"{'=' * 50}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
