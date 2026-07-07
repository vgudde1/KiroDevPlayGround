#!/usr/bin/env python3
"""detect-design-drift.py — postToolUse hook.
Warns when implementation changes may have drifted from the data contract or design docs.
Exit 0 always.
"""
import json, sys, os, re

event = json.loads(sys.stdin.read())
file_path = event.get("tool_input", {}).get("path", "")

if not file_path:
    sys.exit(0)

# Skip docs/config — only check source and infra
if re.search(r'(?i)\.(md|csv|txt)$', file_path):
    sys.exit(0)

# Detect what kind of drift this could cause
drift_type = None
if re.search(r'(?i)(model|schema|entity|migration|table|type)', file_path):
    drift_type = "data model"
elif re.search(r'(?i)(route|handler|controller|endpoint|api|resolver)', file_path):
    drift_type = "API route"
elif re.search(r'(?i)\.(tf|tfvars)$', file_path):
    drift_type = "infrastructure"

if not drift_type:
    sys.exit(0)

contract = os.path.join(os.getcwd(), ".kiro", "steering", "data-contract.md")
if os.path.isfile(contract):
    print(f"DESIGN DRIFT CHECK: A {drift_type} file was modified ({file_path}). "
          f"Verify that .kiro/steering/data-contract.md and any active design.md "
          f"still reflect this change. If they don't, update them or run the "
          f"design-governance-sync skill.")
else:
    print(f"DESIGN DRIFT CHECK: A {drift_type} file was modified ({file_path}) but "
          f"no data contract exists at .kiro/steering/data-contract.md. Consider "
          f"creating one if you're past the data-contract phase of the build order.")

sys.exit(0)
