# SHG Secure Physical Worker Connector R03

**Status:** Local enrollment and signed-job validation foundation  
**Branch:** `shg/cloud-gpu-infrastructure-r01`  
**Vendors:** NVIDIA and AMD; transport/backend-neutral

## Scope

R03 defines a least-privilege worker identity and validates signed, bounded job manifests. This release is intentionally local-only: there is no coordinator endpoint or remote transport in the repository yet, and the agent does not execute jobs.

This prevents an unreviewed GPU worker from becoming a remote shell or arbitrary command runner.

## Create a local registration request

```bash
python3 tools/gpu_manager/shg_secure_worker_connector_r03.py \
  --worker-id shg-worker-001 \
  --write-registration ./worker-registration.json
```

The registration file contains host platform/architecture, a one-way host fingerprint, requested read-only capabilities, and explicit denied permissions. It contains no credentials or hardware serial number.

The request is **not** an enrollment confirmation. It must be reviewed and accepted by a future coordinator before a worker is trusted.

## Validate a signed job manifest (no execution)

Set a high-entropy secret through a secure environment mechanism (never commit it or paste it into logs):

```bash
export SHG_WORKER_HMAC_SECRET='use-a-random-secret-of-at-least-32-characters'
python3 tools/gpu_manager/shg_secure_worker_connector_r03.py \
  --worker-id shg-worker-001 \
  --verify-job ./job-manifest.json
```

The signature is HMAC-SHA256 over canonical JSON of every manifest field except `signature_hmac_sha256`. The coordinator must create the signature using the same canonicalization rules.

Required manifest fields:

- `schema`: `shg.signed-job.r03`
- `job_id`: opaque identifier
- `worker_id`: exact enrolled worker ID
- `job_type`: `inventory` or `compatibility_diagnostics`
- `parameters`: empty object or null in R03
- `expires_at_utc`: timezone-aware ISO-8601 timestamp in the future
- `nonce`: 16-128 safe characters
- `signature_hmac_sha256`: 64-character lowercase hexadecimal HMAC

R03 does not execute even an allowlisted job. It only verifies the envelope. The nonce must be tracked by a future coordinator to prevent replay; local validation alone cannot provide global replay protection.

## Security boundaries

- No network client, listener, inbound port, or coordinator is implemented.
- No arbitrary shell, Python, PowerShell, or user-supplied executable command.
- No project asset reads or writes.
- No Git operations or pushes.
- No driver, SDK, firmware, BIOS, clock, voltage, fan, or power changes.
- No credential output; HMAC secret is read from the process environment only.
- Registration request is marked pending and must not be treated as trusted enrollment.
- Host fingerprint is pseudonymous and not a cryptographic hardware attestation.

## R03 acceptance criteria

1. Local registration request is generated with restrictive permissions where supported.
2. Invalid worker IDs are rejected.
3. Job HMAC, schema, target worker, allowlisted type, empty parameters, expiry, and nonce format are checked.
4. Invalid or expired manifests fail closed.
5. No job is executed, even after successful validation.
6. No network, Git, asset, or system configuration mutation occurs.

## Future coordinator requirements

Before enabling remote transport or execution, a separately reviewed service must provide:

- TLS with certificate validation.
- Per-worker credentials and rotation/revocation.
- Explicit operator approval for enrollment.
- Server-side nonce/replay tracking and short job expiry.
- Signed, schema-versioned, allowlisted job manifests.
- Isolated process/container execution with CPU, memory, GPU-time and filesystem limits.
- Read-only project checkout by default; separate write staging area for approved output.
- Audit logs that redact secrets.
- A kill switch and worker revocation path.

HMAC is suitable for a controlled shared-secret prototype but does not provide asymmetric signing or hardware attestation. A production coordinator should use per-worker identity and asymmetric signatures (for example Ed25519), with secret provisioning and rotation designed separately.

## Next releases

- **R04:** isolated Blender benchmark harness, initially local/manual and read-only.
- **R05:** Godot performance benchmark harness.
- **R06:** GPU Control Center UI.
- A later transport release may connect workers to a coordinator only after its threat model, authentication, enrollment, and approval controls are reviewed.

R03 does not authorize project asset edits, protected-branch merges, deployment, or machine provisioning.
