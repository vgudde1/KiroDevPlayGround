#!/usr/bin/env python3
"""check-dependency-vulnerabilities.py — stop hook.

Checks for CRITICAL/HIGH vulnerabilities in lock files using trivy.
Exit 0 always (stop hooks inform, not block).
"""

import shutil
import subprocess
import sys

if not shutil.which("trivy"):
    print("⚠️ trivy not installed — skipping dependency vulnerability check")
    sys.exit(0)

try:
    result = subprocess.run(
        ["trivy", "fs", "--severity", "CRITICAL,HIGH", "--exit-code", "1", "--quiet", "."],
        capture_output=True,
        text=True,
        timeout=60,
    )
    if result.returncode != 0:
        print("❌ CRITICAL/HIGH dependency vulnerabilities found:")
        print(result.stdout)
        print("Run 'uv lock --upgrade' or update the affected lock file to fix.")
    else:
        print("✅ No CRITICAL/HIGH dependency vulnerabilities")
except subprocess.TimeoutExpired:
    print("⚠️ trivy timed out — skipping")
except Exception as e:
    print(f"⚠️ trivy check failed: {e}")

sys.exit(0)
