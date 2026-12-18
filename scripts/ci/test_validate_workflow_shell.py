"""Regression tests for embedded workflow shell syntax validation."""
import unittest

from validate_workflow_shell import validate_shell_blocks


class WorkflowShellSyntaxTests(unittest.TestCase):
    def test_valid_bash_run_block_passes(self):
        content = """permissions: {contents: read}
jobs:
  check:
    steps:
      - shell: bash
        run: |
          set -euo pipefail
          printf '%s\\n' "valid"
"""
        self.assertEqual(validate_shell_blocks("fixture.yml", content), [])

    def test_invalid_bash_run_block_fails(self):
        content = """permissions: {contents: read}
jobs:
  check:
    steps:
      - shell: bash
        run: |
          if [[ "x" == "x" ]]; then
            echo "missing fi"
"""
        errors = validate_shell_blocks("fixture.yml", content)
        self.assertTrue(errors)

    def test_valid_posix_sh_run_block_passes(self):
        content = """permissions: {contents: read}
jobs:
  check:
    steps:
      - shell: sh
        run: |
          set -eu
          printf '%s\\n' "valid"
"""
        self.assertEqual(validate_shell_blocks("fixture.yml", content), [])

    def test_non_shell_steps_are_ignored(self):
        content = """permissions: {contents: read}
jobs:
  check:
    steps:
      - shell: pwsh
        run: |
          Write-Output "not a Bash script"
"""
        self.assertEqual(validate_shell_blocks("fixture.yml", content), [])


if __name__ == "__main__":
    unittest.main()
