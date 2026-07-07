"""Tests for validate-workflow-actions.py — preToolUse hook.

Covers:
- Approved action with correct SHA passes silently
- Approved action with wrong SHA warns
- Unknown action hard-blocks (exit 2)
- Sub-actions resolve to base action
- Non-workflow files are skipped
"""

import json
import subprocess
import sys
from pathlib import Path

HOOK_SCRIPT = Path(__file__).resolve().parent.parent / ".kiro" / "hooks" / "scripts" / "validate-workflow-actions.py"


def run_hook(file_path: str, content: str) -> tuple[int, str, str]:
    """Run the hook with a simulated event and return (exit_code, stdout, stderr)."""
    event = json.dumps({"tool_input": {"path": file_path, "content": content}})
    result = subprocess.run(
        [sys.executable, str(HOOK_SCRIPT)],
        input=event,
        capture_output=True,
        text=True,
        timeout=10,
    )
    return result.returncode, result.stdout, result.stderr


class TestWorkflowActionsHook:
    """Tests for the workflow actions validation hook."""

    def test_approved_action_correct_sha_passes(self):
        content = "    - uses: actions/checkout@9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0 # v7.0.0"
        code, stdout, stderr = run_hook(".github/workflows/ci.yml", content)
        assert code == 0
        assert stderr == ""
        assert "⚠️" not in stdout

    def test_approved_action_wrong_sha_warns(self):
        content = "    - uses: actions/checkout@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa # v6.0.2"
        code, stdout, stderr = run_hook(".github/workflows/ci.yml", content)
        assert code == 0
        assert "⚠️ SHA mismatch" in stdout
        assert "template-sync" in stdout

    def test_unknown_action_blocks(self):
        content = "    - uses: evil/malware@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa # v1.0"
        code, stdout, stderr = run_hook(".github/workflows/ci.yml", content)
        assert code == 2
        assert "BLOCKED" in stderr
        assert "evil/malware" in stderr

    def test_sub_action_resolves_to_base(self):
        content = "    - uses: github/codeql-action/init@7211b7c8077ea37d8641b6271f6a365a22a5fbfa # v4.36.0"
        code, stdout, stderr = run_hook(".github/workflows/ci.yml", content)
        assert code == 0
        assert stderr == ""

    def test_non_workflow_file_skipped(self):
        content = "uses: evil/malware@aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
        code, stdout, stderr = run_hook("src/main.py", content)
        assert code == 0
        assert stderr == ""
        assert stdout == ""

    def test_multiple_actions_one_bad(self):
        content = (
            "    - uses: actions/checkout@de0fac2e4500dabe0009e67214ff5f5447ce83dd # v6.0.2\n"
            "    - uses: unknown/action@bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb # v1.0\n"
        )
        code, stdout, stderr = run_hook(".github/workflows/ci.yml", content)
        assert code == 2
        assert "unknown/action" in stderr
