"""Deterministic markdown table parser for steering files.

Reads a manifest.json to know which tables to extract from which steering files,
parses them using AST-based markdown parsing, and writes structured JSON.
"""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
SETTINGS_DIR = REPO_ROOT / ".kiro" / "settings"
DATA_DIR = Path(__file__).resolve().parent / "data"
MANIFEST_PATH = DATA_DIR / "manifest.json"


def parse_markdown_table(lines: list[str]) -> list[dict[str, str]]:
    """Parse a markdown table from raw lines into a list of dicts."""
    if len(lines) < 2:
        return []
    # First line is header
    headers = [h.strip() for h in lines[0].strip("|").split("|")]
    # Second line is separator — skip
    rows = []
    for line in lines[2:]:
        if not line.strip() or not "|" in line:
            break
        cells = [c.strip() for c in line.strip("|").split("|")]
        row = {}
        for i, header in enumerate(headers):
            row[header] = cells[i] if i < len(cells) else ""
        rows.append(row)
    return rows


def find_table_after_heading(content: str, heading: str) -> list[dict[str, str]]:
    """Find the first markdown table that appears after a given heading."""
    lines = content.split("\n")
    heading_lower = heading.lower().strip()
    in_section = False
    table_lines = []
    collecting = False

    for line in lines:
        # Check if this is a heading
        if re.match(r"^#{1,6}\s+", line):
            line_heading = re.sub(r"^#{1,6}\s+", "", line).strip().lower()
            # Strip numbering prefixes like "6. " or "1. "
            line_heading = re.sub(r"^\d+\.\s*", "", line_heading)
            if line_heading == heading_lower:
                in_section = True
                collecting = False
                table_lines = []
                continue
            elif in_section and collecting:
                # Hit next heading while collecting — stop
                break
            elif in_section:
                # Sub-heading within section, keep looking
                pass

        if in_section:
            if "|" in line and "---" not in line.replace("|", "").replace("-", "").strip():
                collecting = True
                table_lines.append(line)
            elif collecting and "|" in line:
                table_lines.append(line)
            elif collecting and line.strip() == "":
                # Blank line after table — done
                break
            elif collecting:
                break

    return parse_markdown_table(table_lines)


def find_table_by_header_match(content: str, first_column_header: str, heading_context: str = None) -> list[dict[str, str]]:
    """Find a table by matching its first column header name, optionally within a heading context."""
    lines = content.split("\n")
    target_section = heading_context.lower().strip() if heading_context else None
    in_section = target_section is None  # If no context, search everywhere
    table_lines = []

    for i, line in enumerate(lines):
        if target_section and re.match(r"^#{1,6}\s+", line):
            line_heading = re.sub(r"^#{1,6}\s+", "", line).strip().lower()
            if line_heading == target_section:
                in_section = True
            elif in_section and not line_heading.startswith(target_section):
                in_section = False

        if in_section and "|" in line:
            stripped = line.strip()
            if stripped.startswith("|"):
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                if cells and cells[0].lower() == first_column_header.lower():
                    # Found the header row — collect this table
                    table_lines = [line]
                    for j in range(i + 1, len(lines)):
                        if "|" in lines[j]:
                            table_lines.append(lines[j])
                        else:
                            break
                    return parse_markdown_table(table_lines)

    return []


def extract_approved_actions(content: str) -> list[dict]:
    """Extract the GitHub Actions approved versions table."""
    raw = find_table_after_heading(content, "GitHub Actions — Approved Versions")
    actions = []
    for row in raw:
        action = row.get("Action", "").strip()
        version = row.get("Version", "").strip()
        sha = row.get("Commit SHA", "").strip().strip("`")
        if action and version and sha:
            actions.append({"action": action, "version": version, "sha": sha})
    return actions


def extract_sla_table(content: str) -> list[dict]:
    """Extract the vulnerability remediation SLA table."""
    raw = find_table_after_heading(content, "By Severity")
    slas = []
    for row in raw:
        cvss = row.get("CVSS Score", "").strip()
        severity = row.get("Severity", "").strip()
        sla = row.get("Remediation SLA", "").strip()
        pipeline = row.get("Pipeline Behaviour", "").strip()
        # Clean emoji from pipeline
        pipeline = re.sub(r"[❌⚠️✅]\s*", "", pipeline).strip()
        if cvss and severity:
            # Parse CVSS range
            match = re.match(r"([\d.]+)[–-]([\d.]+)", cvss)
            if match:
                slas.append({
                    "cvss_min": float(match.group(1)),
                    "cvss_max": float(match.group(2)),
                    "severity": severity,
                    "remediation_sla": sla,
                    "pipeline_behaviour": pipeline,
                })
    return slas


def extract_classification_levels(content: str) -> list[dict]:
    """Extract the data classification levels table."""
    raw = find_table_after_heading(content, "Classification Levels")
    levels = []
    for row in raw:
        level = row.get("Level", "").strip()
        definition = row.get("Definition", "").strip()
        examples = row.get("Examples", "").strip()
        if level:
            levels.append({"level": level, "definition": definition, "examples": examples})
    return levels


def extract_encryption_at_rest(content: str) -> list[dict]:
    """Extract the encryption at rest table."""
    raw = find_table_after_heading(content, "At Rest")
    entries = []
    for row in raw:
        classification = row.get("Classification", "").strip()
        requirement = row.get("Encryption Requirement", "").strip()
        aws_key = row.get("AWS Key Type", "").strip()
        azure_key = row.get("Azure Key Type", "").strip()
        if classification:
            entries.append({
                "classification": classification,
                "encryption_requirement": re.sub(r"[✅❌]\s*", "", requirement).strip(),
                "aws_key_type": aws_key,
                "azure_key_type": azure_key,
            })
    return entries


def extract_mandatory_services(content: str, heading: str) -> list[dict]:
    """Extract a mandatory services table (AWS or Azure)."""
    raw = find_table_after_heading(content, heading)
    services = []
    for row in raw:
        service = row.get("Service", "").strip()
        purpose = row.get("Purpose", "").strip()
        config = row.get("Configuration", "").strip()
        # Clean emoji from config
        config = re.sub(r"[✅❌]\s*", "", config).strip()
        if service:
            services.append({"service": service, "purpose": purpose, "configuration": config})
    return services


def extract_alert_routing(content: str) -> list[dict]:
    """Extract the alert routing table."""
    raw = find_table_after_heading(content, "Alert Routing")
    routes = []
    for row in raw:
        source = row.get("Source", "").strip()
        severity = row.get("Severity", "").strip()
        route = row.get("Route", "").strip()
        if source:
            routes.append({"source": source, "severity": severity, "route": route})
    return routes


def extract_lob_alignment(content: str) -> list[dict]:
    """Extract the LOB alignment table."""
    raw = find_table_after_heading(content, "Managed Segregation")
    if not raw:
        # Try alternate heading
        raw = find_table_by_header_match(content, "Line of Business", "Managed Segregation")
    lobs = []
    for row in raw:
        lob = row.get("Line of Business", "").strip()
        provider = row.get("Preferred Provider", "").strip()
        rationale = row.get("Rationale", "").strip()
        if lob:
            lobs.append({"lob": lob, "preferred_provider": provider.lower(), "rationale": rationale})
    return lobs


def run_extraction(manifest: dict) -> dict[str, bool]:
    """Run all auto_generate extractions from the manifest. Returns {output: success}."""
    results = {}

    extractors = {
        "approved_actions.json": lambda c, _: extract_approved_actions(c),
        "sla_table.json": lambda c, _: extract_sla_table(c),
        "classification_rules.json": lambda c, _: {
            "levels": extract_classification_levels(c),
            "encryption_at_rest": extract_encryption_at_rest(
                (SETTINGS_DIR / "data-protection-standards.md").read_text(encoding="utf-8")
            ),
        },
        "security_checklists.json": lambda c, _: {
            "aws_mandatory_services": extract_mandatory_services(c, "Every AWS Account Must Have"),
            "azure_mandatory_services": extract_mandatory_services(c, "Every Azure Subscription Must Have"),
            "alert_routing": extract_alert_routing(c),
        },
        "lob_alignment.json": lambda c, _: extract_lob_alignment(c),
    }

    for item in manifest.get("auto_generate", []):
        source_file = SETTINGS_DIR / item["source"]
        output_file = DATA_DIR / item["output"]
        output_name = item["output"]

        if not source_file.exists():
            print(f"ERROR: Source file not found: {source_file}")
            results[output_name] = False
            continue

        content = source_file.read_text(encoding="utf-8")

        if output_name in extractors:
            try:
                data = extractors[output_name](content, item)
                output_file.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
                results[output_name] = True
                print(f"OK: {output_name} ({source_file.name})")
            except Exception as e:
                print(f"ERROR: {output_name} — {e}")
                results[output_name] = False
        else:
            print(f"SKIP: No extractor for {output_name}")
            results[output_name] = False

    # Check manual_review items for changes (informational)
    for item in manifest.get("manual_review", []):
        output_file = DATA_DIR / item["output"]
        if not output_file.exists():
            print(f"WARN: Manual review file missing: {item['output']} — needs initial authoring")

    return results


def main():
    if not MANIFEST_PATH.exists():
        print(f"ERROR: Manifest not found at {MANIFEST_PATH}")
        sys.exit(1)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    results = run_extraction(manifest)

    failures = [k for k, v in results.items() if not v]
    if failures:
        print(f"\nFAILED: {', '.join(failures)}")
        sys.exit(1)
    else:
        print(f"\nAll {len(results)} extractions successful.")


if __name__ == "__main__":
    main()
