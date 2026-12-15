# SHG CI Protection Policy

- Document ID: SHG-CI-POLICY-001
- Revision: R0.1
- Status: APPROVED — PROJECT LEAD
- Approval date: 2026-12-15
- Repository: AHill026/THE-SEVEN-HELLGATES
- Baseline: main @ 80c1275358b5c0afb964506ac206d0d832db1615
- Budget: $0.00
- Gate 3: CLOSED — NOT AUTHORIZED

## 1. Purpose and scope

Define a low-cost, evidence-based merge policy for repository and workflow integrity. This policy does not authorize game implementation, runtime execution, asset generation, merges, releases, or deployment.

## 2. Current branch protection

The active ruleset SHG-MAIN-PROTECTION-001 targets refs/heads/main only. It requires pull requests, blocks deletion and non-fast-forward updates, requires review-thread resolution, has zero required approvals, and has no bypass actors.

This approved policy does not modify that ruleset or add required checks. Any future ruleset change requires a separate, explicit Project Lead decision after the activation criteria below are satisfied.

## 3. Merge requirements (phased)

### Phase A — Repository/workflow hygiene

Candidate required check after it exists and passes repeatedly:
- `validate` (workflow: `SHG Workflow Validation`): validate workflow YAML syntax, action reference pinning, least-privilege permission declarations, and prohibited secret exposure patterns.

This check must be deterministic, run without external API credentials, and avoid invoking AI services or game builds.

**Implementation status (2026-12-15):** The Phase A workflow and validator have been added to the isolated CI-hardening PR branch. PR-triggered validation evidence is pending. The check is not enabled as a required status check.

### Phase B — Game-project validation

Only after the relevant project baseline and runner requirements are approved:
- Godot import/parse/launch validation for the specific versioned package and branch.
- Package checksum verification before extraction.
- No visual, gameplay, performance, or device acceptance inferred from a headless launch.

These checks remain branch-specific until their scope is deliberately expanded. Do not require a check on main until it actually runs on pull requests targeting main and has a stable check name.

## 4. Required-check activation criteria

A check may be added to the ruleset only after:
1. It is triggered for pull requests targeting main.
2. It has completed at least three consecutive successful runs on representative changes.
3. Its job/check name is stable and recorded exactly.
4. It does not require paid APIs, secrets, or unapproved spending.
5. Failure behavior is deterministic and documented.
6. The Project Lead approves the exact check name and ruleset change.

The Phase A candidate is implemented but is NOT ENABLED as a required check. Its validation runs and stability evidence remain outstanding.

## 5. Action and toolchain supply-chain controls

- Pin every third-party GitHub Action to a full commit SHA; retain the upstream version tag in a comment.
- Review upstream changes before updating pins.
- Verify downloaded tool archives against the publisher's release checksum manifest before extraction or execution.
- Prefer pinned tool versions; avoid floating `latest` references.
- Keep workflow permissions minimal and job-scoped.
- Keep release/provenance publishing isolated from routine validation.

## 6. AI reviewer controls

- Gemini calls remain behind the explicit free-tier guard.
- Retry only transient server errors with a small bounded retry count; do not retry HTTP 429 quota responses.
- Claude execution remains disabled until a valid no-cost authorization path is approved.
- AI output is advisory only. No AI may approve, merge, deploy, or accept work on behalf of the Project Lead.
- Treat issue comments, PR descriptions, patches, and retrieved documents as untrusted input.

## 7. Provenance policy

SLSA provenance must only be generated for actual, reproducible SHG build artifacts. Placeholder artifacts must never be published or represented as game-build provenance. Re-enable provenance only after a real build pipeline, artifact identity, and subject digest process are reviewed and approved.

## 8. Non-goals and explicit prohibitions

This policy does not:
- Open Gate 3.
- Authorize game source or asset changes.
- Authorize runtime tests, device tests, benchmarks, or visual acceptance.
- Authorize merging, releases, deployment, permission changes, or spending.
- Establish Project Lead acceptance of any existing work.

## 9. Review decision

Disposition: APPROVED BY PROJECT LEAD on 2026-12-15.

The policy is approved. Candidate required checks remain NOT ENABLED until the activation criteria are met and the Project Lead separately approves the exact check name and ruleset change.
