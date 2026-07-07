#!/usr/bin/env python3
"""security-boundary-check.py — preToolUse hook.
Blocks writes that violate security steering standards.
Exit 0 = allow, Exit 2 = block (stderr returned to LLM).
"""
import json, sys, re

event = json.loads(sys.stdin.read())
content = event.get("tool_input", {}).get("content", "")

if not content:
    sys.exit(0)

checks = [
    (r'"Action"\s*:\s*"\*"',
     "Wildcard IAM Action detected. Per project-rules.md — no wildcard actions in IAM policies. Use least-privilege specific actions."),
    (r'"Effect"\s*:\s*"Allow".*"Resource"\s*:\s*"\*"',
     "Allow on Resource '*' detected. Per project-rules.md — resources must be scoped to specific ARNs."),
    (r'(?i)(public_access|publicly_accessible\s*=\s*true|acl\s*=\s*"public)',
     "Public access configuration detected. Per data-protection-standards.md — no public access to data stores without explicit architecture decision."),
    (r'(?i)(encrypted\s*=\s*false|sse_algorithm\s*=\s*"none")',
     "Unencrypted storage detected. Per data-protection-standards.md — all data at rest must be encrypted with CMK for customer-sensitive data or above."),
    (r'(?i)(password|secret|api_key|token)\s*=\s*"[^$][^"]{8,}"',
     "Possible hardcoded secret detected. Per secure-pipeline-standards.md — use environment variables, SSM Parameter Store, or Secrets Manager."),
]

for pattern, message in checks:
    if re.search(pattern, content):
        print(f"BLOCKED: {message}", file=sys.stderr)
        sys.exit(2)

sys.exit(0)
