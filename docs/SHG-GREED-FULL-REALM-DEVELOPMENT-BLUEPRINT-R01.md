# SHG Greed — Full Realm Development Blueprint R01

**Realm:** III — Greed / The Gilded Dominion  
**Status:** DESIGN BLUEPRINT — PROPOSED, NOT IMPLEMENTED OR VISUALLY ACCEPTED  
**Branch:** `work/greed-full-realm-blockout-r01`  
**Budget:** $0  
**Protected parent:** R02.14 / R03.0  
**Blender target:** 4.5.0

## 1. Objective

Expand Greed from its existing Vault Gate, Broken Approach, Silent Threshold, and Gallery of Fallen Kings into a coherent, navigable full-realm environment. Preserve all seven realms and Greed's identity as Realm III, ruled by the Gilded Tyrant.

This blueprint establishes a planning framework for the full realm. It does not authorize overwriting R02.14, replacing existing landmarks, integrating assets, or claiming runtime readiness.

## 2. Preservation and source constraints

- R02.14 remains read-only. Every implementation must begin from a verified copy and save to a new versioned path.
- Preserve the existing Great Vault Gate, Broken Approach, Silent Threshold, Gallery shell, Gallery statue blockouts, and three relic pedestals unless the owner explicitly approves a change.
- Do not generate replacement geometry over existing structures.
- Do not assume the existing scene's complete object inventory or exact bounds from the summary alone. Re-inventory the actual .blend before placement.
- The reconstruction audit records the corrected Northeast Plateau datum as Z=13.0. The staged full-realm script currently uses Z=11.0. Treat the discrepancy as a blocking survey item; do not globally change the datum until actual terrain and landmark bounds are measured.
- The current full-realm blockout script creates a new 950 x 950 foundation slab and new Gate, Approach, and Threshold geometry. Those elements may overlap or intersect existing scene content. Do not execute it on the protected source or a working production scene until it is revised to be non-duplicative.
- The R03 Gallery production plan is Gallery-first. This full-realm blueprint is a broader proposed scope and does not silently supersede that plan.

## 3. Proposed spatial masterplan

The following coordinates are planning anchors from the first-pass blockout, not surveyed or approved final positions. Map center is provisionally (300, 300); proposed footprint is approximately 950 x 950 Blender units.

| District / landmark | Proposed center or corridor | Design purpose | Status |
|---|---:|---|---|
| Great Vault Gate | (300, 110) | Existing principal entrance; monumental black-iron gatehouse | Existing; preserve |
| Broken Approach | (300, 157) | Ruined causeway, retaining walls, fractured paving | Existing; preserve |
| Silent Threshold | (300, 205) | Gothic transition and arrival plaza | Existing; preserve |
| Gallery of Fallen Kings | around (300, 300) | Royal memorial, four statue positions, three relic pedestals | Existing; preserve and develop |
| Grand Vault | (300, 445) | Secondary monumental vault and major exploration destination | Proposed |
| Gilded City | (300, 590) | Dense fortified urban district, royal avenue, alleys, vertical routes | Proposed |
| Citadel of the Gilded Tyrant | (300, 730) | Elevated endgame landmark and ruler's seat | Proposed |
| Outer dominion | Perimeter and distant skyline | Watchtowers, ruined walls, silhouettes, environmental storytelling | Proposed |

### Route spine

The primary readable route is:

**Great Vault Gate → Broken Approach → Silent Threshold → Gallery of Fallen Kings → Grand Vault → Gilded City → Citadel of the Gilded Tyrant.**

The route should not be a single empty corridor. It should branch into optional vaults, ruined side streets, memorial spaces, overlook paths, and hidden chambers, then reconnect with the main progression.

## 4. District design requirements

### A. Great Vault Gate and Broken Approach — preserved arrival

- Retain the existing gate assembly, gatehouse architecture, approach paving, fractures, mineral seams, fog, and lighting work.
- Add only carefully bounded peripheral dressing after a scene survey.
- Maintain a strong visual pull toward the Silent Threshold.
- Do not duplicate the gate, door leaves, gatehouse towers, or causeway.

### B. Silent Threshold — preserved transition

- Retain the existing iron lattice, arch, keystone, nameplate, lights, and camera.
- Treat the plaza as a transition between exposed approach and enclosed memorial architecture.
- Any additional paving or statuary must be placed outside verified existing geometry bounds.

### C. Gallery of Fallen Kings — memorial heart

- Preserve the current shell, four statue blockouts, and all three relic pedestals.
- Develop the four memorial identities as separate creative proposals until owner approval.
- The existing Gothic Statue and Bronze Ray Statue assets are candidates for inspection, not automatically approved replacements.
- Add alcoves, secondary memorials, debris, wall depth, and lighting only after the existing gallery footprint and route clearance are measured.
- Preserve a continuous player route through the central nave.

### D. Grand Vault — secondary exploration anchor

- Design a monumental but legible hall north of the Gallery.
- Include a principal portal, side vaults, layered vertical spaces, guarded reliquaries, and optional treasure routes.
- Use black basalt and aged limestone as dominant surfaces; tarnished gold and amber light are restrained accents.
- Avoid a bright, generic treasure-room aesthetic.

### E. Gilded City — inhabited royal district

- Build a dense urban silhouette around a readable royal avenue.
- Provide connected streets, courtyards, bridges, stairs, balconies, roof routes, and interior thresholds.
- Vary building height and massing; avoid a repeated grid of identical blocks.
- Add environmental storytelling that communicates wealth, extraction, hoarding, decay, and the cost of the Tyrant's rule.
- Reserve clear gameplay spaces for enemy encounters, traversal, and objective navigation.

### F. Citadel of the Gilded Tyrant — skyline and destination

- Make the Citadel visible from multiple districts as the realm's dominant landmark.
- Use an elevated terrace, layered gatehouse, throne hall, crown silhouette, and a deliberate ascent.
- Ensure the route to the Citadel has readable intermediate goals and optional paths.
- Do not design the Gilded Tyrant's final encounter or narrative outcome as canon without owner direction.

### G. Outer dominion — perimeter and environmental storytelling

- Use distant towers, broken defensive walls, ravines, ruined aqueducts, mining scars, and sealed routes to create a larger world impression.
- Perimeter geometry must be reconciled with actual terrain bounds and camera sightlines.
- Avoid a continuous opaque wall that makes the world feel like a small enclosed diorama.

## 5. Art direction

- Gothic royal architecture: monumental arches, buttresses, ribs, fortified towers, memorial stonework, and severe vertical silhouettes.
- Materials: aged limestone, black basalt, blackened bronze, tarnished gold, weathered iron, and selective amber emissive details.
- Atmosphere: oppressive, ancient, magnificent, dangerous, and tragic.
- Lighting: warm amber/gold focal points balanced by dark stone and restrained cool fill. Preserve the established Greed lighting language.
- Avoid oversaturated gold, excessive emissive trim, generic fantasy treasure piles, and repetitive modular silhouettes.

## 6. Gameplay and traversal requirements

Before the realm is considered playable, establish:
- Main-path width and turning clearances.
- Traversal links between all major districts.
- Walkable slopes, stair risers, bridge widths, ledges, and fall boundaries.
- Combat arenas and enemy approach lanes.
- Optional exploration loops and hidden-route entrances.
- Landmark visibility and objective readability.
- Collision/navigation geometry separated from decorative meshes.
- Mobile performance budgets and measurable runtime profiling.

A visual Blender blockout alone does not establish gameplay navigation, collision, encounter design, or mobile performance.

## 7. Required implementation sequence

1. **Source survey:** Open a verified disposable copy of R02.14/R03.0; record exact hashes, collections, object names, world bounds, terrain elevation, cameras, and existing landmark bounds.
2. **Layout reconciliation:** Update the spatial masterplan against measured scene data. Mark protected geometry and no-build volumes.
3. **Non-destructive district blockout:** Add only missing districts and peripheral structures in a dedicated collection. No duplicate Gate, Approach, Threshold, or Gallery.
4. **Route and elevation pass:** Validate continuous routes, stairs, ramps, vertical transitions, and sightlines.
5. **Visual review:** Produce overview, approach, Gallery-to-Grand-Vault, City, and Citadel views. Keep the render device and settings explicit.
6. **Gameplay handoff:** Define collision/navigation and Three.js integration requirements separately from Blender presentation.
7. **Owner review:** Submit evidence and request explicit creative acceptance. Technical checks do not imply creative approval.

## 8. Blocking questions for the source survey

- What is the exact world-space terrain elevation and footprint in the R02.14 scene?
- What are the exact object bounds and collections for the existing Gate, Approach, Threshold, and Gallery?
- Does the current scene already contain any geometry or terrain in the proposed Grand Vault, City, Citadel, and perimeter regions?
- Which route width, player scale, jump/dodge capability, and camera constraints should govern blockout dimensions?
- Which optional districts, vaults, and hidden chambers are approved for Greed's full map?

## 9. Acceptance status

**Completed:** First-pass spatial layout and district brief documented.  
**Verified:** Existing repository production plan and reconstruction audit reviewed; staged blockout script inspected.  
**Unresolved:** Actual scene survey, datum reconciliation, overlap analysis, route dimensions, district approval, Blender execution, renders, gameplay collision, runtime performance, and owner visual acceptance.  
**Next action:** Perform the source-scene survey before revising or executing the full-realm blockout script.

**No changes to R02.14 or main are authorized by this blueprint.**
