#!/usr/bin/env python3
"""check-documentation.py — stop hook.
Checks that recently modified source files have module-level documentation.
Exit 0 always (stop hooks inform, not block).
"""
import subprocess, sys, re, os

# Get modified files from git
try:
    result = subprocess.run(["git", "diff", "--name-only", "HEAD"],
                           capture_output=True, text=True, timeout=5)
    modified = result.stdout.strip()
    if not modified:
        result = subprocess.run(["git", "diff", "--name-only"],
                               capture_output=True, text=True, timeout=5)
        modified = result.stdout.strip()
except (subprocess.TimeoutExpired, FileNotFoundError):
    sys.exit(0)

if not modified:
    sys.exit(0)

non_code_exts = {".md", ".yaml", ".yml", ".json", ".toml", ".tf", ".tfvars",
                 ".lock", ".csv", ".txt", ".sh", ".sql", ".html", ".css"}
test_indicators = ["test_", "_test.", ".test.", ".spec.", "tests/", "__tests__", "spec/"]

undocumented = []

for file_path in modified.splitlines():
    file_path = file_path.strip()
    if not file_path:
        continue

    _, ext = os.path.splitext(file_path)
    if ext.lower() in non_code_exts:
        continue

    if any(t in file_path.lower() for t in test_indicators):
        continue

    if not os.path.isfile(file_path):
        continue

    # Check first 5 lines for documentation
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            head = "".join(f.readline() for _ in range(5))
    except (OSError, PermissionError):
        continue

    has_docs = bool(re.search(r'(^"""|^\'\'\' |^#\s+\w|^/\*\*|^//\s+\w|^/\*)', head, re.MULTILINE))
    if not has_docs:
        undocumented.append(file_path)

if undocumented:
    files = "\n  - ".join(undocumented)
    print(f"DOCUMENTATION CHECK: The following modified source files lack module-level "
          f"documentation (comment/docstring in first 5 lines):\n  - {files}\n\n"
          f"Per governance: every file must have a module-level comment explaining its purpose.")

sys.exit(0)
