#!/usr/bin/env python3
"""Launch an isolated SHG Godot performance benchmark project.

The harness creates a temporary synthetic project and never opens or modifies an
existing SHG game project. Headless mode is the safe default and measures engine,
CPU, and physics performance; it does NOT measure real GPU rendering throughput.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_godot(explicit: str | None) -> str:
    if explicit:
        candidate = shutil.which(explicit) or explicit
        if not Path(candidate).exists() and shutil.which(candidate) is None:
            raise SystemExit(f"Godot executable not found: {explicit}")
        return candidate
    for name in ("godot", "godot4", "Godot"):
        found = shutil.which(name)
        if found:
            return found
    raise SystemExit("Godot 4 executable not found. Pass --godot /path/to/godot.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--godot", help="Godot 4 executable path")
    parser.add_argument("--output-dir", default="./shg_godot_benchmark_r05")
    parser.add_argument("--frames", type=int, default=300)
    parser.add_argument("--warmup-frames", type=int, default=60)
    parser.add_argument("--timeout", type=int, default=180)
    parser.add_argument("--windowed", action="store_true", help="Run with a display; headless is default")
    args = parser.parse_args()

    if not 120 <= args.frames <= 10000:
        raise SystemExit("--frames must be between 120 and 10000")
    if not 0 <= args.warmup_frames < args.frames:
        raise SystemExit("--warmup-frames must be less than --frames")
    if not 30 <= args.timeout <= 1800:
        raise SystemExit("--timeout must be between 30 and 1800 seconds")

    godot = find_godot(args.godot)
    version_run = subprocess.run([godot, "--version"], capture_output=True, text=True, timeout=15)
    version_text = (version_run.stdout or version_run.stderr).strip()
    if version_run.returncode != 0 or not version_text.startswith("4."):
        raise SystemExit(f"Godot 4 required; detected: {version_text or 'unknown'}")

    source_dir = Path(__file__).resolve().parent / "godot_benchmark_r05"
    for required in ("project.godot", "main.tscn", "benchmark.gd"):
        if not (source_dir / required).is_file():
            raise SystemExit(f"Benchmark template missing: {source_dir / required}")

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "SHG_GODOT_PERFORMANCE_BENCHMARK_R05.json"

    with tempfile.TemporaryDirectory(prefix="shg_godot_r05_") as tmp:
        project_dir = Path(tmp) / "synthetic_project"
        shutil.copytree(source_dir, project_dir)
        env = os.environ.copy()
        env["SHG_GODOT_BENCHMARK_REPORT"] = str(report_path)
        env["SHG_GODOT_BENCHMARK_FRAMES"] = str(args.frames)
        env["SHG_GODOT_BENCHMARK_WARMUP"] = str(args.warmup_frames)

        command = [godot, "--path", str(project_dir)]
        if not args.windowed:
            command.append("--headless")
        command.extend(["--log-file", str(output_dir / "godot_runtime.log")])

        try:
            completed = subprocess.run(
                command,
                env=env,
                capture_output=True,
                text=True,
                timeout=args.timeout,
            )
        except subprocess.TimeoutExpired as exc:
            print("BENCHMARK_TIMEOUT: Godot exceeded the configured timeout.")
            if exc.stdout:
                print(exc.stdout[-4000:])
            if exc.stderr:
                print(exc.stderr[-4000:])
            return 3

        if completed.stdout:
            print(completed.stdout[-8000:])
        if completed.stderr:
            print(completed.stderr[-8000:])

    if not report_path.is_file():
        print(f"BENCHMARK_FAILED: no report created; Godot exit={completed.returncode}")
        return 2

    report = json.loads(report_path.read_text(encoding="utf-8"))
    report["launcher"] = {
        "godot_executable": godot,
        "godot_version": version_text,
        "headless": not args.windowed,
        "godot_exit_code": completed.returncode,
        "timeout_seconds": args.timeout,
    }
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"REPORT_PATH={report_path}")
    if completed.returncode != 0 or report.get("status") != "PASS":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
