# SHG GPU Infrastructure R03 — Local GPU Node Architecture

**Status:** Architecture baseline / implementation planning  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Development branch:** `shg/world-character-boss-ecosystem-r01`  
**Supersedes:** No prior baseline; R01 and R02 remain intact  
**Cost target:** $0 additional spending  
**Execution model:** User-owned physical GPU machine + restricted self-hosted GitHub Actions runner  
**Hosting model:** No separately deployed web server or rented GPU host

## 1. Objective

Provide SHG with a real GPU execution node without renting a web host or cloud GPU. GitHub remains the source of truth and job-control plane. A machine physically controlled by the project owner supplies the GPU and executes approved workloads.

This document defines the architecture. It does not claim that a GPU machine, GPU driver, self-hosted runner, or live GPU connection currently exists.

## 2. Target architecture

```text
iPhone
  | GitHub Actions UI / run summary
  v
GitHub repository and Actions control plane
  | authenticated job dispatch
  v
Owner-controlled machine (must be powered on)
  | self-hosted runner with dedicated label: shg-gpu
  v
Local job supervisor
  | allowlisted task IDs only
  +--> GPU capability and driver validation
  +--> Blender batch/render workloads
  +--> approved SHG asset processing
  +--> future Godot headless validation
  |
  v
Staged outputs + logs + SHA-256 manifest
  |
  v
Review gate -> explicit owner approval -> feature-branch artifact update
```

The GitHub-hosted runner remains useful for lightweight repository checks. It is not the GPU. The self-hosted runner executes on the owner-controlled machine and can access only hardware actually installed and exposed by that machine.

## 3. Hardware boundary

A physical GPU requires a compatible host computer, GPU device, power/cooling, operating-system support, and vendor driver/runtime. A software worker cannot create GPU hardware.

Initial target should be one GPU in one machine. Multi-device aggregation is deferred until a single-node workload is proven. Combining several unrelated free compute services does not create one coherent GPU and introduces incompatible runtimes, networking, data-transfer costs, and security boundaries.

The project must not assume that an iPhone can act as an eGPU host. iPhone remains the control and monitoring client.

## 4. Worker trust and security model

The self-hosted runner is a privileged execution environment. It must not execute arbitrary commands supplied by workflow inputs, issue comments, pull-request code, external URLs, or downloaded scripts.

Required controls before enabling GPU jobs:

1. Use a dedicated OS account and dedicated machine or isolated environment; do not run the runner as an administrator/root account.
2. Register only the `shg-gpu` runner label; do not use broad `self-hosted` targeting without the dedicated label.
3. Accept only explicitly allowlisted task identifiers. No free-form shell, Python, URL, path, or command inputs.
4. Permit dispatch only from the approved SHG feature branch and trusted repository maintainers. Never execute fork pull-request code on this runner.
5. Use least-privilege GitHub permissions. Checkout must use `persist-credentials: false`; no write token or PAT is required for compute.
6. Treat repository content and job artifacts as untrusted inputs. Validate file types, sizes, archive paths, and checksums before processing.
7. Write outputs to a staging directory outside the source tree. Do not overwrite approved source assets in place.
8. Produce logs, tool versions, hardware inventory, input hashes, output hashes, and exit status.
9. Apply CPU/GPU memory, disk, process-time, and job-time limits. Terminate child processes on cancellation.
10. Keep runner registration tokens and any future credentials out of Git, logs, artifacts, notebooks, and chat.
11. Provide a documented disable/unregister procedure and verify teardown after tests.
12. Complete remediation and validation of the R07.1 security findings before adapting or enabling the previous GPU connector.

## 5. Job lifecycle

1. Owner dispatches a named task from the GitHub Actions interface on the approved feature branch.
2. GitHub routes the job to the online `shg-gpu` runner.
3. Runner verifies branch, event, task allowlist, working directory, and available resources.
4. Supervisor validates input manifests and copies inputs to a clean staging directory.
5. GPU workload executes with bounded resources and no repository write credentials.
6. Supervisor records logs, hardware/runtime metadata, input and output SHA-256 hashes, and result.
7. Outputs are staged as artifacts for review. A compute success is not approval to modify source assets.
8. Only after explicit approval may reviewed outputs be added to the isolated feature branch using a separate, least-privilege write operation.

## 6. Implementation phases and acceptance criteria

### R03-A — Hardware discovery (not yet performed)
- Identify the actual host machine and operating system.
- Identify GPU vendor, exact model, VRAM, driver, and supported compute runtime.
- Confirm power, cooling, disk capacity, and network availability.
- Acceptance: hardware inventory captured from the real machine; no inferred or simulated GPU.

### R03-B — Runner isolation (not yet implemented)
- Create a dedicated runner account and restricted workspace.
- Register a runner with the `shg-gpu` label.
- Verify only trusted feature-branch tasks can reach it.
- Acceptance: test job reports runner identity and hardware without receiving write credentials.

### R03-C — GPU smoke test (not yet implemented)
- Run vendor-supported device discovery and a small deterministic compute test.
- Record driver/runtime versions and result hashes.
- Acceptance: actual GPU utilization is observed during the test; CPU fallback does not count as GPU success.

### R03-D — SHG workload adapters (not yet implemented)
- Add allowlisted Blender and approved asset-processing task adapters.
- Add Godot headless validation only where supported by the installed environment.
- Acceptance: deterministic input/output manifest, logs, clean cancellation, and no mutation of approved source assets.

### R03-E — Mobile control and review (partially provided by R02)
- Use GitHub Actions run summaries and artifacts as the iPhone dashboard.
- Acceptance: owner can dispatch, monitor, inspect logs, and review staged outputs from iPhone.
- A custom hosted dashboard is explicitly out of scope.

## 7. Cost and operational constraints

- No paid cloud GPU, VPS, web hosting, or subscription is assumed.
- GitHub Actions usage is subject to the repository/account plan limits and applicable runner rules.
- A locally owned GPU machine still consumes electricity and must remain online during jobs.
- If no compatible GPU computer is available, GPU execution remains blocked; the workflow must report that honestly rather than silently substituting CPU execution.

## 8. Governance and protected baselines

- Work remains on `shg/world-character-boss-ecosystem-r01`.
- Do not modify `main`, merge, deploy, publish, or spend.
- Preserve R01–R06 and all approved assets unchanged.
- No external GPU connector is enabled by this architecture document.
- No secrets or runner registration tokens are committed.
- Separate explicit approval remains required before any protected-baseline change, merge, deployment, publication, or paid resource.

## 9. Current verified state

- R01 GitHub-hosted worker exists and its repository-sanity run passed.
- R02 Blender validation and GPU capability-probe task definitions exist.
- R02 push-triggered repository-sanity run `50581244801` completed successfully; Blender and GPU steps were skipped.
- No physical GPU node or self-hosted runner has been verified.
- R07.1 security findings remain a blocker to reusing the previous GPU connector.

**Current status: ARCHITECTURE DOCUMENTED — PHYSICAL GPU EXECUTION NOT YET AVAILABLE.**
