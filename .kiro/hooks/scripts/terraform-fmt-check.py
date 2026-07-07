#!/usr/bin/env python3
"""terraform-fmt-check.py — stop hook.
Checks terraform formatting on modified .tf files.
Exit 0 always (stop hooks inform, not block).
"""
import subprocess, sys, shutil

# Check if terraform is available
if not shutil.which("terraform"):
    sys.exit(0)

# Find modified .tf files
try:
    result = subprocess.run(["git", "diff", "--name-only"],
                           capture_output=True, text=True, timeout=5)
    tf_files = [f for f in result.stdout.strip().splitlines() if f.endswith(".tf")]
except (subprocess.TimeoutExpired, FileNotFoundError):
    sys.exit(0)

if not tf_files:
    sys.exit(0)

# Run fmt check
try:
    fmt_result = subprocess.run(["terraform", "fmt", "-check", "-recursive"],
                               capture_output=True, text=True, timeout=15)
    if fmt_result.returncode != 0:
        print("TERRAFORM FMT: The following files need formatting:")
        print(fmt_result.stdout)
        print("\nRun 'terraform fmt -recursive' to fix.")
except (subprocess.TimeoutExpired, FileNotFoundError):
    pass

sys.exit(0)
