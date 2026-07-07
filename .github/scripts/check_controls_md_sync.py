#!/usr/bin/env python3
"""CI check: verify control-standard-mapping.md is up-to-date with the CSV.

Regenerates the MD in memory and compares to the checked-in version.
Fails if they differ (someone edited the CSV without regenerating the MD).

Usage:
  python3 check_controls_md_sync.py

Exit code 0 = in sync, 1 = out of sync.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
MD_FILE = PROJECT_ROOT / "docs" / "compliance" / "control-standard-mapping.md"

# Import the generator
sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_controls_md import CSV_FILE, load_csv, generate_md


def main():
    if not CSV_FILE.exists():
        print(f"ERROR: {CSV_FILE} not found")
        return 1

    if not MD_FILE.exists():
        print(f"ERROR: {MD_FILE} not found — run generate_controls_md.py first")
        return 1

    # Generate expected content
    rows = load_csv()
    expected = generate_md(rows)

    # Compare to checked-in version
    actual = MD_FILE.read_text(encoding="utf-8")

    # Normalize the date line — it changes daily and shouldn't cause sync failures
    import re
    date_pattern = r"\*\*Last Regenerated:\*\* .+"
    expected_normalized = re.sub(date_pattern, "**Last Regenerated:** <DATE>", expected)
    actual_normalized = re.sub(date_pattern, "**Last Regenerated:** <DATE>", actual)

    if actual_normalized == expected_normalized:
        print("OK: control-standard-mapping.md is in sync with CSV")
        return 0
    else:
        # Find first difference for helpful output
        expected_lines = expected_normalized.split("\n")
        actual_lines = actual_normalized.split("\n")
        for i, (e, a) in enumerate(zip(expected_lines, actual_lines)):
            if e != a:
                print(f"FAIL: control-standard-mapping.md is out of sync with CSV")
                print(f"  First difference at line {i + 1}:")
                print(f"    Expected: {e[:100]}")
                print(f"    Actual:   {a[:100]}")
                break
        else:
            print(f"FAIL: Files differ in length (expected {len(expected_lines)} lines, got {len(actual_lines)})")
        print(f"\nFix: run 'python3 .github/scripts/generate_controls_md.py' and commit the result")
        return 1


if __name__ == "__main__":
    sys.exit(main())
