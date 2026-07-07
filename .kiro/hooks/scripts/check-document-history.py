#!/usr/bin/env python3
"""check-document-history.py — postToolUse hook.
Checks that markdown documents have consistent version/date metadata
between header and footer when modified.
Exit 0 always.
"""
import json, sys, os, re

event = json.loads(sys.stdin.read())
file_path = event.get("tool_input", {}).get("path", "")

if not file_path:
    sys.exit(0)

if not file_path.lower().endswith(".md"):
    sys.exit(0)

if not os.path.isfile(file_path):
    sys.exit(0)

try:
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
except (OSError, PermissionError):
    sys.exit(0)

if len(lines) < 5:
    sys.exit(0)

head = "".join(lines[:10])
tail = "".join(lines[-10:])

issues = []

# Extract versions
version_re = re.compile(r'[Vv]ersion:?\s*([0-9]+\.[0-9]+)')
top_versions = version_re.findall(head)
bottom_versions = version_re.findall(tail)

if top_versions and bottom_versions:
    if top_versions[0] != bottom_versions[0]:
        issues.append(f"Version mismatch: header says {top_versions[0]}, footer says {bottom_versions[0]}")

# Extract dates
date_re = re.compile(r'(?:Last Updated|Date):?\s*(\w+ \d+,?\s*\d{4})', re.IGNORECASE)
top_dates = date_re.findall(head)
bottom_dates = date_re.findall(tail)

if top_dates and bottom_dates:
    if top_dates[0].strip() != bottom_dates[0].strip():
        issues.append(f"Date mismatch: header says '{top_dates[0].strip()}', footer says '{bottom_dates[0].strip()}'")

# Check governance docs have metadata at all
if re.search(r'(?i)(docs/|guides/)', file_path):
    if not top_versions and not bottom_versions:
        issues.append("No version metadata found — governance docs must have Version and Last Updated fields")
    if not top_dates and not bottom_dates:
        issues.append("No 'Last Updated' date found — governance docs must have a Last Updated field")

if issues:
    details = "\n  - ".join(issues)
    print(f"DOCUMENT HISTORY CHECK ({file_path}):\n  - {details}\n\n"
          f"Per governance: when modifying a document, update the Version (increment minor "
          f"for content changes) and Last Updated date. Ensure header and footer metadata "
          f"are consistent.")

sys.exit(0)
