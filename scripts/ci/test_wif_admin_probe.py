"""Read-only and least-privilege regression tests for the Anthropic WIF probe."""
from pathlib import Path
import unittest

from validate_workflows import parse_yaml

WORKFLOW_PATH = Path(".github/workflows/wif-admin-probe.yml")


class WifAdminProbePolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW_PATH.read_text(encoding="utf-8")
        cls.document = parse_yaml(cls.source)
        # Ruby's YAML 1.1 parser treats the unquoted GitHub key "on" as boolean
        # true; JSON serialization exposes that key as the string "true".
        cls.events = cls.document.get("on", cls.document.get("true", {}))
        cls.jobs = cls.document.get("jobs", {})

    def test_manual_dispatch_only(self):
        self.assertEqual(set(self.events), {"workflow_dispatch"})

    def test_workflow_permissions_are_minimal_and_explicit(self):
        self.assertEqual(
            self.document.get("permissions"),
            {"contents": "read", "id-token": "write"},
        )

    def test_job_is_restricted_to_main(self):
        self.assertEqual(
            self.jobs["probe"].get("if"),
            "github.ref == 'refs/heads/main'",
        )

    def test_probe_endpoint_is_read_only_and_scope_gated(self):
        endpoint = "endpoint='/v1/organizations/federation_issuers?limit=1'"
        self.assertIn(endpoint, self.source)
        self.assertLess(self.source.index("org:admin"), self.source.index(endpoint))
        self.assertNotRegex(
            self.source,
            r"(?i)curl[^\n]*(?:-X|--request)\s*(?:POST|PUT|PATCH|DELETE)",
        )
        self.assertNotRegex(
            self.source,
            r"(?i)/v1/organizations/federation_issuers[^\n]*(?:--data|-d\s)",
        )

    def test_tokens_are_masked_and_not_logged(self):
        self.assertIn('echo "::add-mask::$access_token"', self.source)
        self.assertIn("core.setSecret(token)", self.source)
        self.assertNotIn('echo "$access_token"', self.source)
        self.assertNotIn('printf "$ANTHROPIC_GITHUB_OIDC_TOKEN"', self.source)
        self.assertNotRegex(self.source, r"(?m)^\s*set\s+-[^\n]*x")

    def test_error_reporting_retains_request_id_and_redacts_tokens(self):
        self.assertIn("request_id", self.source)
        self.assertIn("[REDACTED]", self.source)
        self.assertIn("Non-JSON response omitted", self.source)

    def test_transport_failures_have_safe_summary_entries(self):
        self.assertIn("OAuth token exchange transport failed", self.source)
        self.assertIn("federation issuer request transport failed", self.source)


if __name__ == "__main__":
    unittest.main()
