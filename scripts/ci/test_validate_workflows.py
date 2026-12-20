"""Regression tests for YAML-aware SHG workflow policy validation."""

import unittest

from validate_workflows import inspect_workflow


class WorkflowPolicyTests(unittest.TestCase):
    def test_full_sha_action_reference_passes(self):
        content = """
permissions:
  contents: read
jobs:
  build:
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262
"""
        self.assertEqual(inspect_workflow("fixture.yml", content), [])

    def test_short_commit_sha_fails(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    steps:
      - uses: actions/checkout@11d5960a326750d5838078e36cf38b85af67726
"""
        self.assertTrue(any("not pinned" in e for e in inspect_workflow("fixture.yml", content)))

    def test_local_action_reference_passes(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    steps:
      - uses: ./.github/actions/local
"""
        self.assertEqual(inspect_workflow("fixture.yml", content), [])

    def test_tag_only_action_reference_fails(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    steps:
      - uses: actions/checkout@v4
"""
        self.assertTrue(any("not pinned" in e for e in inspect_workflow("fixture.yml", content)))

    def test_missing_permissions_fails(self):
        self.assertTrue(any("permissions" in e for e in inspect_workflow("fixture.yml", "name: fixture\njobs: {}\n")))

    def test_workflow_and_job_write_all_fail(self):
        fixtures = [
            "permissions: write-all\njobs: {}\n",
            "permissions: {contents: read}\njobs:\n  build:\n    permissions: write-all\n",
        ]
        for content in fixtures:
            with self.subTest(content=content):
                self.assertTrue(any("write-all" in e for e in inspect_workflow("fixture.yml", content)))

    def test_direct_secret_output_in_run_fails(self):
        secret_ref = "$" + "{{ secrets.DEPLOY_TOKEN }}"
        content = "permissions: {contents: read}\njobs:\n  build:\n    steps:\n      - run: echo " + secret_ref
        self.assertTrue(any("secret expression" in e for e in inspect_workflow("fixture.yml", content)))

    def test_secret_backed_environment_echo_fails(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    steps:
      - env:
          DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
        run: echo "$DEPLOY_TOKEN"
"""
        self.assertTrue(any("secret-backed environment" in e for e in inspect_workflow("fixture.yml", content)))

    def test_printenv_without_arguments_fails_with_secret_env(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    env:
      DEPLOY_TOKEN: ${{ secrets.DEPLOY_TOKEN }}
    steps:
      - run: printenv
"""
        self.assertTrue(any("environment/secret dump" in e for e in inspect_workflow("fixture.yml", content)))

    def test_shell_trace_in_secret_env_step_fails(self):
        content = """
permissions: {contents: read}
jobs:
  build:
    steps:
      - env:
          API_TOKEN: ${{ secrets.API_TOKEN }}
        run: |
          set -x
          curl https://example.invalid
"""
        self.assertTrue(any("shell tracing" in e for e in inspect_workflow("fixture.yml", content)))

    def test_yaml_comments_do_not_create_false_violations(self):
        content = """
# uses: actions/checkout@v4
# permissions: write-all
permissions:
  contents: read
jobs:
  build:
    steps:
      - name: harmless
        run: 'echo "the comment says uses: actions/checkout@v4"'
"""
        self.assertEqual(inspect_workflow("fixture.yml", content), [])

    def test_invalid_yaml_fails(self):
        self.assertTrue(any("invalid workflow YAML" in e for e in inspect_workflow("fixture.yml", "permissions: [\n")))

    def test_invalid_permission_level_fails(self):
        content = """
permissions:
  contents: maybe
jobs: {}
"""
        self.assertTrue(any("invalid permission level" in e for e in inspect_workflow("fixture.yml", content)))


if __name__ == "__main__":
    unittest.main()
