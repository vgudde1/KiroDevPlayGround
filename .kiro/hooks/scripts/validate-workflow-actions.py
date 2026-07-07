#!/usr/bin/env python3
"""validate-workflow-actions.py — preToolUse hook.

Validates GitHub Action SHAs in workflow files against approved_actions.json.
- Hard block (exit 2): action not on approved list at all
- Soft warn (exit 0 with stdout warning): action name matches but SHA differs

Exit codes:
  0 = allow (with optional warning)
  2 = block (stderr returned to LLM)
"""

import json
import re
import sys
from pathlib import Path

event = json.loads(sys.stdin.read())
file_path = event.get("tool_input", {}).get("path", "")
content = event.get("tool_input", {}).get("content", "")

# Only check workflow files
if not file_path or not re.search(r"\.github/workflows/.*\.ya?ml$", file_path):
    sys.exit(0)

if not content:
    sys.exit(0)

# Load approved actions
REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent
APPROVED_FILE = REPO_ROOT / ".kiro" / "powers" / "enterprise-governance" / "server" / "data" / "approved_actions.json"

if not APPROVED_FILE.exists():
    print("⚠️ approved_actions.json not found — skipping workflow SHA validation")
    sys.exit(0)

approved = json.loads(APPROVED_FILE.read_text())
approved_by_action = {a["action"]: a for a in approved}

# Parse uses: lines — pattern: uses: owner/repo@sha # comment
uses_pattern = re.compile(r"uses:\s*([^@\s]+)@([a-f0-9]{40})")

violations = []
warnings = []

for match in uses_pattern.finditer(content):
    action = match.group(1)
    sha = match.group(2)

    # Strip sub-actions (e.g. github/codeql-action/init -> github/codeql-action)
    base_action = "/".join(action.split("/")[:2])

    if base_action not in approved_by_action:
        violations.append(
            f"❌ BLOCKED: '{base_action}' is not on the approved actions list. "
            f"Only actions from approved_actions.json may be used. "
            f"Approved actions: {', '.join(sorted(approved_by_action.keys()))}"
        )
    elif approved_by_action[base_action]["sha"] != sha:
        approved_entry = approved_by_action[base_action]
        warnings.append(
            f"⚠️ SHA mismatch for '{base_action}': "
            f"you used {sha}, approved is {approved_entry['sha']} ({approved_entry['version']}). "
            f"If the platform team approved a newer version, run template-sync to update "
            f"your local approved_actions.json. Otherwise, use the approved SHA."
        )

if violations:
    print("\n".join(violations), file=sys.stderr)
    sys.exit(2)

if warnings:
    print("\n".join(warnings))

sys.exit(0)
