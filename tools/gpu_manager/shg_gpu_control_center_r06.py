#!/usr/bin/env python3
"""Build a local, self-contained SHG GPU Control Center R06 dashboard.

This is a read-only report viewer. It reads only JSON files explicitly supplied
by the operator and writes one HTML file to the selected output path. It does
not probe hardware, start workers, execute jobs, contact a network, or modify
source reports or game assets.
"""
from __future__ import annotations

import argparse
import html
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def load_report(label: str, raw_path: str | None) -> dict[str, Any] | None:
    if not raw_path:
        return None
    path = Path(raw_path).expanduser().resolve()
    if not path.is_file():
        raise SystemExit(f"{label} report not found: {path}")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise SystemExit(f"{label} report is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise SystemExit(f"{label} report root must be a JSON object")
    return {"source_name": path.name, "source_path": str(path), "data": data}


def find_values(obj: Any, wanted: set[str], found: dict[str, Any] | None = None) -> dict[str, Any]:
    if found is None:
        found = {}
    if isinstance(obj, dict):
        for key, value in obj.items():
            normalized = str(key).lower()
            if normalized in wanted and not isinstance(value, (dict, list)):
                found.setdefault(normalized, value)
            find_values(value, wanted, found)
    elif isinstance(obj, list):
        for item in obj:
            find_values(item, wanted, found)
    return found


def status_for(report: dict[str, Any] | None) -> tuple[str, str]:
    if not report:
        return "NOT PROVIDED", "No report supplied"
    data = report["data"]
    status = str(data.get("status", "")).upper()
    if status in {"PASS", "SUCCESS", "OK"}:
        return "PASS", "Report declares successful validation"
    if status in {"FAIL", "FAILED", "ERROR"}:
        return "FAIL", "Report declares a failure"
    if "render_results" in data:
        results = data.get("render_results", [])
        passed = [r for r in results if isinstance(r, dict) and r.get("status") == "PASS"]
        gpu_passed = [r for r in passed if r.get("device") == "GPU"]
        if gpu_passed:
            return "GPU PASS", f"{len(gpu_passed)} GPU backend render(s) passed"
        if passed:
            return "CPU ONLY", "CPU render passed; no GPU render passed"
        return "FAIL", "No successful render recorded"
    return "REVIEW", "Inspect report details and runtime evidence"


def render_report_card(title: str, report: dict[str, Any] | None) -> str:
    status, explanation = status_for(report)
    css_class = "pass" if status in {"PASS", "GPU PASS"} else "fail" if status == "FAIL" else "neutral"
    if not report:
        details = "<p>No evidence file supplied.</p>"
        source = ""
    else:
        data = report["data"]
        summary = find_values(data, {
            "gpu_name", "name", "vendor", "driver_version", "driver",
            "blender_version", "godot_version", "average_frame_ms",
            "average_fps_from_frame_time", "elapsed_seconds", "device_count",
            "cuda_available", "hip_available", "platform", "os_name",
        })
        safe_summary = "".join(
            f"<li><span>{html.escape(k.replace('_', ' ').title())}</span><strong>{html.escape(str(v))}</strong></li>"
            for k, v in list(summary.items())[:12]
        ) or "<li>See full JSON evidence below.</li>"
        details = f"<ul class='metrics'>{safe_summary}</ul>"
        source = f"<p class='source'>Source: {html.escape(report['source_name'])}</p>"
    raw = json.dumps(report["data"], indent=2, ensure_ascii=False) if report else ""
    raw_block = f"<details><summary>View complete JSON evidence</summary><pre>{html.escape(raw)}</pre></details>" if report else ""
    return f"""
    <section class="card">
      <div class="card-head"><h2>{html.escape(title)}</h2><span class="status {css_class}">{html.escape(status)}</span></div>
      <p class="explanation">{html.escape(explanation)}</p>
      {source}
      {details}
      {raw_block}
    </section>"""


def build_html(reports: dict[str, dict[str, Any] | None]) -> str:
    cards = "".join(render_report_card(label, report) for label, report in reports.items())
    provided = sum(report is not None for report in reports.values())
    generated = datetime.now(timezone.utc).isoformat()
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="dark light">
<title>SHG GPU Control Center R06</title>
<style>
:root{{--bg:#0b1424;--panel:#14233a;--panel2:#192b45;--text:#eef3fb;--muted:#aab8ca;--gold:#d5b56b;--line:#2a405d;--green:#70d6a1;--red:#ff8585}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
main{{max-width:1100px;margin:auto;padding:28px 18px 60px}}header{{padding:22px 0 26px;border-bottom:1px solid var(--line)}}
.eyebrow{{color:var(--gold);font-weight:700;letter-spacing:.13em;text-transform:uppercase;font-size:12px}}
h1{{font-size:clamp(27px,5vw,42px);line-height:1.12;margin:8px 0}}.subtitle{{color:var(--muted);max-width:760px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,440px),1fr));gap:16px;margin-top:22px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:16px;padding:18px;min-width:0}}
.card-head{{display:flex;align-items:center;justify-content:space-between;gap:12px}}h2{{font-size:18px;margin:0}}
.status{{font-size:11px;font-weight:800;letter-spacing:.06em;padding:5px 9px;border-radius:999px;border:1px solid var(--line);white-space:nowrap}}
.status.pass{{color:var(--green);border-color:#39775a}}.status.fail{{color:var(--red);border-color:#8c4545}}.status.neutral{{color:var(--gold)}}
.explanation,.source{{color:var(--muted);font-size:13px}}.metrics{{list-style:none;padding:0;margin:12px 0 0}}
.metrics li{{display:flex;justify-content:space-between;gap:14px;padding:7px 0;border-bottom:1px solid var(--line);font-size:13px}}
.metrics span{{color:var(--muted)}}.metrics strong{{text-align:right;overflow-wrap:anywhere}}
details{{margin-top:14px;border-top:1px solid var(--line);padding-top:12px}}summary{{cursor:pointer;color:var(--gold);font-weight:650}}
pre{{white-space:pre-wrap;overflow-wrap:anywhere;max-height:420px;overflow:auto;background:#08101d;padding:12px;border-radius:9px;font-size:11px}}
.notice{{margin-top:20px;padding:16px;border:1px solid var(--line);border-radius:14px;color:var(--muted);background:var(--panel2)}}
footer{{margin-top:24px;color:var(--muted);font-size:12px}}code{{color:var(--gold)}}
</style>
</head>
<body><main>
<header><div class="eyebrow">THE SEVEN HELLGATES · GPU INFRASTRUCTURE</div>
<h1>GPU Control Center</h1>
<p class="subtitle">NVIDIA + AMD evidence dashboard. Review hardware discovery, compatibility, Blender rendering, and Godot performance from locally supplied JSON reports.</p>
</header>
<div class="grid">{cards}</div>
<div class="notice"><strong>Safety boundary</strong><br>
This dashboard is a static, local report viewer. It does not connect to physical workers, execute jobs, change GPU settings, install drivers, access the network, or modify SHG assets. A missing report is not evidence that a device is absent. A hardware inventory result alone does not prove an application can use the GPU.</div>
<footer>Generated {html.escape(generated)} · {provided}/{len(reports)} report categories supplied · SHG R06</footer>
</main></body></html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", help="R01/R02 hardware inventory JSON")
    parser.add_argument("--compatibility", help="R02 compatibility diagnostics JSON")
    parser.add_argument("--blender", help="R04 Blender benchmark JSON")
    parser.add_argument("--godot", help="R05 Godot benchmark JSON")
    parser.add_argument("--output", default="./SHG_GPU_CONTROL_CENTER_R06.html")
    args = parser.parse_args()

    reports = {
        "Hardware inventory": load_report("Inventory", args.inventory),
        "Compatibility diagnostics": load_report("Compatibility", args.compatibility),
        "Blender GPU benchmark": load_report("Blender", args.blender),
        "Godot performance benchmark": load_report("Godot", args.godot),
    }
    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(build_html(reports), encoding="utf-8")
    print(f"DASHBOARD_PATH={output}")
    print(f"REPORTS_SUPPLIED={sum(v is not None for v in reports.values())}/4")
    print("MODE=LOCAL_STATIC_READ_ONLY")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
