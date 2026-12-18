# SHG R0.7 — Source Reconciliation & Initial Audit

Date: 2026-12-18
Repository: `AHill026/THE-SEVEN-HELLGATES`
Target: `shg/rebuild-upgrade-r07`
Mode: read-only audit of the supplied review archive and GitHub metadata.
Production deployment / merge to main: NOT AUTHORIZED.

## 1. Source lineage

The repository development branch contains `SHG-MOBILE-001-R0.6.zip`, described by its import note as a Godot 4.3 prototype. Its existing validation workflow pins the archive SHA-256 to `cbf78e5a9bc520d837af5b5d6f8cb9f475d0aacb70d2fbb7a22c8083e0886686`.

The supplied review archive `seven-hellgates-isolated-review-dec-17-2026-11-22-57-pm.zip` is a 539-entry React 19 / TypeScript / Three.js / Vite / Express project. SHA-256: `5a68b8fc9e58c20bf4ad1aece0d08f659922c4807f73d359c26c033e71cb2d76`. It contains 220 `src/` files and substantial game systems, platform UI, Azrael implementation, Limbo prototypes, QA evidence, and architecture documents.

These are materially different runtime stacks. The React/Three.js archive is not a drop-in replacement for the R0.6 Godot package. R0.7 preserves the Godot package and treats the web archive as a separately versioned source candidate until file-level reconciliation is complete. Do not overwrite the Godot package or combine both runtime stacks in the root project without an explicit migration design.

## 2. Azrael hash reconciliation

Recorded remediated hashes in the archive's PBR evidence:
- `MaterialFactory.ts`: `48cfbf39c7d51fbe69717f84eb6c5d00623e4d891ff7a00cabad3de52c448c4b`
- `AzraelModel.ts`: `0ac023f5bc7f7af24c0a777b99631e586da9c013aba7467a30ab0625ddeb1ab0`
- `ProceduralAzraelRig.ts`: `5c3e5c62301423e69f68a8859f1cd02cde8c4e0d9c8055b13646d46f9cc0a486`

Current source hashes in the supplied archive:
- `src/game/vfx/MaterialFactory.ts`: exact match to recorded remediated hash.
- `src/azrael/ProceduralAzraelRig.ts`: exact match to recorded remediated hash.
- `src/game/entities/AzraelModel.ts`: `2921dbde89756feba294f5ae12862ae2317567a57b4400cb32ba553f97cee80b`, which does not match recorded remediated hash.

The archive also contains a separate recorded remediated AzraelModel candidate at `.aistudio/artifacts/.../remediated/AzraelModel.ts`, hash `0ac023...`. The current live source path is 905 bytes longer and differs. This is a reconciliation conflict, not proof of corruption. No Azrael source was changed. Resolve against the accepted R0.2 source and canonical GitHub history before selecting a baseline.

## 3. 3D asset inventory

The supplied archive contains 135 PNG, 26 JPG, 10 WEBP, and one WASM decoder. It contains zero files with GLB, GLTF, BLEND, FBX, OBJ, USD, or USDZ extensions. Therefore this archive does not contain a packaged 3D model source/export in those formats. It does not prove no model exists in another branch, repository, drive, or external asset source.

Limbo's four 4K WEBP environment images are visual references, not production 3D geometry. The GLB gap remains open. Do not fabricate exports or claim cinematic readiness without validated geometry, materials, skeleton, animations, and provenance/licensing.

## 4. Static security observations

Inspection of supplied `server.ts`:
- No visible authentication/authorization guard on `/api/voice/synthesize`.
- No visible rate limiter or concurrency cap.
- Caller-supplied voice IDs are format-checked but no configured voice allowlist was found.
- Caller-supplied model IDs are accepted; a default model constant is not an allowlist.
- No explicit private/no-store cache-control policy was found.
- Provider key is read server-side from `ELEVENLABS_API_KEY`; no key value was found in the archive.
- JSON body limit is 64 KB and voice text limit is 900 characters.

These are static observations, not exploit tests. Before public exposure, add product-appropriate authorization, rate/concurrency/usage limits, strict voice/model allowlists, request schema validation, privacy-safe cache keys and headers, and regression tests. Do not use a hard-coded shared password or expose the provider key to clients.

The archive `.gitignore` lacks common Node secret/build/cache rules including `.env`, `.env.*`, `node_modules/`, `dist/`, and `.cache/`. Add safe ignore rules before source import; keep `.env.example` placeholder-only.

## 5. Evidence limitations

The archive contains reports claiming 7/7 platform storage tests, TypeScript lint, Vite production build, desktop/mobile-emulated browser QA, and 22 screenshots. Those remain historical evidence and were not independently re-executed in this audit. The archive itself says physical iPhone Safari validation is pending.

The Limbo Revision 5 readiness report says production execution authorization was not granted. Architecture review, concrete adapters, test execution, storyboard, Hollow King staging, and GLB deliverables remain unresolved. This R0.7 work does not bypass those gates.

## 6. Required sequence

1. Extract and inventory R0.6 scenes, scripts, resources, and project settings.
2. Reconcile the web archive to its exact canonical GitHub commit.
3. Resolve the AzraelModel hash conflict using provenance and canonical history.
4. Define whether web code is a supported parallel prototype or future runtime.
5. Build a verified GLB/Blender pipeline and asset manifest before Limbo integration.
6. Remediate the actual maintained backend after confirming its source lineage.
7. Execute reproducible tests, then physical iPhone acceptance.

## 7. Disposition

- `main`: untouched by this audit.
- R0.6 package: preserved.
- Azrael sources: untouched.
- Production Limbo integration: still gated.
- GLB source/export: absent from supplied archive.
- Security: remediation required before public exposure.
- Independent build/test status: not executed in this audit.
