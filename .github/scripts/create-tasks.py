#!/usr/bin/env python3
"""Create implementation tasks and test plans."""

import boto3
import json
import os
from pathlib import Path

def read_file(path):
    """Read file content."""
    return Path(path).read_text()

def invoke_bedrock(prompt, model_id="amazon.nova-pro-v1:0"):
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
            "max_new_tokens": 10000
        }
    }
    
    response = bedrock.invoke_model(
        modelId=model_id,
        body=json.dumps(request_body)
    )
    
    response_body = json.loads(response['body'].read())
    return response_body['output']['message']['content'][0]['text']

def main():
    """Create implementation tasks."""
    
    # Read design documents
    add = read_file('design/ADD.md')
    
    # Architecture decisions are now in ADD Section 2 (no separate ADR directory)
    adr_content = ""
    
    prompt = f"""You are an expert project manager. Based on the approved design, create implementation tasks and test plans.

# Architecture Design Document (includes Architecture Decisions in Section 2)
{add}

# Task
Create a comprehensive implementation plan with:

1. **Test Plan** (save as tasks/test-plan.md)
   - Unit test requirements
   - Integration test scenarios
   - End-to-end test cases
   - Performance test criteria
   - Security test requirements

2. **Implementation Tasks** (save as JSON for GitHub issues)
   - Break down into manageable tasks (2-5 days each)
   - Include acceptance criteria
   - Specify dependencies
   - Assign priorities
   - Add appropriate labels

Output format:

=== FILE: tasks/test-plan.md ===
[test plan content]
=== END FILE ===

=== FILE: tasks/implementation-tasks.json ===
[
  {{
    "title": "Task title",
    "description": "Detailed description with acceptance criteria",
    "labels": ["implementation", "backend", "priority:high"],
    "dependencies": []
  }}
]
=== END FILE ==="""

    print("📋 Invoking AWS Bedrock to create tasks...")
    response = invoke_bedrock(prompt)
    
    # Parse response and create files
    current_file = None
    current_content = []
    files_created = []
    
    for line in response.split('\n'):
        # Handle various delimiter formats
        if '=== FILE:' in line or '===FILE:' in line:
            if current_file and current_content:
                file_path = Path(current_file)
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text('\n'.join(current_content))
                files_created.append(current_file)
                print(f"✅ Created {current_file}")
            
            # Extract filename - handle markdown formatting
            filename = line.split('FILE:')[1] if 'FILE:' in line else ''
            filename = filename.strip().rstrip('=').strip()
            # Remove markdown formatting
            filename = filename.replace('`', '').replace('*', '').replace('#', '').strip()
            if filename:
                current_file = filename
                current_content = []
        elif '=== END FILE ===' in line or '===END FILE===' in line:
            if current_file and current_content:
                file_path = Path(current_file)
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text('\n'.join(current_content))
                files_created.append(current_file)
                print(f"✅ Created {current_file}")
                current_file = None
                current_content = []
        elif current_file:
            current_content.append(line)
    
    # Handle last file if no END FILE marker
    if current_file and current_content:
        file_path = Path(current_file)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text('\n'.join(current_content))
        files_created.append(current_file)
        print(f"✅ Created {current_file}")
    
    # Fallback: Extract JSON directly if delimiter parsing failed
    if 'tasks/implementation-tasks.json' not in files_created:
        print("⚠️  Delimiter parsing incomplete, trying direct JSON extraction...")
        import re
        json_match = re.search(r'\[\s*\{.*?\}\s*\]', response, re.DOTALL)
        if json_match:
            try:
                json_content = json_match.group(0)
                json.loads(json_content)  # Validate
                Path('tasks').mkdir(exist_ok=True)
                Path('tasks/implementation-tasks.json').write_text(json_content)
                files_created.append('tasks/implementation-tasks.json')
                print(f"✅ Created tasks/implementation-tasks.json (direct extraction)")
            except json.JSONDecodeError as e:
                print(f"❌ Found JSON but invalid: {e}")
        
        if 'tasks/test-plan.md' not in files_created:
            test_plan_match = re.search(r'# Test Plan.*?(?=\[|$)', response, re.DOTALL | re.IGNORECASE)
            if test_plan_match:
                Path('tasks').mkdir(exist_ok=True)
                Path('tasks/test-plan.md').write_text(test_plan_match.group(0))
                files_created.append('tasks/test-plan.md')
                print(f"✅ Created tasks/test-plan.md (direct extraction)")
    
    if not files_created:
        print("❌ No files created! AI response format issue.")
        print("Response preview:")
        print(response[:1000])
        raise Exception("Failed to parse AI response - no files created")
    
    if 'tasks/implementation-tasks.json' not in files_created:
        print("❌ Missing required file: tasks/implementation-tasks.json")
        print(f"Files created: {files_created}")
        raise Exception("Required file tasks/implementation-tasks.json not created")
    
    print(f"✅ Task creation complete! Created {len(files_created)} files.")

if __name__ == '__main__':
    main()
