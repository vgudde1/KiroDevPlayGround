#!/usr/bin/env python3
"""require-tests-for-code.py — preToolUse hook.
Warns when source code is written without corresponding tests.
Exit 0 = allow (with warning in stdout).
"""
import json, sys, os

event = json.loads(sys.stdin.read())
file_path = event.get("tool_input", {}).get("path", "")

if not file_path:
    sys.exit(0)

basename = os.path.basename(file_path)
dirname = os.path.dirname(file_path)
name, ext = os.path.splitext(basename)

# Skip if this IS a test file
test_indicators = ["test_", "_test.", ".test.", ".spec.", "tests/", "__tests__", "spec/"]
if any(t in file_path.lower() for t in test_indicators):
    sys.exit(0)

# Skip non-code files
non_code_exts = {".md", ".yaml", ".yml", ".json", ".toml", ".tf", ".tfvars",
                 ".lock", ".csv", ".txt", ".sh", ".sql", ".html", ".css"}
if ext.lower() in non_code_exts:
    sys.exit(0)

# Skip config/setup files
config_patterns = ["package.json", "tsconfig", "webpack", "vite.config",
                   "jest.config", "setup.", "requirements.txt", "dockerfile", "makefile"]
if any(p in basename.lower() for p in config_patterns):
    sys.exit(0)

# Look for common test file patterns
test_patterns = [
    os.path.join(dirname, f"{name}.test{ext}"),
    os.path.join(dirname, f"{name}.spec{ext}"),
    os.path.join(dirname, f"test_{name}{ext}"),
    os.path.join(dirname, f"{name}_test{ext}"),
    os.path.join(dirname, "..", "tests", f"{name}.test{ext}"),
    os.path.join(dirname, "..", "__tests__", f"{name}.test{ext}"),
    os.path.join(dirname, "..", "tests", f"test_{name}{ext}"),
]

if not any(os.path.isfile(p) for p in test_patterns):
    print(f"REMINDER: You are writing source code ({file_path}) with no corresponding "
          f"test file. You MUST create tests (happy path, error cases, edge cases) "
          f"for this file before marking work complete.")

sys.exit(0)
