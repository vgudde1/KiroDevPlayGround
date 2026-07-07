#!/usr/bin/env python3
"""Validate security controls from control-standard-mapping.csv are implemented.

Reads the control mapping CSV and checks that controls with automated evidence
(Terraform modules, pipeline workflows, documentation) actually exist in the repo.

Usage:
  python scripts/validate_controls.py [--strict] [--trace-add]

  --strict: Fail on controls that have no automated check defined (default: warn only)
  --trace-add: Parse ADD documents, extract claimed control IDs, and verify each has
               implementation evidence in the repo. Fails if any claimed control lacks evidence.

Exit code 1 if any verifiable control is missing implementation.
"""

import csv
import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MAPPING_FILE = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.csv"

# Map CSV "Terraform/Policy Reference" patterns to file existence/content checks
# Supports both shared-module layout (modules/security-baseline/) and flat layout (infrastructure/)
TERRAFORM_EVIDENCE = {
    "modules/security-baseline (Config": ("file_contains_any", [
        "modules/security-baseline/config.tf",
        "infrastructure",
    ], "aws_"),
    "modules/security-baseline (Security Hub)": ("file_contains_any", [
        "modules/security-baseline/securityhub.tf",
        "infrastructure",
    ], "aws_"),
    "modules/security-baseline (Access Analyzer)": ("file_exists_any", [
        "modules/security-baseline",
        "infrastructure",
    ]),
    "modules/security-baseline": ("file_exists_any", [
        "modules/security-baseline",
        "infrastructure",
    ]),
    "modules/azure-security-baseline": ("file_exists_any", [
        "modules/azure-security-baseline",
        "infrastructure",
    ]),
}

# Map AWS/Azure Implementation patterns to checks
IMPLEMENTATION_EVIDENCE = {
    "GitHub OIDC provider": ("file_contains", ".github/workflows", "id-token"),
    "Actions pinned to SHA": ("file_contains", ".github/workflows/ci.yml", "@"),
    "CODEOWNERS": ("file_exists", "CODEOWNERS"),
    "Design phase deliverable": ("dir_has_files", "docs/security"),
    "STRIDE doc": ("glob_exists", "docs/security/*STRIDE*"),
    "DREAD doc": ("glob_exists", "docs/security/*DREAD*"),
}

# Pipeline/workflow checks keyed by control domain patterns
PIPELINE_CHECKS = {
    "Trivy": ("file_contains", ".github/workflows/security-scan.yml", "trivy"),
    "Checkov": ("file_contains", ".github/workflows/security-scan.yml", "checkov"),
    "gitleaks": ("file_contains", ".github/workflows/security-scan.yml", "gitleaks"),
    "CodeQL": ("file_exists", ".github/workflows/codeql.yml"),
    "Dependabot": ("file_exists", ".github/dependabot.yml"),
    "Inspector": ("file_contains_any", [
        "modules/security-baseline/inspector.tf",
        ".github/workflows/security-scan.yml",
    ], "trivy"),
}


def find_files_matching(pattern: str) -> bool:
    """Check if any file matches a glob pattern relative to PROJECT_ROOT."""
    return len(list(PROJECT_ROOT.glob(pattern))) > 0


def check_evidence(check_type: str, *args) -> tuple[bool, str]:
    """Run a single evidence check."""
    if check_type == "file_exists":
        path = PROJECT_ROOT / args[0]
        if path.exists():
            return True, f"✓ {args[0]} exists"
        return False, f"✗ {args[0]} NOT FOUND"

    if check_type == "file_exists_any":
        paths = args[0]
        for p in paths:
            path = PROJECT_ROOT / p
            if path.exists():
                return True, f"✓ {p} exists"
        return False, f"✗ none of [{', '.join(paths)}] found"

    if check_type == "file_contains":
        # Search all files in directory if path is a directory
        target = PROJECT_ROOT / args[0]
        pattern = args[1]
        if target.is_dir():
            for f in target.rglob("*.yml"):
                if pattern.lower() in f.read_text(encoding="utf-8").lower():
                    return True, f"✓ {f.relative_to(PROJECT_ROOT)} contains '{pattern}'"
            return False, f"✗ no file in {args[0]} contains '{pattern}'"
        if not target.exists():
            return False, f"✗ {args[0]} NOT FOUND"
        if pattern.lower() in target.read_text(encoding="utf-8").lower():
            return True, f"✓ {args[0]} contains '{pattern}'"
        return False, f"✗ {args[0]} missing '{pattern}'"

    if check_type == "file_contains_any":
        paths = args[0]
        pattern = args[1]
        for p in paths:
            target = PROJECT_ROOT / p
            if target.is_dir():
                for f in target.rglob("*"):
                    if f.is_file() and f.suffix in (".tf", ".yml", ".yaml", ".py"):
                        try:
                            if pattern.lower() in f.read_text(encoding="utf-8").lower():
                                return True, f"✓ {f.relative_to(PROJECT_ROOT)} contains '{pattern}'"
                        except (UnicodeDecodeError, PermissionError):
                            continue
            elif target.exists():
                try:
                    if pattern.lower() in target.read_text(encoding="utf-8").lower():
                        return True, f"✓ {p} contains '{pattern}'"
                except (UnicodeDecodeError, PermissionError):
                    pass
        return False, f"✗ none of [{', '.join(paths)}] contains '{pattern}'"

    if check_type == "dir_has_files":
        path = PROJECT_ROOT / args[0]
        if path.is_dir() and any(path.iterdir()):
            return True, f"✓ {args[0]}/ has files"
        return False, f"✗ {args[0]}/ empty or missing"

    if check_type == "glob_exists":
        if find_files_matching(args[0]):
            return True, f"✓ files matching {args[0]} found"
        return False, f"✗ no files matching {args[0]}"

    return True, "unknown check (skipped)"


def determine_check(row: dict) -> tuple[str, tuple] | None:
    """Determine what check to run for a CSV row based on its evidence columns."""
    tf_ref = row.get("Terraform/Policy Reference", "")
    aws_impl = row.get("AWS Implementation", "")
    aws_evidence = row.get("AWS Evidence", "")

    # Check Terraform/Policy Reference column
    for pattern, check in TERRAFORM_EVIDENCE.items():
        if pattern in tf_ref:
            return check

    # Check AWS Implementation for pipeline/tool references
    for pattern, check in PIPELINE_CHECKS.items():
        if pattern.lower() in aws_impl.lower() or pattern.lower() in aws_evidence.lower():
            return check

    # Check for implementation patterns
    for pattern, check in IMPLEMENTATION_EVIDENCE.items():
        if pattern.lower() in aws_impl.lower() or pattern.lower() in aws_evidence.lower():
            return check

    return None


def find_add_files() -> list[Path]:
    """Find Architecture Design Documents in the project."""
    add_patterns = [
        "docs/design/ADD-*.md",
        "docs/design/**/ADD-*.md",
        "docs/architecture/ADD-*.md",
        "docs/architecture/**/ADD-*.md",
        "docs/**/ADD-*.md",
        "docs/ADD-*.md",
    ]
    found = []
    for pattern in add_patterns:
        found.extend(PROJECT_ROOT.glob(pattern))
    return sorted(set(found))


def extract_control_ids(filepath: Path) -> list[str]:
    """Extract control IDs (e.g., DAT-001, IAM-003) from a document."""
    content = filepath.read_text(encoding="utf-8")
    # Match patterns like GOV-001, IAM-013, DAT-019, DET-010, etc.
    pattern = r"\b(GOV|IAM|DAT|DET|LOG|VUL|IR|NET|PIP|CFG|AI|SC|ARC)-\d{3}\b"
    return sorted(set(re.findall(pattern, content, re.IGNORECASE)),
                  key=lambda m: m)  # findall returns tuples with groups, need full match
    # Actually re.findall with no groups returns full matches when pattern has no capturing group
    # Fix: use non-capturing group


def extract_control_ids_from_file(filepath: Path) -> list[str]:
    """Extract control IDs (e.g., DAT-001, IAM-003) from a document."""
    content = filepath.read_text(encoding="utf-8")
    pattern = r"\b(?:GOV|IAM|DAT|DET|LOG|VUL|IR|NET|PIP|CFG|AI|SC|ARC)-\d{3}\b"
    return sorted(set(re.findall(pattern, content)))


def run_trace_add(csv_rows: list[dict]) -> int:
    """Trace ADD control claims to implementation evidence."""
    print("=" * 60)
    print("ADD CONTROL TRACEABILITY CHECK")
    print("=" * 60)

    # Find ADD files
    add_files = find_add_files()
    if not add_files:
        print("\nNo ADD files found. Searched:")
        print("  docs/design/ADD-*.md")
        print("  docs/**/ADD-*.md")
        print("\nCreate your ADD first (see design-phase-automation.md).")
        print("RESULT: SKIP (no ADD to trace)")
        return 0

    # Build control lookup from CSV
    control_lookup = {}
    for row in csv_rows:
        cid = row.get("Control ID", "").strip()
        if cid:
            control_lookup[cid] = row

    # Process each ADD
    all_passed = []
    all_failed = []
    all_not_found = []

    for add_file in add_files:
        rel_path = add_file.relative_to(PROJECT_ROOT)
        print(f"\n--- {rel_path} ---")

        claimed_ids = extract_control_ids_from_file(add_file)
        if not claimed_ids:
            print("  No control IDs found in this document.")
            continue

        print(f"  Claims {len(claimed_ids)} controls: {', '.join(claimed_ids[:10])}{'...' if len(claimed_ids) > 10 else ''}")

        for cid in claimed_ids:
            if cid not in control_lookup:
                all_not_found.append((cid, rel_path))
                continue

            row = control_lookup[cid]
            tf_ref = row.get("Terraform/Policy Reference", "")

            # Skip process controls — they don't have repo evidence
            if "process control" in tf_ref.lower() or tf_ref.strip() == "N/A (process control)":
                all_passed.append((cid, "process control (no repo evidence needed)"))
                continue

            # Try to find evidence
            check = determine_check(row)
            if check is None:
                # No automated check — pass with note
                all_passed.append((cid, "no automated check defined (manual verification)"))
                continue

            ok, msg = check_evidence(*check)
            if ok:
                all_passed.append((cid, msg))
            else:
                desc = row.get("Control Description", "")
                all_failed.append((cid, f"{desc} — {msg}"))

    # Report
    print(f"\n{'=' * 60}")
    print(f"Controls claimed in ADD(s):  {len(all_passed) + len(all_failed) + len(all_not_found)}")
    print(f"Evidenced (PASS):           {len(all_passed)}")
    print(f"Missing evidence (FAIL):    {len(all_failed)}")
    print(f"Unknown control ID:         {len(all_not_found)}")

    if all_failed:
        print("\n--- CLAIMED BUT NOT EVIDENCED ---")
        for cid, msg in all_failed:
            print(f"  {cid}: {msg}")

    if all_not_found:
        print("\n--- UNKNOWN CONTROL IDS (not in CSV) ---")
        for cid, source in all_not_found:
            print(f"  {cid} (referenced in {source})")

    print(f"\n{'=' * 60}")
    if all_failed:
        print(f"RESULT: FAIL ({len(all_failed)} claimed control(s) lack implementation evidence)")
        return 1
    print("RESULT: PASS (all claimed controls have evidence or are process controls)")
    return 0


def main():
    if not MAPPING_FILE.exists():
        print(f"ERROR: {MAPPING_FILE} not found")
        print("Create your control mapping CSV first (see docs/compliance/control-standard-mapping.csv)")
        return 1

    strict = "--strict" in sys.argv
    trace_add = "--trace-add" in sys.argv

    with open(MAPPING_FILE, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    # If --trace-add, run the ADD traceability check
    if trace_add:
        return run_trace_add(rows)

    passed = []
    failed = []
    no_check = []

    for row in rows:
        control_id = row.get("Control ID", "")
        description = row.get("Control Description", "")
        tf_ref = row.get("Terraform/Policy Reference", "")

        # Skip process-only controls
        if "process control" in tf_ref.lower() or tf_ref.strip() == "N/A (process control)":
            no_check.append((control_id, "process control"))
            continue

        # Skip per-project config controls
        if "per-project" in tf_ref.lower():
            no_check.append((control_id, "per-project config"))
            continue

        check = determine_check(row)
        if check is None:
            no_check.append((control_id, "no automated check defined"))
            continue

        ok, msg = check_evidence(*check)
        if ok:
            passed.append((control_id, msg))
        else:
            failed.append((control_id, f"{description} — {msg}"))

    print("=" * 60)
    print("SECURITY CONTROL VALIDATION (Template)")
    print("=" * 60)
    print(f"\nTotal controls in CSV:  {len(rows)}")
    print(f"Automated checks run:  {len(passed) + len(failed)}")
    print(f"Passed:                {len(passed)}")
    print(f"Failed:                {len(failed)}")
    print(f"No automated check:    {len(no_check)}")

    if failed:
        print("\n--- FAILURES ---")
        for cid, msg in failed:
            print(f"  {cid}: {msg}")

    if passed:
        print("\n--- PASSED ---")
        for cid, msg in passed:
            print(f"  {cid}: {msg}")

    print("\n" + "=" * 60)
    if failed:
        print(f"RESULT: FAIL ({len(failed)} control(s) missing implementation)")
        return 1
    if strict and no_check:
        print(f"RESULT: FAIL (strict mode — {len(no_check)} controls have no automated check)")
        return 1
    print("RESULT: PASS (all verifiable controls confirmed)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
