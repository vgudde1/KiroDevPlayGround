#!/usr/bin/env python3
"""Validate design documents against steering standards."""

import boto3
import json
import os
from pathlib import Path

def read_file(path):
    """Read file content."""
    return Path(path).read_text()

def invoke_bedrock(prompt, model_id="amazon.nova-pro-v1:0", max_tokens=10000):
    """Invoke AWS Bedrock with Nova Pro."""
    bedrock = boto3.client('bedrock-runtime', region_name='eu-west-2')
    
    request_body = {
        "messages": [
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        "inferenceConfig": {
            "max_new_tokens": max_tokens
        }
    }
    
    response = bedrock.invoke_model(
        modelId=model_id,
        body=json.dumps(request_body)
    )
    
    response_body = json.loads(response['body'].read())
    
    # Extract token usage
    usage = response_body.get('usage', {})
    input_tokens = usage.get('inputTokens', 0)
    output_tokens = usage.get('outputTokens', 0)
    
    return {
        'text': response_body['output']['message']['content'][0]['text'],
        'input_tokens': input_tokens,
        'output_tokens': output_tokens,
        'model': model_id
    }

def main():
    """Validate design documents."""
    
    # Read all design documents
    design_docs = {}
    design_dir = Path('design')
    
    for file_path in design_dir.rglob('*.md'):
        design_docs[str(file_path)] = read_file(file_path)
    
    for file_path in design_dir.rglob('*.puml'):
        design_docs[str(file_path)] = read_file(file_path)
    
    # Read steering standards from repo first, fall back to user settings
    steering_files = {}
    repo_steering = Path('.kiro/settings')
    home_steering = Path.home() / '.kiro' / 'settings'
    steering_dir = repo_steering if repo_steering.exists() else home_steering
    if steering_dir.exists():
        for steering_file in steering_dir.glob('*-steering-standards.md'):
            steering_files[steering_file.name] = read_file(steering_file)
    
    # Read design standards from repo first, fall back to user settings
    design_standards_path = repo_steering / 'design-phase-automation.md'
    if not design_standards_path.exists():
        design_standards_path = home_steering / 'design-phase-automation.md'
    if design_standards_path.exists():
        design_standards = read_file(design_standards_path)
    else:
        design_standards = "Follow standard design documentation practices."
    
    # Build design content
    design_content = "\n\n".join([f"## {path}\n{content}" for path, content in design_docs.items()])
    steering_content = "\n\n".join([f"## {name}\n{content}" for name, content in steering_files.items()])
    
    prompt = f"""You are an expert architecture reviewer. Validate the design documents against steering standards and best practices.

# Design Standards
{design_standards}

# Steering Standards
{steering_content}

# Design Documents to Validate
{design_content}

# Task
Produce a comprehensive compliance report with:

1. **Executive Summary**
   - Overall compliance score (0-100)
   - Critical issues count
   - Recommendation: Approve / Conditional Approve / Reject

2. **Architecture Decisions Analysis**
   - List all architecture decisions found in ADD Section 2
   - Validate each decision against steering standards
   - Flag any decisions that deviate from standards

3. **Security Compliance**
   - Check threat models completeness (BOTH STRIDE and DREAD required)
   - **STRIDE (Threat Identification):** Verify all 6 categories (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)
   - **DREAD (Risk Scoring):** Verify all 5 categories (Damage, Reproducibility, Exploitability, Affected Users, Discoverability)
   - Verify security controls align with standards
   - Identify missing security considerations
   - Check that critical threats have mitigations
   - Verify DREAD scores are calculated for critical STRIDE threats

4. **Technical Standards Compliance**
   - Verify technology choices match approved standards
   - Check for prohibited technologies
   - Validate architecture patterns

5. **Best Practice Deviations**
   - List any deviations from best practices
   - Assess severity (Critical / High / Medium / Low)
   - Provide remediation recommendations

6. **Quality Checklist**
   - Verify all required deliverables present (ADD with architecture decisions, STRIDE, DREAD, C4 diagrams)
   - **Check ADD.md contains all 17 required sections plus Appendix A:**
     1. Solution Overview
     2. Architecture Decisions
     3. Architecture
     4. Integration
     5. Security
     6. Cost Analysis
     7. Operational Considerations
     8. Resilience & High Availability
     9. Backup & Disaster Recovery
     10. Licensing Requirements
     11. Scaling Strategy
     12. Team Requirements
     13. Open Questions & Risks
     14. Success Criteria
     15. Next Steps & Timeline
     16. Error Handling Strategy
     17. Testing Strategy
     Appendix A: Standards-Driven Decisions
   - Check documentation completeness
   - Validate diagram quality (C4 format, stdlib includes)

7. **Recommendations**
   - Required changes before approval
   - Suggested improvements
   - Follow-up items

Format as markdown suitable for Architecture Review Board."""

    # Get model and max tokens from environment or use defaults
    model_id = os.environ.get('BEDROCK_MODEL_ID', 'amazon.nova-pro-v1:0')
    max_tokens = int(os.environ.get('BEDROCK_MAX_TOKENS', '10000'))
    
    print(f"🔍 Invoking AWS Bedrock to validate design...")
    print(f"   Model: {model_id}")
    print(f"   Max output tokens: {max_tokens}")
    
    result = invoke_bedrock(prompt, model_id=model_id, max_tokens=max_tokens)
    report = result['text']
    
    # Add token usage footer to report
    token_footer = f"""

---

## Validation Metadata

**Model:** `{result['model']}`  
**Input Tokens:** {result['input_tokens']:,}  
**Output Tokens:** {result['output_tokens']:,}  
**Total Tokens:** {result['input_tokens'] + result['output_tokens']:,}  
**Cost Estimate:** ${(result['input_tokens'] * 0.0008 / 1000) + (result['output_tokens'] * 0.0032 / 1000):.4f} USD

**Note:** Output was limited to {max_tokens:,} tokens. If report seems incomplete, increase `BEDROCK_MAX_TOKENS` in workflow settings.
"""
    
    report_with_metadata = report + token_footer
    
    # Save report
    validation_dir = Path('validation')
    validation_dir.mkdir(exist_ok=True)
    
    report_path = validation_dir / 'compliance-report.md'
    report_path.write_text(report_with_metadata)
    
    print(f"✅ Validation report created: {report_path}")
    print(f"   Input tokens: {result['input_tokens']:,}")
    print(f"   Output tokens: {result['output_tokens']:,}")
    print(f"   Total tokens: {result['input_tokens'] + result['output_tokens']:,}")
    
    # Create summary for GitHub Actions
    summary_path = Path(os.environ.get('GITHUB_STEP_SUMMARY', '/dev/null'))
    if summary_path.exists() or str(summary_path) != '/dev/null':
        summary_path.write_text(f"# Design Validation Complete\n\n{report[:1000]}...\n\n**Tokens Used:** {result['input_tokens']:,} input + {result['output_tokens']:,} output = {result['input_tokens'] + result['output_tokens']:,} total\n\nSee full report: `validation/compliance-report.md`")

if __name__ == '__main__':
    main()
