import bpy
from pathlib import Path
import json
from mathutils import Vector

# ============================================================
# SHG GREED R02.14 — FINAL VAULT GATE COMPOSITION (COLAB SAFE)
# ============================================================
# Source: R02.12 (preserved)
# Output: R02.14 (new)
# Never overwrites R01 or earlier R02 revisions.
# ============================================================

SOURCE = Path("/content/drive/MyDrive/SHG_GREED_RECONSTRUCTION_R01/scenes/R02/SHG_GREED_RECONSTRUCTION_R02_12.blend")
OUTPUT = Path("/content/drive/MyDrive/SHG_GREED_RECONSTRUCTION_R01/scenes/R02/SHG_GREED_RECONSTRUCTION_R02_14.blend")
REPORT = Path("/content/drive/MyDrive/SHG_GREED_RECONSTRUCTION_R01/evidence/R02/SHG_GREED_R02_14_COMPOSITION_REPORT.json")

assert SOURCE.exists(), f"Missing source scene: {SOURCE}"
assert not OUTPUT.exists(), "R02.14 already exists — refusing to overwrite."

bpy.ops.wm.open_mainfile(filepath=str(SOURCE))

# ----------------------------------------------------------
# 1. Preserve existing gate assembly and architecture
# ----------------------------------------------------------
gate_root = bpy.data.objects.get("R02 | Vault Gate Assembly")
assert gate_root is not None, "Vault Gate Assembly missing from R02.12"

# ----------------------------------------------------------
# 2. Create dedicated final composition collection
# ----------------------------------------------------------
coll = bpy.data.collections.new("R02.14 | Final Vault Gate Composition")
bpy.context.scene.collection.children.link(coll)

# ----------------------------------------------------------
# 3. Ensure original gate materials remain intact
# ----------------------------------------------------------
expected_mat = "large_iron_gate_R02_2_blackened_iron"
for obj in gate_root.children_recursive:
    if obj.type == "MESH":
        for slot in obj.material_slots:
            if slot.material and expected_mat not in slot.material.name:
                print(f"WARNING: Unexpected material on {obj.name}: {slot.material.name}")

# ----------------------------------------------------------
# 4. Final camera for presentation
# ----------------------------------------------------------
cam_data = bpy.data.cameras.new("R02.14 | Final Presentation Camera")
cam = bpy.data.objects.new("R02.14 | Final Presentation Camera", cam_data)
coll.objects.link(cam)

cam.location = (300.0, 140.0, 32.0)
target = Vector((300.0, 250.0, 28.0))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_data.lens = 38
cam_data.clip_start = 0.1
cam_data.clip_end = 2000
bpy.context.scene.camera = cam

# ----------------------------------------------------------
# 5. Controlled final lighting (warm key + cool fill + rim)
# ----------------------------------------------------------
def area_light(name, loc, energy, color, size, target_loc):
    data = bpy.data.lights.new(name, type="AREA")
    data.energy = energy
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    coll.objects.link(obj)
    obj.location = loc
    direction = Vector(target_loc) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    return obj

area_light(
    "R02.14 | Warm Key",
    (265.0, 190.0, 55.0),
    7200,
    (1.0, 0.70, 0.40),
    24,
    (300.0, 250.0, 28.0)
)
area_light(
    "R02.14 | Cool Fill",
    (335.0, 190.0, 48.0),
    4800,
    (0.45, 0.60, 1.0),
    22,
    (300.0, 250.0, 28.0)
)
area_light(
    "R02.14 | Upper Rim",
    (300.0, 220.0, 78.0),
    5100,
    (1.0, 0.85, 0.65),
    18,
    (300.0, 250.0, 30.0)
)

# ----------------------------------------------------------
# 6. Neutral world for readable iron and stone
# ----------------------------------------------------------
if bpy.context.scene.world is None:
    bpy.context.scene.world = bpy.data.worlds.new("R02.14 | Neutral Vault World")
world = bpy.context.scene.world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs["Color"].default_value = (0.18, 0.16, 0.14, 1.0)
    bg.inputs["Strength"].default_value = 0.55

# ----------------------------------------------------------
# 7. Cycles GPU settings (CUDA only, no CPU fallback)
# ----------------------------------------------------------
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "GPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.exposure = 0.35

prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "CUDA"
prefs.get_devices()
cuda_devices = [d for d in prefs.devices if d.type == "CUDA"]
if not cuda_devices:
    raise RuntimeError("No CUDA device available — refusing CPU fallback.")
for d in prefs.devices:
    d.use = (d.type == "CUDA")

# ----------------------------------------------------------
# 8. Save R02.14 scene (new file only)
# ----------------------------------------------------------
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(OUTPUT))

# ----------------------------------------------------------
# 9. Evidence report
# ----------------------------------------------------------
report = {
    "status": "R02.14_COMPOSITION_SAVED",
    "source": str(SOURCE),
    "output": str(OUTPUT),
    "blender_version": bpy.app.version_string,
    "gate_root": gate_root.name if gate_root else None,
    "camera": cam.name,
    "lights": [o.name for o in coll.objects if o.type == "LIGHT"],
    "cuda_devices": [d.name for d in cuda_devices],
    "samples": scene.cycles.samples,
    "resolution": [1920, 1080],
    "visual_acceptance": "PENDING"
}
REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps(report, indent=2))

print("R02.14 FINAL COMPOSITION SAVED")
print("Source preserved:", SOURCE.exists())
print("Output:", OUTPUT)
print("Report:", REPORT)
