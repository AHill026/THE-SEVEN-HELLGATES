# SHG CI Policy — Implementation Status Addendum

- Document ID: SHG-CI-POLICY-IMPLEMENTATION-STATUS-001
- Revision: R0.2
- Status: PROPOSED — POST-MERGE EVIDENCE RECONCILIATION
- Recorded: 2026-12-15
- Parent policy: SHG-CI-POLICY-001 R0.1 (APPROVED — PROJECT LEAD)
- Repository: AHill026/THE-SEVEN-HELLGATES
- Protected branch: main
- Budget: $0.00
- Gate 3: CLOSED — NOT AUTHORIZED

## 1. Purpose and precedence

This addendum records implementation facts that changed after the parent policy's approval snapshot. It does not change the approved policy's scope, approval, or prohibitions. For current implementation state, this addendum supersedes only time-sensitive status statements in Sections 2–4 and 9 of the parent policy. The original approval record remains intact.

## 2. Active main ruleset

Direct GitHub API verification of ruleset `29593754` (`SHG-MAIN-PROTECTION-001`) confirms:

- Enforcement: active.
- Target: `refs/heads/main` only.
- Rules: deletion, non-fast-forward, pull request, required status checks.
- Required status check: exact context `validate`.
- Strict required-status-check policy: enabled.
- Pull-request review approvals required: zero.
- Review-thread resolution: required.
- Bypass actors: zero.

The ruleset update was returned by GitHub with HTTP 200 and status `updated`. The live ruleset was subsequently fetched and inspected. No other status check was added.

## 3. Phase A check evidence

The `SHG Workflow Validation` workflow runs for pull requests targeting `main` and manual dispatch. Its exact job/check context is `validate`.

At the pre-remediation candidate revision, three consecutive successful runs were recorded:
- [49581115504](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49581115504)
- [49581264575](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49581264575)
- [49581352245](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49581352245)

After activation of the required check, the PR #9 head `aa4fc2f6e0cf1b4d85c8d121d76a5c72b19c004c` also reported `validate: success` in run [49581575920](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49581575920).

The required check is therefore ACTIVE, not pending. The PR-specific successful result proves the check completed successfully for that revision; it does not by itself prove the branch-protection failure path by deliberately submitting a failing change.

## 4. Remediation record

The following findings were identified in the read-only review and were included in PR #9. PR #9 is now merged into `main`:

| Finding | Remediation |
|---|---|
| F-001 — stale status statements | This addendum records the active ruleset and current check state; parent policy receives a pointer to this addendum. |
| F-002 — regex-only validator | Validator now parses workflow YAML structurally with Ruby's standard-library Psych parser, checks structured permissions and action references, and examines executable run blocks for common secret-output and tracing patterns. |
| F-003 — Gemini permission scope | Workflow-level permissions are read-only; `issues: write` is scoped only to the two jobs that create PR/issue comments. |
| F-004 — floating Claude installer | Dormant `curl | bash` installer, CLI invocation, and dormant OAuth-token execution path were removed. Claude execution remains explicitly disabled. |
| F-005 — malformed OIDC environment-file delimiter | Corrected the `GITHUB_ENV` write in the Claude/Notion MCP smoke workflow so the short-lived OIDC token is written as a distinct environment entry using a real newline delimiter. This correction is present in the final PR #9 head.

Regression tests were expanded to cover SHA pinning, local actions, missing and broad permissions, invalid permission levels, direct secret interpolation, secret-backed environment output, environment dumps, shell tracing, comments/quoted text, and invalid YAML.

## 5. Validator limits

The validator is a deterministic static guardrail, not a comprehensive security scanner. It:
- relies on Ruby's standard-library YAML parser (Psych) being available on the GitHub-hosted runner;
- checks common secret-output patterns in executable shell blocks, but cannot prove absence of every possible exfiltration channel;
- does not replace human review, dependency provenance review, GitHub security features, or runtime testing;
- does not verify third-party action publishers' identities or independently audit pinned action source.

These limits are intentional and must be stated wherever the validator is described.

## 6. Scope and governance

- No game source, game assets, or gameplay systems are modified by this remediation.
- No Gate 3 authorization is created.
- PR #9 was merged only within its approved CI-hardening/documentation scope; this did not authorize game implementation, release, deployment, permission expansion, or spending.
- AI-generated review output remains advisory; Project Lead disposition is required.

## 7. Final PR #9 validation and merge evidence

The final PR #9 head was `dbfc22fbc4eaa76ea664b93c78312721162461f3`. Its required `validate` job completed successfully in [run 49597751693](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49597751693):

- All seven workflow YAML files parsed successfully.
- All 13 validator regression tests passed.
- The YAML-aware static policy validator passed all seven workflow files.
- The Claude workflow jobs were skipped by explicit conditions; they are not counted as runtime smoke-test passes.

PR #9 was merged on 2026-12-15 at 17:06:02 UTC. GitHub reported `merged=true` and merge commit `097ca6b4cb9e338b740fd7baba04faff6fe5fe3f`. The `main` branch independently reported that same commit SHA and `protected=true` at post-merge verification. The active ruleset remains `SHG-MAIN-PROTECTION-001` (ID `29593754`) with exact required context `validate`, strict checking, and zero bypass actors.

The successful validation run above was on the final PR head before merge. It is not evidence of a separate `push` or `workflow_dispatch` validation run on the merge commit. The workflow currently declares `pull_request` to `main` and `workflow_dispatch` triggers; no post-merge run is claimed here.

The earlier remediation run `49594641959` and its predecessor are retained as historical evidence. The final run supersedes them for the merged PR state.


## 8. Cross-agent integration smoke-test evidence

A controlled `issue_comment` test was run against merged PR #1 on 2026-12-15. [Workflow run 49599220897](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49599220897) established the following:

- The repository Actions variable `SHG_GEMINI_FREE_TIER_CONFIRMED` was detected as `true`; the paused guard-response job was skipped and the Gemini-review job was entered.
- The Worker accepted the configured connector credential; authenticated Notion MCP calls retrieved the Agent Guide and Integration Registry.
- Gemini returned a review response after two transient HTTP 502 responses and the configured bounded retries.
- The final GitHub conversation-comment request failed with HTTP 403, `Resource not accessible by integration`.
- No credential values were read or exposed. The response content and retrieved Notion context are visible in the workflow logs, but the generated review was not posted to the PR.

The comment-permission failure is tracked separately in [PR #11](https://github.com/AHill026/THE-SEVEN-HELLGATES/pull/11), which proposes adding `pull-requests: write` only to the two jobs that publish PR conversation comments. Until that correction is validated and a follow-up smoke test succeeds, the end-to-end Gemini-to-GitHub comment path remains **NOT VERIFIED**. The Free Tier guard, connector authentication, Notion retrieval, and Gemini response generation were individually observed to work in this test.
