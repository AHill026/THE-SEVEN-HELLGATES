# SHG Realistic Realm Presentation — R01

**Branch:** `shg/realistic-realm-renderer-r01-20261226`  
**Base:** `main` at `e8558fa6e2052c0ca5a65b02ecb31d040d20d065`  
**Status:** Initial isolated implementation; runtime validation NOT TESTED.

## Scope

This feature adds a presentation-only Three.js adapter for the eight established environment identities: seven realms plus hidden Lust. It does not replace gameplay systems, realm geometry, existing scenes, approved Blender files, GLB files, or protected checkpoints.

## Implemented in R01

- Realm-specific lighting, fog, palette, and atmospheric profiles.
- ACES filmic renderer configuration and sRGB color handling with compatibility paths for older Three.js.
- PBR material factory supporting albedo, normal, roughness, metallic, AO, and emissive maps.
- Explicit GLB loading through a caller-provided GLTFLoader and asset manifest.
- Mesh shadow flags and restrained material handling for imported models.
- Desktop/mobile quality presets and deterministic ambient dust.
- Disposable environment wrapper that restores the prior scene background and fog.

## Integration contract

The module receives the project's existing `THREE` namespace and scene. It does not import or pin a second Three.js version. The caller supplies a GLTFLoader compatible with the exact Three.js version used by the host runtime.

Example:

```js
import { createRealmEnvironment, configureCinematicRenderer } from "./src/realm-environments.js";

const quality = configureCinematicRenderer(THREE, renderer, isMobile ? "mobile" : "desktop");
const presentation = createRealmEnvironment({
  THREE,
  scene,
  realmId: "greed",
  quality: isMobile ? "mobile" : "desktop",
  gltfLoader: new GLTFLoader(),
  assets: {
    // Add only reviewed, versioned GLB URLs. No placeholder paths are assumed.
    // gildedCathedral: "/assets/glb/greed/cathedral.glb"
  }
});

await presentation.assetsReady;
// In the existing render/update loop: presentation.update(deltaSeconds, clock.elapsedTime);
// On realm unload: presentation.dispose();
```

## Realm art direction

| ID | Established identity | Presentation direction |
|---|---|---|
| limbo | Hollow King | Moonlit deadlands, cold stone, spectral distance |
| gluttony | Abaddon / The Endless Maw | Organic corruption, deep crimson, wet dark stone; preserve existing tentacle assets |
| greed | Gilded Tyrant / The Gilded Dominion | Tarnished gold, blackened bronze, aged limestone, molten amber |
| wrath | Red Calamity | Scorched basalt, volcanic red bounce, ash haze |
| heresy | Saint of Ash | Ashen stone, pale ritual light, violet-grey shadow |
| violence | Butcher of Ruin / The Last Supper | Butcher-industrial stone and iron, restrained blood-red accents |
| sovereign | White-Eyed God | Vast pale architecture, cold celestial fill, deep scale |
| lust | Hidden side realm | Gothic kingdom, royal paradise, ancient ruins, blood-red moon palette |

The Unmade is intentionally not described or visualized by this system.

## Asset requirements

GLB assets must be reviewed and versioned before they are added to the manifest. Prefer meshes with authored UVs, consistent real-world scale, sensible pivots, LODs where needed, and PBR textures. Texture maps should be correctly color-managed: albedo/emissive in sRGB; normal/roughness/metalness/AO in linear space. Use compressed textures and mobile-appropriate texture sizes for release builds.

No GLB models or texture maps are fabricated by this module. Lighting and atmosphere do not convert proxy geometry into final art.

## Performance and quality

- Mobile preset caps pixel ratio at 1.5 and ambient points at 120.
- Desktop preset caps pixel ratio at 2 and ambient points at 420.
- Shadow map defaults to 1024 mobile / 2048 desktop; tune per scene and device.
- The host application remains responsible for renderer creation, post-processing, environment maps/IBL, exposure QA, and frame-time profiling.
- Do not enable every light to cast shadows in a production scene without profiling; use a small number of shadow-casting key lights.

## Preservation / integration rules

- Do not modify root legacy scripts or any existing realm environment source as part of this adapter.
- Do not replace existing Limbo, Gluttony, or Greed assets.
- Do not write to protected checkpoints or Blender source files.
- No main-branch writes, merge, deployment, paid assets, or external GPU allocation.
- Visual and runtime acceptance remains pending until the adapter is integrated and tested in the authoritative game runtime.
