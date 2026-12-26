import bpy
import os
import json
import hashlib
import math
from mathutils import Vector

ROOT = "/content/drive/MyDrive/SHG_GREED_RECONSTRUCTION_R01"
SOURCE = os.path.join(ROOT, "scenes/R03/SHG_GREED_R03_0_BASELINE.blend")
GLTF = os.path.join(ROOT, "assets/MODELS/gothic_statue/gothic_statue_1k.gltf")
OUT_DIR = os.path.join(ROOT, "scenes/R03_1_STATUE_STAGING")
RENDER_DIR = os.path.join(ROOT, "renders/R03_1_STATUE_STAGING")
EVIDENCE_DIR = os.path.join(ROOT, "evidence/R03_1_STATUE_STAGING")

BLEND_OUT = os.path.join(OUT_DIR, "SHG_GREED_R03_1_GOTHIC_STATUE_STAGING.blend")
RENDER_OUT = os.path.join(RENDER_DIR, "SHG_GREED_R03_1_GOTHIC_STATUE_DIAGNOSTIC.png")
REPORT_OUT = os.path.join(EVIDENCE_DIR, "SHG_GREED_R03_1_GOTHIC_STATUE_STAGING_REPORT.json")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def require_file(path, label):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"{label} missing: {path}")

for p in (SOURCE, GLTF):
    require_file(p, os.path.basename(p))

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(RENDER_DIR, exist_ok=True)
os.makedirs(EVIDENCE_DIR, exist_ok=True)

source_hash_before = sha256(SOURCE)
source_size = os.path.getsize(SOURCE)
EXPECTED_SOURCE_SHA256 = "b4d14e3d585172ccb0d135e02a1e9ee18c353a2cabaf7f1b58ed36ac66ca6b53"
if source_hash_before != EXPECTED_SOURCE_SHA256:
    raise RuntimeError(
        "R03.0 source hash does not match the verified baseline. "
        f"Expected {EXPECTED_SOURCE_SHA256}; got {source_hash_before}. "
        "Stopping without modifying any scene."
    )

# The source file is opened by Blender's -b argument. Do not reset or overwrite it.
scene = bpy.context.scene
if bpy.app.version_string != "4.5.0":
    raise RuntimeError(f"Expected Blender 4.5.0; got {bpy.app.version_string}")

baseline_objects_before = len(scene.objects)
baseline_meshes_before = sum(1 for o in scene.objects if o.type == "MESH")
if baseline_objects_before != 442 or baseline_meshes_before != 422:
    raise RuntimeError(
        "R03.0 baseline object counts differ from the verified inventory: "
        f"{baseline_objects_before} objects / {baseline_meshes_before} meshes."
    )

# Dedicated staging collection.
collection_name = "R03.1 | ISOLATED GOTHIC STATUE STAGING"
if bpy.data.collections.get(collection_name):
    raise RuntimeError(f"Staging collection already exists: {collection_name}")
staging = bpy.data.collections.new(collection_name)
scene.collection.children.link(staging)

# Import GLTF into the active scene, then move only newly imported objects to staging.
before_names = set(bpy.data.objects.keys())
bpy.ops.import_scene.gltf(filepath=GLTF)
imported = [o for o in bpy.data.objects if o.name not in before_names]
if not imported:
    raise RuntimeError("GLTF import returned no new objects.")

for obj in imported:
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    staging.objects.link(obj)

# Compute world-space bounds from imported mesh vertices.
depsgraph = bpy.context.evaluated_depsgraph_get()
def world_bounds(objects):
    coords = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        try:
            for v in mesh.vertices:
                coords.append(obj.matrix_world @ v.co)
        finally:
            evaluated.to_mesh_clear()
    if not coords:
        raise RuntimeError("Imported GLTF contains no mesh vertices.")
    mins = [min(v[i] for v in coords) for i in range(3)]
    maxs = [max(v[i] for v in coords) for i in range(3)]
    return mins, maxs

mins0, maxs0 = world_bounds(imported)
raw_dims = [maxs0[i] - mins0[i] for i in range(3)]
raw_height = raw_dims[2]
if raw_height <= 0:
    raise RuntimeError(f"Invalid imported height: {raw_height}")

# Scale the statue to an 8 Blender-unit display height, preserving proportions.
target_height = 8.0
scale_factor = target_height / raw_height
for obj in imported:
    obj.scale = [s * scale_factor for s in obj.scale]
bpy.context.view_layer.update()

mins1, maxs1 = world_bounds(imported)
center_x = (mins1[0] + maxs1[0]) / 2
center_y = (mins1[1] + maxs1[1]) / 2

# Stage well outside the original gallery footprint; do not alter existing objects.
target_center = Vector((390.0, 300.0, 16.0))
current_center = Vector((center_x, center_y, (mins1[2] + maxs1[2]) / 2))
offset = target_center - current_center
for obj in imported:
    obj.location += offset
bpy.context.view_layer.update()

mins2, maxs2 = world_bounds(imported)
final_dims = [maxs2[i] - mins2[i] for i in range(3)]
final_center = [(mins2[i] + maxs2[i]) / 2 for i in range(3)]

# Neutral display plinth and floor, confined to staging collection.
def make_material(name, color, metallic=0.0, roughness=0.6):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (*color, 1.0)
        bsdf.inputs["Metallic"].default_value = metallic
        bsdf.inputs["Roughness"].default_value = roughness
    return mat

plinth_mat = make_material("R03.1 | Neutral Dark Stone", (0.075, 0.065, 0.055), 0.15, 0.72)
floor_mat = make_material("R03.1 | Neutral Stage Floor", (0.025, 0.028, 0.035), 0.0, 0.9)

bpy.ops.mesh.primitive_cube_add(size=1, location=(390.0, 300.0, 11.7))
plinth = bpy.context.object
plinth.name = "R03.1 | Temporary Statue Plinth"
plinth.dimensions = (5.5, 5.5, 0.8)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
plinth.data.materials.append(plinth_mat)
for c in list(plinth.users_collection):
    c.objects.unlink(plinth)
staging.objects.link(plinth)

bpy.ops.mesh.primitive_plane_add(size=30, location=(390.0, 300.0, 11.25))
floor = bpy.context.object
floor.name = "R03.1 | Temporary Diagnostic Floor"
floor.data.materials.append(floor_mat)
for c in list(floor.users_collection):
    c.objects.unlink(floor)
staging.objects.link(floor)

# Camera and lighting are dedicated to this diagnostic only.
def aim(obj, point):
    direction = Vector(point) - obj.location
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

cam_data = bpy.data.cameras.new("R03.1 | Gothic Statue Diagnostic Camera")
cam = bpy.data.objects.new("R03.1 | Gothic Statue Diagnostic Camera", cam_data)
staging.objects.link(cam)
cam.location = (402.5, 281.5, 23.5)
aim(cam, (390.0, 300.0, 16.0))
cam.data.type = "ORTHO"
cam.data.ortho_scale = 17.0
scene.camera = cam

def add_area(name, location, energy, size, color, target):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    staging.objects.link(obj)
    obj.location = location
    aim(obj, target)
    return obj

add_area("R03.1 | Key Light", (383.0, 290.0, 25.0), 1800, 8.0, (1.0, 0.78, 0.55), (390.0, 300.0, 16.0))
add_area("R03.1 | Cool Fill", (397.0, 307.0, 21.0), 1100, 7.0, (0.55, 0.68, 1.0), (390.0, 300.0, 16.0))
add_area("R03.1 | Rim Light", (391.0, 310.0, 26.0), 1600, 6.0, (1.0, 0.9, 0.72), (390.0, 300.0, 17.0))

# Diagnostic render settings; original scene's render settings are not treated as acceptance.
scene.render.engine = "CYCLES"
scene.cycles.samples = 16
scene.cycles.use_denoising = True
scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = RENDER_OUT
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
scene.render.image_settings.color_depth = "8"

# Save a separate successor scene; never write to the R03.0 source.
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

# Render on CPU for reproducibility and broad Colab compatibility.
scene.cycles.device = "CPU"
bpy.ops.render.render(write_still=True)

# Restore the gallery camera as the saved scene's active camera, but keep diagnostic camera.
original_camera = bpy.data.objects.get("R02.13 | Gallery Interior Camera")
if original_camera and original_camera.type == "CAMERA":
    scene.camera = original_camera
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)

source_hash_after = sha256(SOURCE)
if source_hash_before != source_hash_after:
    raise RuntimeError("Source R03.0 baseline hash changed unexpectedly.")

# Record material and texture references from imported objects.
materials = []
for obj in imported:
    if obj.type == "MESH":
        for slot in obj.material_slots:
            if slot.material and slot.material.name not in materials:
                materials.append(slot.material.name)

texture_images = []
for image in bpy.data.images:
    if image.source == "FILE" and image.filepath:
        texture_images.append({
            "name": image.name,
            "filepath": bpy.path.abspath(image.filepath),
            "exists": os.path.isfile(bpy.path.abspath(image.filepath))
        })

report = {
    "operation": "R03.1 isolated Gothic Statue staging",
    "status": "STAGING_SCENE_CREATED_RENDER_ATTEMPTED",
    "blender_version": bpy.app.version_string,
    "source": {
        "path": SOURCE,
        "bytes": source_size,
        "sha256_before": source_hash_before,
        "sha256_after": source_hash_after,
        "unchanged": source_hash_before == source_hash_after
    },
    "gltf": {
        "path": GLTF,
        "bytes": os.path.getsize(GLTF),
        "sha256": sha256(GLTF)
    },
    "baseline_counts_before_import": {
        "objects": baseline_objects_before,
        "meshes": baseline_meshes_before
    },
    "imported_objects": [
        {
            "name": obj.name,
            "type": obj.type,
            "dimensions": [round(float(v), 5) for v in obj.dimensions],
            "location": [round(float(v), 5) for v in obj.location]
        } for obj in imported
    ],
    "raw_dimensions": [round(float(v), 5) for v in raw_dims],
    "scale_factor": round(float(scale_factor), 6),
    "target_height": target_height,
    "staged_dimensions": [round(float(v), 5) for v in final_dims],
    "staged_center": [round(float(v), 5) for v in final_center],
    "materials": materials,
    "texture_images": texture_images,
    "output_scene": {
        "path": BLEND_OUT,
        "bytes": os.path.getsize(BLEND_OUT),
        "sha256": sha256(BLEND_OUT)
    },
    "render": {
        "path": RENDER_OUT,
        "exists": os.path.isfile(RENDER_OUT),
        "bytes": os.path.getsize(RENDER_OUT) if os.path.isfile(RENDER_OUT) else None,
        "sha256": sha256(RENDER_OUT) if os.path.isfile(RENDER_OUT) else None,
        "resolution": [scene.render.resolution_x, scene.render.resolution_y],
        "engine": scene.render.engine,
        "samples": scene.cycles.samples,
        "device": scene.cycles.device
    },
    "visual_approval": "PENDING_USER_REVIEW",
    "technical_acceptance": "NOT_GRANTED_BY_THIS_STAGING_SCRIPT"
}
with open(REPORT_OUT, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print("=== R03.1 STAGING RESULT ===")
print(json.dumps(report, indent=2))
print("BLENDER EXIT CODE WILL BE REPORTED BY THE CALLER")
