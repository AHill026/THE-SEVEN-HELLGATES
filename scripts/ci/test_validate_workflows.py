"""Unit tests for the SHG workflow policy validator."""

import unittest

from validate_workflows import inspect_workflow


class WorkflowPolicyTests(unittest.TestCase):
    def test_full_sha_action_reference_passes(self):
        content = """
permissions:
  contents: read
steps:
  - name: checkout
    uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
"""
        self.assertEqual(inspect_workflow("fixture.yml", content), [])

    def test_short_commit_sha_fails(self):
        content = """
permissions:
  contents: read
steps:
  - name: checkout
    uses: actions/checkout@11d5960a326750d5838078e36cf38b85af67726
"""
        self.assertTrue(any("not pinned" in e for e in inspect_workflow("fixture.yml", content)))

    def test_local_action_reference_passes(self):
        content = """
permissions:
  contents: read
steps:
  - name: local
    uses: ./.github/actions/local
"""
        self.assertEqual(inspect_workflow("fixture.yml", content), [])

    def test_tag_only_action_reference_fails(self):
        content = """
permissions:
  contents: read
steps:
  - name: checkout
    uses: actions/checkout@v4
"""
        self.assertTrue(any("not pinned" in e for e in inspect_workflow("fixture.yml", content)))

    def test_missing_permissions_fails(self):
        self.assertTrue(any("missing explicit permissions" in e for e in inspect_workflow("fixture.yml", "name: fixture\n")))

    def test_job_level_write_all_fails(self):
        content = """
jobs:
  build:
    permissions: write-all
"""
        self.assertTrue(any("write-all" in e for e in inspect_workflow("fixture.yml", content)))

    def test_direct_secret_echo_fails(self):
        secret_ref = "$" + "{{ secrets.DEPLOY_TOKEN }}"
        content = "permissions:\n  contents: read\nsteps:\n  - run: echo " + secret_ref
        self.assertTrue(any("secret output" in e for e in inspect_workflow("fixture.yml", content)))

    def test_shell_trace_with_secret_use_fails(self):
        secret_ref = "$" + "{{ secrets.API_TOKEN }}"
        content = "permissions:\n  contents: read\nsteps:\n  - run: |\n      set -x\n      curl -H " + secret_ref
        self.assertTrue(any("shell tracing" in e for e in inspect_workflow("fixture.yml", content)))


if __name__ == "__main__":
    unittest.main()
