# SHG Apple Cloud Integration R04 — iPhone-First Cloud Workflow

**Status:** Architecture proposal / not activated  
**Repository:** `AHill026/THE-SEVEN-HELLGATES`  
**Development branch:** `shg/world-character-boss-ecosystem-r01`  
**Predecessor:** SHG GPU Infrastructure R03  
**Cost target:** $0 additional spending  
**Control plane:** GitHub Actions  
**Primary operator device:** iPhone  
**Apple services posture:** Optional storage/synchronization and future Apple-platform CI; not a GPU compute dependency

## 1. Objective

Evaluate Apple's cloud ecosystem as a way to improve the SHG iPhone-first development workflow while the project owner has no Windows or Linux computer available.

R04 must distinguish storage, application data services, CI build/test services, and actual GPU execution. No Apple service is to be described as a physical GPU or general-purpose GPU worker unless Apple explicitly provides that capability and it is verified in a real test.

This document is an architecture proposal. It does not configure Apple services, connect accounts, create credentials, activate subscriptions, or claim any cloud compute is available.

## 2. Verified capability assessment

### 2.1 iCloud Drive / iCloud Documents

**Role:** User-accessible file storage and synchronization across Apple devices.

Potential SHG uses:
- Keep owner-accessible copies of reviewed ZIPs, screenshots, documents, and approved handoff packages.
- Make selected project documents available from the iPhone Files app.
- Provide a manual recovery/transfer path for owner-reviewed artifacts.

Limits:
- iCloud Drive is not a GPU runtime, shell host, CI runner, or Blender render service.
- Do not assume a generic GitHub Actions runner can write to iCloud Drive through an official unattended upload API.
- Do not make iCloud Drive the authoritative source of truth; GitHub remains authoritative.
- Do not sync secrets, runner registration tokens, private keys, or unreviewed generated files.

### 2.2 CloudKit

**Role:** Structured application data and synchronization between an app and iCloud containers.

Potential SHG uses in a later dashboard application:
- Store job metadata, status summaries, user preferences, and review decisions.
- Synchronize dashboard state across Apple devices.
- Keep metadata separate from large binary artifacts.

Limits:
- CloudKit is a data service, not a general-purpose compute host or GPU.
- It requires application integration, container configuration, authentication, schema design, and security rules.
- Do not store GitHub credentials or runner secrets in CloudKit.
- Large binary build artifacts remain in GitHub Actions artifacts or another explicitly approved artifact store unless a tested design justifies otherwise.
- No CloudKit container is configured by this document.

### 2.3 Xcode Cloud

**Role:** Apple-oriented CI/CD for building and testing Apple-platform apps.

Verified requirements and constraints:
- Apple's current getting-started guidance requires Xcode 15.0 or later and Apple Developer Program membership to configure an Xcode Cloud workflow.
- Apple Developer Program membership is a paid annual membership; therefore the included Xcode Cloud compute hours are not a $0 option for this project unless the project owner already has an eligible active membership.
- The membership includes 25 Xcode Cloud compute hours per month; additional compute subscriptions are paid.
- Workflow setup is initiated through Xcode. App Store Connect provides web-based monitoring and some workflow management after setup.
- Xcode Cloud is designed for Apple app build/test/delivery workflows. It is not documented as a general-purpose arbitrary Linux shell, Blender GPU renderer, CUDA/ROCm worker, or replacement for the SHG GPU node.

Decision:
- **Do not make Xcode Cloud an R04 dependency.**
- Revisit only if an eligible Apple Developer Program membership and access to a Mac for initial setup already exist, or are separately approved.
- Any future Xcode Cloud use is limited to a verified Apple-platform build/test task.

## 3. R04 target architecture

```text
iPhone (owner control and review)
   |
   +--> GitHub repository / Actions (authoritative source + job control)
   |       |
   |       +--> GitHub-hosted ephemeral worker
   |       |       +--> repository checks
   |       |       +--> Godot headless validation where supported
   |       |       +--> bounded Blender CPU validation where supported
   |       |
   |       +--> Future owner-controlled physical GPU runner
   |               +--> actual GPU discovery and deterministic GPU smoke test
   |               +--> approved Blender / asset workloads
   |
   +--> Optional iCloud Drive
   |       +--> owner-reviewed handoff copies and reference documents
   |
   +--> Future SHG dashboard app (not implemented)
           +--> CloudKit job metadata / preferences / review state
           +--> GitHub remains authoritative for code and CI evidence

Optional future lane:
Xcode Cloud --> Apple-platform app build/test only
(not a general GPU worker)
```

## 4. Recommended service boundaries

| Component | R04 responsibility | Must not be used for |
|---|---|---|
| GitHub repository | Source of truth, branches, reviewed source assets | Secret storage or unreviewed output promotion |
| GitHub Actions | Job dispatch, logs, summaries, bounded ephemeral tasks | Claiming GPU availability when runner has none |
| iCloud Drive | Optional owner-facing file sync and manual handoff | CI compute, remote shell, GPU rendering |
| CloudKit | Future dashboard metadata and sync | Code source of truth, credentials, GPU execution |
| Xcode Cloud | Optional Apple-platform build/test lane if prerequisites exist | General-purpose Blender/Godot GPU worker |
| Physical GPU runner | Real GPU workloads when compatible hardware exists | Untrusted pull-request execution or arbitrary commands |

## 5. $0 implementation sequence

### R04-A — Keep current GitHub worker as the active compute path
- Preserve R01 and R02.
- Continue using GitHub-hosted ephemeral workers for tasks they actually support.
- Report hardware capability honestly. CPU-only success is never GPU success.
- Keep the current R07.1 security findings as a blocker to enabling the prior GPU connector.

### R04-B — Define an iPhone-friendly artifact handoff
- Keep source files and authoritative revisions in GitHub.
- Publish reviewed run outputs as GitHub Actions artifacts with manifests and hashes.
- Allow the owner to manually save selected reviewed artifacts to iCloud Drive through the iPhone Files workflow.
- Do not add an unattended iCloud upload integration until an official, secure, tested interface is identified.

### R04-C — Design dashboard metadata contract (design only)
- Define a future job record with: job ID, branch, commit SHA, task ID, requested timestamp, runner class, status, input hashes, output artifact references, log reference, and review state.
- Store no secrets or access tokens in job records.
- CloudKit remains optional; a GitHub Actions summary is the initial mobile dashboard.

### R04-D — Apple-platform CI decision gate
Proceed only if all are true:
1. The owner confirms an active Apple Developer Program membership or explicitly approves its cost.
2. Access to a Mac with Xcode 15 or later is available for initial workflow configuration.
3. A concrete Apple-platform app build/test requirement exists.
4. A test confirms the exact workflow and its usage.
5. No paid Xcode Cloud compute subscription is enabled without separate approval.

### R04-E — Physical GPU remains a separate gate
- A real compatible GPU and host machine are still required for actual GPU acceleration.
- Apple cloud storage and Xcode Cloud do not satisfy this hardware requirement.
- Any rented Mac/cloud host is out of scope under the $0 constraint unless separately approved.
- The future physical GPU worker must follow R03 security controls and R07.1 remediation requirements.

## 6. Security and governance

- Work remains on `shg/world-character-boss-ecosystem-r01`.
- Do not modify `main`, merge, deploy, publish, or spend.
- Preserve R01–R06 and all approved assets unchanged.
- Do not add Apple credentials, GitHub tokens, private keys, or runner registration tokens to the repository.
- Do not create an Apple account, CloudKit container, Xcode Cloud workflow, or subscription on the owner's behalf.
- Do not enable the previous external GPU connector while R07.1 findings remain unresolved.
- Generated artifacts must be staged, hashed, reviewed, and explicitly approved before any source-branch update.
- Any protected-baseline change, merge, deployment, publication, or paid resource still requires separate explicit approval.

## 7. Acceptance criteria

R04 architecture is considered documented when:
- Apple storage, data, CI, and GPU-compute responsibilities are clearly separated.
- GitHub remains authoritative.
- No unsupported claim of free Apple GPU compute is made.
- The $0 route remains usable without Apple Developer Program membership or Mac access.
- The owner can inspect current job status and evidence from iPhone through GitHub Actions.

Implementation is **not** considered complete until a real end-to-end test demonstrates each enabled integration.

## 8. Current status

- R01 GitHub-hosted worker: previously verified for repository sanity.
- R02 remote worker: repository sanity previously passed; Blender/GPU tasks were skipped in that run.
- R03 physical GPU node: architecture documented; no physical GPU node or self-hosted runner verified.
- Apple services: researched only; no Apple integration configured.
- Xcode Cloud: not selected as a dependency because membership and Mac/Xcode setup prerequisites conflict with the current $0/iPhone-only constraint.
- CloudKit: optional future dashboard metadata layer only.
- iCloud Drive: optional manual artifact handoff only.

**R04 STATUS: APPLE-COMPATIBLE ARCHITECTURE DOCUMENTED — NO APPLE SERVICE OR GPU COMPUTE ACTIVATED.**
