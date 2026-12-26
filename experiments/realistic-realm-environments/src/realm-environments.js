/**
 * SHG realistic realm presentation layer (R01).
 * Engine adapter for the repository's existing Three.js runtime.
 *
 * This module deliberately does not own gameplay, traversal, encounters, or save state.
 * GLB assets are loaded only from an explicit manifest supplied by the caller.
 * Procedural helpers are lighting/atmosphere/material support, not final art substitutes.
 */

const REALM_PROFILES = Object.freeze({
  limbo: {
    name: "Limbo", background: 0x090e18, fog: 0x182536, fogDensity: 0.0038,
    hemiSky: 0x9eb8d8, hemiGround: 0x171923, hemi: 0.42,
    key: 0xb8d3ff, keyIntensity: 2.1, keyPosition: [-35, 55, 22],
    fill: 0x526f9b, fillIntensity: 0.65, fillPosition: [28, 16, -35],
    accents: [{ color: 0x83baff, intensity: 38, distance: 38, position: [0, 7, -24] }],
    palette: { stone: 0x505967, metal: 0x333d4d, emissive: 0x294c78 }
  },
  gluttony: {
    name: "Gluttony — The Endless Maw", background: 0x100609, fog: 0x321016, fogDensity: 0.0048,
    hemiSky: 0x8d2830, hemiGround: 0x100709, hemi: 0.38,
    key: 0xffa07a, keyIntensity: 1.7, keyPosition: [-24, 38, 18],
    fill: 0x5d1831, fillIntensity: 0.8, fillPosition: [25, 12, -30],
    accents: [{ color: 0xff321b, intensity: 52, distance: 48, position: [0, 5, -28] }],
    palette: { stone: 0x211417, metal: 0x382126, emissive: 0x681018 }
  },
  greed: {
    name: "Greed — The Gilded Dominion", background: 0x100d09, fog: 0x342719, fogDensity: 0.0025,
    hemiSky: 0xc39a55, hemiGround: 0x17110c, hemi: 0.34,
    key: 0xffd18a, keyIntensity: 2.25, keyPosition: [-40, 65, 28],
    fill: 0x9a5b24, fillIntensity: 0.52, fillPosition: [34, 20, -42],
    accents: [
      { color: 0xff9b28, intensity: 65, distance: 58, position: [18, 8, -55] },
      { color: 0xffd06a, intensity: 24, distance: 34, position: [-24, 12, -34] }
    ],
    palette: { stone: 0x4b4032, metal: 0x5c4524, emissive: 0x8d4b12 }
  },
  wrath: {
    name: "Wrath — The Red Calamity", background: 0x160704, fog: 0x4a160b, fogDensity: 0.0034,
    hemiSky: 0xff6a35, hemiGround: 0x170605, hemi: 0.34,
    key: 0xff7040, keyIntensity: 2.2, keyPosition: [-32, 42, 18],
    fill: 0x7c1d10, fillIntensity: 0.55, fillPosition: [30, 15, -35],
    accents: [{ color: 0xff3b0c, intensity: 58, distance: 52, position: [0, 6, -38] }],
    palette: { stone: 0x39221c, metal: 0x30201c, emissive: 0x9d2109 }
  },
  heresy: {
    name: "Heresy — Saint of Ash", background: 0x100d12, fog: 0x302632, fogDensity: 0.0037,
    hemiSky: 0xb7a0bd, hemiGround: 0x17131a, hemi: 0.4,
    key: 0xd7c4e2, keyIntensity: 1.9, keyPosition: [-28, 48, 20],
    fill: 0x735c80, fillIntensity: 0.58, fillPosition: [26, 14, -30],
    accents: [{ color: 0xb77bca, intensity: 36, distance: 42, position: [0, 9, -32] }],
    palette: { stone: 0x49404a, metal: 0x302b35, emissive: 0x56386b }
  },
  violence: {
    name: "Violence — Butcher of Ruin", background: 0x100806, fog: 0x3b2119, fogDensity: 0.0041,
    hemiSky: 0xb17b5e, hemiGround: 0x170d0a, hemi: 0.36,
    key: 0xe7b18c, keyIntensity: 1.85, keyPosition: [-30, 45, 16],
    fill: 0x6b3022, fillIntensity: 0.6, fillPosition: [28, 13, -34],
    accents: [{ color: 0xc74420, intensity: 44, distance: 44, position: [0, 7, -30] }],
    palette: { stone: 0x40302a, metal: 0x33221d, emissive: 0x6b2014 }
  },
  sovereign: {
    name: "Sovereign — White-Eyed God", background: 0x080b12, fog: 0x202a3c, fogDensity: 0.0018,
    hemiSky: 0xe3e9ff, hemiGround: 0x101521, hemi: 0.52,
    key: 0xe8edff, keyIntensity: 2.8, keyPosition: [-45, 80, 30],
    fill: 0x8295bd, fillIntensity: 0.8, fillPosition: [35, 24, -45],
    accents: [{ color: 0xb9d6ff, intensity: 48, distance: 65, position: [0, 18, -50] }],
    palette: { stone: 0x687184, metal: 0x424b60, emissive: 0x6e86b6 }
  },
  lust: {
    name: "Hidden Lust", background: 0x10050c, fog: 0x3d1728, fogDensity: 0.0029,
    hemiSky: 0xd18ba6, hemiGround: 0x180811, hemi: 0.42,
    key: 0xffc4d8, keyIntensity: 1.95, keyPosition: [-30, 48, 22],
    fill: 0x8a315b, fillIntensity: 0.62, fillPosition: [28, 16, -36],
    accents: [{ color: 0xff4f91, intensity: 42, distance: 48, position: [0, 9, -32] }],
    palette: { stone: 0x49303d, metal: 0x573043, emissive: 0x84284e }
  }
});

const QUALITY = Object.freeze({
  mobile: { shadowMapSize: 1024, maxPixelRatio: 1.5, fogParticles: 120, contactShadows: false },
  desktop: { shadowMapSize: 2048, maxPixelRatio: 2, fogParticles: 420, contactShadows: true }
});

export function getRealmProfile(realmId) {
  const profile = REALM_PROFILES[String(realmId || "").toLowerCase()];
  if (!profile) throw new Error(`Unknown SHG realm id: ${realmId}`);
  return profile;
}

export function configureCinematicRenderer(THREE, renderer, quality = "desktop") {
  const q = QUALITY[quality] || QUALITY.desktop;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.setPixelRatio(Math.min(globalThis.devicePixelRatio || 1, q.maxPixelRatio));
  if ("outputColorSpace" in renderer && THREE.SRGBColorSpace) {
    renderer.outputColorSpace = THREE.SRGBColorSpace;
  } else if ("outputEncoding" in renderer && THREE.sRGBEncoding) {
    renderer.outputEncoding = THREE.sRGBEncoding;
  }
  if (THREE.ACESFilmicToneMapping !== undefined) {
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.0;
  }
  if ("physicallyCorrectLights" in renderer) renderer.physicallyCorrectLights = true;
  return { ...q };
}

export function createPbrMaterial(THREE, options = {}) {
  const material = new THREE.MeshStandardMaterial({
    color: options.color ?? 0x777777,
    metalness: options.metalness ?? 0.05,
    roughness: options.roughness ?? 0.82,
    map: options.map || null,
    normalMap: options.normalMap || null,
    roughnessMap: options.roughnessMap || null,
    metalnessMap: options.metalnessMap || null,
    aoMap: options.aoMap || null,
    emissive: options.emissive ?? 0x000000,
    emissiveMap: options.emissiveMap || null,
    emissiveIntensity: options.emissiveIntensity ?? 0
  });
  for (const key of ["map", "emissiveMap"]) {
    if (material[key] && THREE.SRGBColorSpace) material[key].colorSpace = THREE.SRGBColorSpace;
    else if (material[key] && THREE.sRGBEncoding) material[key].encoding = THREE.sRGBEncoding;
  }
  for (const key of ["normalMap", "roughnessMap", "metalnessMap", "aoMap"]) {
    if (material[key]) material[key].colorSpace = THREE.NoColorSpace;
  }
  return material;
}

function addLight(THREE, parent, Type, color, intensity, position) {
  const light = new Type(color, intensity);
  light.position.set(position[0], position[1], position[2]);
  if (light.isDirectionalLight || light.isSpotLight) {
    light.castShadow = true;
    if (light.shadow && light.shadow.mapSize) {
      light.shadow.mapSize.set(2048, 2048);
      light.shadow.bias = -0.00015;
      light.shadow.normalBias = 0.025;
    }
  }
  parent.add(light);
  return light;
}

function createAtmosphere(THREE, parent, profile, count) {
  const geometry = new THREE.BufferGeometry();
  const positions = new Float32Array(count * 3);
  let seed = 0x51f15e;
  const random = () => {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    return seed / 4294967296;
  };
  for (let i = 0; i < count; i++) {
    positions[i * 3] = (random() - 0.5) * 150;
    positions[i * 3 + 1] = 1 + random() * 34;
    positions[i * 3 + 2] = -10 - random() * 150;
  }
  geometry.setAttribute("position", new THREE.BufferAttribute(positions, 3));
  const material = new THREE.PointsMaterial({
    color: profile.fill,
    size: 0.12,
    transparent: true,
    opacity: 0.24,
    depthWrite: false,
    sizeAttenuation: true
  });
  const particles = new THREE.Points(geometry, material);
  particles.name = "SHG_AtmosphericDust";
  parent.add(particles);
  return particles;
}

export function createRealmEnvironment({ THREE, scene, realmId, quality = "desktop", gltfLoader = null, assets = {} }) {
  if (!THREE || !scene) throw new Error("createRealmEnvironment requires THREE and scene");
  const profile = getRealmProfile(realmId);
  const q = QUALITY[quality] || QUALITY.desktop;
  const root = new THREE.Group();
  root.name = `SHG_${String(realmId).toUpperCase()}_Presentation`;
  root.userData.shgRealmId = String(realmId).toLowerCase();
  root.userData.presentationOnly = true;

  const previous = { background: scene.background, fog: scene.fog };
  scene.background = new THREE.Color(profile.background);
  scene.fog = new THREE.FogExp2(profile.fog, profile.fogDensity);

  const hemi = new THREE.HemisphereLight(profile.hemiSky, profile.hemiGround, profile.hemi);
  hemi.name = "SHG_EnvironmentalHemisphere";
  root.add(hemi);
  addLight(THREE, root, THREE.DirectionalLight, profile.key, profile.keyIntensity, profile.keyPosition);
  addLight(THREE, root, THREE.DirectionalLight, profile.fill, profile.fillIntensity, profile.fillPosition);

  for (const accent of profile.accents) {
    const light = new THREE.PointLight(accent.color, accent.intensity, accent.distance, 2);
    light.position.set(...accent.position);
    light.name = "SHG_RealmAccent";
    root.add(light);
  }

  const atmosphere = createAtmosphere(THREE, root, profile, q.fogParticles);
  root.userData.atmosphere = atmosphere;
  root.userData.profile = profile;
  root.userData.quality = quality;
  root.userData.previousSceneState = previous;
  root.userData.loadedAssets = [];

  scene.add(root);

  const loadPromises = [];
  if (Object.keys(assets).length && !gltfLoader) {
    throw new Error("GLB assets were supplied without a GLTFLoader instance");
  }
  for (const [assetId, url] of Object.entries(assets)) {
    if (typeof url !== "string" || !url.trim()) throw new Error(`Invalid GLB URL for ${assetId}`);
    const promise = new Promise((resolve, reject) => {
      gltfLoader.load(url, (gltf) => {
        const model = gltf.scene || (gltf.scenes && gltf.scenes[0]);
        if (!model) return reject(new Error(`GLB ${assetId} contains no scene`));
        model.name = `SHG_GLB_${assetId}`;
        model.traverse((node) => {
          if (!node.isMesh) return;
          node.castShadow = true;
          node.receiveShadow = true;
          if (node.material) {
            const materials = Array.isArray(node.material) ? node.material : [node.material];
            for (const material of materials) {
              if ("envMapIntensity" in material) material.envMapIntensity = 1.0;
              if ("roughness" in material && material.roughness < 0.12) material.roughness = 0.12;
            }
          }
        });
        root.add(model);
        root.userData.loadedAssets.push({ id: assetId, url, model });
        resolve(model);
      }, undefined, reject);
    });
    loadPromises.push(promise);
  }

  let disposed = false;
  return {
    root,
    profile,
    assetsReady: Promise.all(loadPromises),
    update(_deltaSeconds, _elapsedSeconds) {
      if (disposed) return;
      // Deliberately subtle drift; the scene's own particle/material systems remain authoritative.
      const p = atmosphere.geometry.attributes.position;
      for (let i = 1; i < p.count; i++) {
        const y = p.getY(i) + 0.002;
        p.setY(i, y > 36 ? 1 : y);
      }
      p.needsUpdate = true;
    },
    dispose({ restoreSceneState = true } = {}) {
      if (disposed) return;
      disposed = true;
      scene.remove(root);
      root.traverse((node) => {
        if (node.geometry) node.geometry.dispose();
        if (node.material) {
          const mats = Array.isArray(node.material) ? node.material : [node.material];
          for (const mat of mats) mat.dispose();
        }
      });
      if (restoreSceneState) {
        scene.background = previous.background;
        scene.fog = previous.fog;
      }
    }
  };
}

export const SHG_REALM_IDS = Object.freeze(Object.keys(REALM_PROFILES));
