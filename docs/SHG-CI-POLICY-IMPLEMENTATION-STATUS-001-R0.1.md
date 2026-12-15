# SHG CI Policy — Implementation Status Addendum

- Document ID: SHG-CI-POLICY-IMPLEMENTATION-STATUS-001
- Revision: R0.1
- Status: PROPOSED — EVIDENCE RECORD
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

The following findings were identified in the read-only review and are addressed in the current proposal branch:

| Finding | Remediation |
|---|---|
| F-001 — stale status statements | This addendum records the active ruleset and current check state; parent policy receives a pointer to this addendum. |
| F-002 — regex-only validator | Validator now parses workflow YAML structurally with Ruby's standard-library Psych parser, checks structured permissions and action references, and examines executable run blocks for common secret-output and tracing patterns. |
| F-003 — Gemini permission scope | Workflow-level permissions are read-only; `issues: write` is scoped only to the two jobs that create PR/issue comments. |
| F-004 — floating Claude installer | Dormant `curl | bash` installer, CLI invocation, and dormant OAuth-token execution path are removed. Claude execution remains explicitly disabled. |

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
- No merge, release, deployment, permission expansion, or spending is authorized.
- PR #9 remains a draft until the Project Lead separately reviews the complete updated diff and check evidence.
- AI-generated review output remains advisory; Project Lead disposition is required.

## 7. Post-remediation CI result

The updated PR head `866646f85f14d1cb292e87b85e08744a2d5d9e81` completed the required `validate` job successfully:

- [Run 49594641959](https://github.com/AHill026/THE-SEVEN-HELLGATES/actions/runs/49594641959) — SUCCESS.
- All seven workflow YAML files parsed successfully.
- All 13 validator regression tests passed.
- The YAML-aware static policy validator passed all seven workflow files.
- The Claude and MCP smoke jobs were skipped according to their existing conditions; these skips are not counted as validation failures.

The immediately preceding remediation run failed one newly added test because the test fixture itself contained an unquoted colon in a YAML scalar. The fixture was corrected, parser diagnostics were made concise, and the subsequent run above passed. The initial failure is retained in the evidence history rather than omitted.
