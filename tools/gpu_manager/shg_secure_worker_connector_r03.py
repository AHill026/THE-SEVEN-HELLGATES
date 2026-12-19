#!/usr/bin/env python3
"""SHG R03 secure worker enrollment and signed-job validation.

Local-only security foundation. It does not contact a coordinator, execute jobs,
run shell commands, access project assets, or modify Git. Actual transport and
job execution require a separately reviewed coordinator and explicit approval.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import os
import platform
import re
import secrets
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA = "shg.worker-registration.r03"
JOB_SCHEMA = "shg.signed-job.r03"
ALLOWED_JOB_TYPES = {"inventory", "compatibility_diagnostics"}
WORKER_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,63}$")


def canonical_json(value: dict[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def worker_fingerprint() -> str:
    material = "|".join((platform.system(), platform.machine(), platform.node(), socket.gethostname()))
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def registration(worker_id: str) -> dict[str, Any]:
    if not WORKER_ID_RE.fullmatch(worker_id):
        raise ValueError("worker_id must be 3-64 safe characters: letters, digits, dot, underscore, hyphen")
    return {
        "schema": SCHEMA,
        "worker_id": worker_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "host": {
            "platform": platform.system(),
            "architecture": platform.machine(),
            "python": platform.python_version(),
        },
        "worker_fingerprint_sha256": worker_fingerprint(),
        "capabilities_requested": [
            "read_only_hardware_inventory",
            "read_only_compatibility_diagnostics",
        ],
        "permissions": {
            "read_project_assets": False,
            "write_project_assets": False,
            "execute_arbitrary_commands": False,
            "git_write": False,
            "network_coordinator": False,
        },
        "status": "LOCAL_REGISTRATION_REQUEST_NOT_ENROLLED",
    }


def verify_signed_job(job: dict[str, Any], secret: str, expected_worker_id: str) -> dict[str, Any]:
    if not isinstance(job, dict):
        raise ValueError("Job must be a JSON object")
    signature = job.get("signature_hmac_sha256")
    payload = {k: v for k, v in job.items() if k != "signature_hmac_sha256"}
    if not isinstance(signature, str) or not re.fullmatch(r"[0-9a-f]{64}", signature):
        raise ValueError("Missing or malformed HMAC signature")
    expected = hmac.new(secret.encode("utf-8"), canonical_json(payload), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(signature, expected):
        raise ValueError("Signature verification failed")
    if payload.get("schema") != JOB_SCHEMA:
        raise ValueError("Unsupported job schema")
    if payload.get("worker_id") != expected_worker_id:
        raise ValueError("Job targets a different worker")
    job_type = payload.get("job_type")
    if job_type not in ALLOWED_JOB_TYPES:
        raise ValueError("Job type is not allowlisted")
    if payload.get("parameters") not in ({}, None):
        raise ValueError("R03 accepts no job parameters; arbitrary arguments are prohibited")
    expires = payload.get("expires_at_utc")
    if not isinstance(expires, str):
        raise ValueError("Missing expiry")
    try:
        expiry = datetime.fromisoformat(expires.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("Invalid expiry format") from exc
    if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
        raise ValueError("Job is expired or expiry has no timezone")
    nonce = payload.get("nonce")
    if not isinstance(nonce, str) or not re.fullmatch(r"[A-Za-z0-9_-]{16,128}", nonce):
        raise ValueError("Invalid job nonce")
    return {
        "valid": True,
        "job_id": payload.get("job_id"),
        "job_type": job_type,
        "worker_id": expected_worker_id,
        "execution": "NOT_EXECUTED",
        "note": "R03 validates authorization only; it never executes jobs.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker-id", required=True)
    parser.add_argument("--write-registration", help="Write local registration request JSON")
    parser.add_argument("--verify-job", help="Verify a signed job JSON file; no execution occurs")
    args = parser.parse_args()

    result: dict[str, Any]
    if args.verify_job:
        secret = os.environ.get("SHG_WORKER_HMAC_SECRET", "")
        if len(secret) < 32:
            print(json.dumps({"valid": False, "error": "SHG_WORKER_HMAC_SECRET must be at least 32 characters"}, indent=2))
            return 2
        try:
            job = json.loads(Path(args.verify_job).read_text(encoding="utf-8"))
            result = verify_signed_job(job, secret, args.worker_id)
        except Exception as exc:
            result = {"valid": False, "error": str(exc), "execution": "NOT_EXECUTED"}
            print(json.dumps(result, indent=2))
            return 2
    else:
        result = registration(args.worker_id)

    rendered = json.dumps(result, indent=2)
    print(rendered)
    if args.write_registration:
        if args.verify_job:
            raise ValueError("Registration output and job verification cannot be combined")
        path = Path(args.write_registration).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered + "\n", encoding="utf-8")
        try:
            path.chmod(0o600)
        except OSError:
            pass
        print(f"REGISTRATION_REQUEST_PATH={path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
