"""
THE SEVEN HELLGATES — Realm III: Greed / The Gilded Dominion
R03.1 full-realm additive blockout — R01

Blender target: 4.5.0
Purpose: add a navigable-scale visual blockout around the existing Gallery of Fallen Kings.
Safety:
- Does not delete or modify existing scene objects.
- Does not overwrite a prior scene or save automatically.
- Creates one uniquely named collection and refuses to run if it already exists.
- Does not replace the active camera, world, render settings, or existing Gallery.
- This is a visual blockout, not final art, collision geometry, or a performance-accepted build.

Suggested use:
1. Open a disposable, verified copy of SHG_GREED_R03_0_BASELINE.blend.
2. Confirm the scene is the intended R03 baseline and preserve its source hash separately.
3. Run this script from Blender's Text Editor.
4. Inspect the new collection, save to a NEW versioned .blend path, and render review angles.
"""

import bpy
import math
from mathutils import Vector

EXPECTED_VERSION = (4, 5, 0)
COLLECTION_NAME = "GREED_R03_1_FULL_REALM_BLOCKOUT_R01"
CENTER = (300.0, 300.0)
GROUND_Z = 11.0

if bpy.app.version != EXPECTED_VERSION:
    raise RuntimeError(
        "This script targets Blender 4.5.0 exactly; found "
        + bpy.app.version_string
    )

if bpy.data.collections.get(COLLECTION_NAME):
    raise RuntimeError(
        f"Refusing to duplicate existing collection: {COLLECTION_NAME}"
    )

scene = bpy.context.scene
collection = bpy.data.collections.new(COLLECTION_NAME)
scene.collection.children.link(collection)

def link_object(obj):
    for old_collection in list(obj.users_collection):
        old_collection.objects.unlink(obj)
    collection.objects.link(obj)
    return obj

def make_material(name, color, metallic=0.0, roughness=0.8, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat

LIMESTONE = make_material("Greed R03 | aged limestone", (0.27, 0.22, 0.15), 0.0, 0.92)
DARK_STONE = make_material("Greed R03 | black basalt", (0.045, 0.038, 0.030), 0.08, 0.88)
BRONZE = make_material("Greed R03 | blackened bronze", (0.105, 0.072, 0.035), 0.72, 0.48)
GOLD = make_material("Greed R03 | tarnished gold", (0.34, 0.205, 0.055), 0.78, 0.42)
ROAD = make_material("Greed R03 | worn causeway", (0.16, 0.135, 0.105), 0.04, 0.94)
AMBER = make_material("Greed R03 | amber emissive", (0.65, 0.22, 0.025), 0.1, 0.35, (1.0, 0.24, 0.025), 3.0)
WINDOW = make_material("Greed R03 | deep window recess", (0.018, 0.012, 0.006), 0.0, 1.0)

def cube(name, location, dimensions, material, bevel=0.0):
    x, y, z = (d * 0.5 for d in dimensions)
    verts = [
        (-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),
        (-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)
    ]
    faces = [
        (0,1,2,3),(4,7,6,5),(0,4,5,1),
        (1,5,6,2),(2,6,7,3),(4,0,3,7)
    ]
    mesh = bpy.data.meshes.new(name + " | mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.materials.append(material)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    if bevel > 0:
        mod = obj.modifiers.new("Worn arris", "BEVEL")
        mod.width = bevel
        mod.segments = 2
        mod.limit_method = "ANGLE"
    return obj

def cylinder(name, location, radius, depth, material, vertices=16, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=vertices, radius=radius, depth=depth, location=location
    )
    obj = link_object(bpy.context.object)
    obj.name = name
    obj.data.materials.append(material)
    if bevel > 0:
        mod = obj.modifiers.new("Edge wear", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    return obj

def tower(name, x, y, base_z, radius=8.0, height=34.0):
    cylinder(name + " | basalt drum", (x,y,base_z + height*0.5), radius, height, DARK_STONE, 16, 0.35)
    cylinder(name + " | lower plinth", (x,y,base_z + 1.1), radius+1.8, 2.2, LIMESTONE, 12, 0.25)
    cylinder(name + " | bronze belt", (x,y,base_z + height*0.72), radius+0.55, 1.2, BRONZE, 16, 0.12)
    cylinder(name + " | crown band", (x,y,base_z + height-1.2), radius+1.2, 2.4, LIMESTONE, 16, 0.2)
    cylinder(name + " | roof cap", (x,y,base_z + height+2.2), radius*0.72, 2.0, BRONZE, 12, 0.15)
    for i in range(8):
        a = (math.tau * i) / 8
        px = x + math.cos(a) * (radius+0.15)
        py = y + math.sin(a) * (radius+0.15)
        cube(name + f" | vertical rib {i+1}", (px,py,base_z+height*0.52),
             (0.75,0.75,height*0.72), LIMESTONE, 0.08)

def pointed_portal(name, x, y, z, width, height, material=LIMESTONE):
    # Readable blockout of a pointed Gothic opening; detailed voussoirs are a later pass.
    pier_w = max(1.5, width*0.12)
    cube(name+" | left pier", (x-width/2+pier_w/2,y,z+height/2), (pier_w,3.0,height), material, 0.18)
    cube(name+" | right pier", (x+width/2-pier_w/2,y,z+height/2), (pier_w,3.0,height), material, 0.18)
    spring = z + height*0.72
    cube(name+" | left arch rib", (x-width*0.22,y,spring+height*0.12),
         (width*0.56,3.2,1.8), material, 0.16).rotation_euler[1] = math.radians(-32)
    cube(name+" | right arch rib", (x+width*0.22,y,spring+height*0.12),
         (width*0.56,3.2,1.8), material, 0.16).rotation_euler[1] = math.radians(32)
    cube(name+" | keystone", (x,y,z+height*0.92), (2.4,3.5,3.2), GOLD, 0.2)

def area_light(name, location, target, power, color, size):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = power
    data.color = color
    data.shape = "DISK"
    data.size = size
    obj = bpy.data.objects.new(name, data)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()
    return obj

# ---------------------------------------------------------------------------
# 1. World footprint and fortified perimeter. Top of plinth is GROUND_Z.
# ---------------------------------------------------------------------------
cube("Greed | world foundation", (300,300,GROUND_Z-7.0), (950,950,14), DARK_STONE, 1.0)
for x in (-175,775):
    cube("Greed | perimeter wall", (x,300,GROUND_Z+24), (12,950,48), DARK_STONE, 0.8)
for y in (-175,775):
    cube("Greed | perimeter wall", (300,y,GROUND_Z+24), (950,12,48), DARK_STONE, 0.8)
for x in (-175,775):
    for y in (-175,775):
        tower("Greed | perimeter watchtower", x, y, GROUND_Z, 7.0, 31.0)

# ---------------------------------------------------------------------------
# 2. Great Vault Gate — principal southern entrance.
# ---------------------------------------------------------------------------
gate_y = 110.0
cube("Great Vault Gate | broad footing", (300,gate_y,GROUND_Z+1.0), (108,24,2), LIMESTONE, 0.6)
cube("Great Vault Gate | gatehouse mass", (300,gate_y+2,GROUND_Z+19), (72,17,38), DARK_STONE, 0.8)
tower("Great Vault Gate | west tower", 263, gate_y, GROUND_Z, 10.0, 43.0)
tower("Great Vault Gate | east tower", 337, gate_y, GROUND_Z, 10.0, 43.0)
cube("Great Vault Gate | upper lintel", (300,gate_y-1,GROUND_Z+34), (48,7,5), LIMESTONE, 0.35)
pointed_portal("Great Vault Gate | pointed portal", 300, gate_y-7, GROUND_Z, 32, 31)
for side in (-1,1):
    cube("Great Vault Gate | iron door leaf", (300+side*7.2,gate_y-8,GROUND_Z+14.0),
         (14.0,1.8,27.5), BRONZE, 0.28)
    for z in (GROUND_Z+5,GROUND_Z+12,GROUND_Z+20):
        cube("Great Vault Gate | door crossbar", (300+side*7.2,gate_y-9.2,z),
             (13.0,0.9,0.9), GOLD, 0.12)
    for xoff in (-4.5,0,4.5):
        cylinder("Great Vault Gate | rivet", (300+side*7.2+xoff,gate_y-9.8,GROUND_Z+14),
                 0.28,0.35,GOLD,8)
cube("Great Vault Gate | crest shield", (300,gate_y-10,GROUND_Z+37), (9,1.5,10), GOLD, 0.4)
for x in (280,320):
    cube("Great Vault Gate | lantern plinth", (x,gate_y-13,GROUND_Z+3), (3,3,5), BRONZE, 0.2)
    cylinder("Great Vault Gate | amber lantern", (x,gate_y-13,GROUND_Z+6), 1.0, 1.5, AMBER, 12)

# ---------------------------------------------------------------------------
# 3. Broken Approach — causeway, retaining walls, ruined monuments.
# ---------------------------------------------------------------------------
cube("Broken Approach | main causeway", (300,157,GROUND_Z+0.35), (56,92,0.7), ROAD, 0.15)
for i in range(12):
    y = 118 + i*7.2
    cube(f"Broken Approach | paving joint {i+1}", (300,y,GROUND_Z+0.73), (53,0.18,0.08), BRONZE)
for side in (-1,1):
    cube("Broken Approach | retaining wall", (300+side*34,160,GROUND_Z+3.0), (3,95,6), LIMESTONE, 0.25)
    for i in range(5):
        x = 300 + side*(43+i*4.0)
        y = 128 + (i%2)*17
        cube("Broken Approach | fallen masonry", (x,y,GROUND_Z+1.2), (8,5,2.4), DARK_STONE, 0.3)
    for y in (135,174):
        cylinder("Broken Approach | ruined column drum", (300+side*47,y,GROUND_Z+3), 2.2, 6, LIMESTONE, 10, 0.2)

# ---------------------------------------------------------------------------
# 4. Silent Threshold — monumental transition into the memorial district.
# ---------------------------------------------------------------------------
cube("Silent Threshold | plaza", (300,205,GROUND_Z+0.35), (150,76,0.7), ROAD, 0.15)
for x in (250,350):
    for y in (180,230):
        cube("Silent Threshold | plinth", (x,y,GROUND_Z+1.5), (9,9,3), DARK_STONE, 0.3)
        cylinder("Silent Threshold | pillar", (x,y,GROUND_Z+13), 3.2, 21, LIMESTONE, 12, 0.2)
        cylinder("Silent Threshold | capital", (x,y,GROUND_Z+24), 4.4, 2.5, GOLD, 12, 0.2)
pointed_portal("Silent Threshold | monumental arch", 300,215,GROUND_Z+1, 82, 31)
cube("Silent Threshold | nameplate", (300,210,GROUND_Z+29), (17,1.4,3.5), BRONZE, 0.2)

# ---------------------------------------------------------------------------
# 5. Gallery of Fallen Kings — preserve the existing R02.13/R02.14 gallery.
#    This script deliberately adds no geometry inside its known 100x94 footprint.
# ---------------------------------------------------------------------------
for x in (238,362):
    for y in (258,342):
        cube("Gallery district | outer buttress", (x,y,GROUND_Z+8), (5,5,16), LIMESTONE, 0.25)
cube("Gallery district | memorial forecourt", (300,248,GROUND_Z+0.25), (92,16,0.5), ROAD, 0.1)
cube("Gallery district | memorial rear court", (300,352,GROUND_Z+0.25), (92,16,0.5), ROAD, 0.1)

# ---------------------------------------------------------------------------
# 6. Grand Vault — monumental secondary hall north of the Gallery.
# ---------------------------------------------------------------------------
vault_y = 445.0
cube("Grand Vault | raised platform", (300,vault_y,GROUND_Z+2), (190,142,4), DARK_STONE, 0.8)
cube("Grand Vault | hall body", (300,vault_y,GROUND_Z+27), (142,104,48), LIMESTONE, 0.8)
cube("Grand Vault | dark roof", (300,vault_y,GROUND_Z+52), (154,116,5), DARK_STONE, 0.5)
for x in (232,368):
    for y in (398,492):
        tower("Grand Vault | corner tower", x,y,GROUND_Z+4,7.5,45)
for x in (258,342):
    for y in (393,497):
        cube("Grand Vault | facade buttress", (x,y,GROUND_Z+24), (5,6,39), DARK_STONE, 0.2)
pointed_portal("Grand Vault | north portal", 300,392,GROUND_Z+4, 38, 36)
for x in range(260,341,20):
    cube("Grand Vault | upper window recess", (x,391,GROUND_Z+36), (7,1.2,12), WINDOW, 0.1)
    cube("Grand Vault | window mullion", (x,390,GROUND_Z+36), (0.6,0.8,12), GOLD, 0.05)

# ---------------------------------------------------------------------------
# 7. Gilded City — dense, low-detail urban massing around a central avenue.
# ---------------------------------------------------------------------------
city_y = 590.0
cube("Gilded City | lower district plinth", (300,city_y,GROUND_Z+1.0), (360,180,2), DARK_STONE, 0.5)
cube("Gilded City | royal avenue", (300,city_y,GROUND_Z+2.1), (26,174,0.35), ROAD, 0.08)
building_index = 0
for row in range(4):
    for col in range(6):
        side = -1 if col < 3 else 1
        local_col = col if col < 3 else col-3
        x = 300 + side*(42 + local_col*42)
        y = city_y - 63 + row*42
        height = 15 + ((row*3+col*5) % 4)*4
        width = 25 if local_col != 2 else 30
        building_index += 1
        cube(f"Gilded City | block {building_index:02d}", (x,y,GROUND_Z+2+height/2),
             (width,29,height), LIMESTONE if building_index%3 else DARK_STONE, 0.35)
        cube(f"Gilded City | cornice {building_index:02d}", (x,y,GROUND_Z+height+2.2),
             (width+2,31,1.8), BRONZE, 0.18)
        for wx in (-width*0.28,width*0.28):
            for wz in (GROUND_Z+7,GROUND_Z+13):
                cube(f"Gilded City | dark window {building_index:02d}", (x+wx,y-14.7,wz),
                     (2.8,0.5,4.5), WINDOW, 0.05)
        if building_index % 4 == 0:
            cylinder(f"Gilded City | roof turret {building_index:02d}",
                     (x,y,GROUND_Z+height+5), 4.0, 7.0, BRONZE, 10, 0.15)
for x in (278,322):
    for y in (city_y-72,city_y+72):
        cylinder("Gilded City | avenue marker", (x,y,GROUND_Z+5), 2.0, 10, GOLD, 10, 0.15)

# ---------------------------------------------------------------------------
# 8. Citadel of the Gilded Tyrant — elevated northern skyline landmark.
# ---------------------------------------------------------------------------
citadel_y = 730.0
cube("Citadel | mountain plinth", (300,citadel_y,GROUND_Z+5), (220,150,10), DARK_STONE, 1.0)
cube("Citadel | upper terrace", (300,citadel_y-2,GROUND_Z+12), (166,112,4), LIMESTONE, 0.6)
cube("Citadel | throne hall", (300,citadel_y+12,GROUND_Z+42), (108,78,56), DARK_STONE, 0.8)
cube("Citadel | roof crown", (300,citadel_y+12,GROUND_Z+72), (124,92,5), GOLD, 0.45)
for x in (248,352):
    for y in (citadel_y-24,citadel_y+48):
        tower("Citadel | crown tower",x,y,GROUND_Z+14,9.0,65)
pointed_portal("Citadel | royal entrance", 300,citadel_y-28,GROUND_Z+14, 34, 43)
cube("Citadel | grand stair", (300,citadel_y-57,GROUND_Z+16), (52,40,3), LIMESTONE, 0.25)
for i in range(8):
    cube(f"Citadel | stair tread {i+1}",
         (300,citadel_y-74+i*4.6,GROUND_Z+3.5+i*1.5),
         (54,5,1.4), LIMESTONE, 0.1)
cylinder("Citadel | crown spire", (300,citadel_y+12,GROUND_Z+91), 5.0, 34, BRONZE, 8, 0.2)
cylinder("Citadel | amber crown", (300,citadel_y+12,GROUND_Z+110), 2.2, 5, AMBER, 8)

# ---------------------------------------------------------------------------
# 9. Distant silhouettes and restrained amber light accents.
# ---------------------------------------------------------------------------
for x,y in ((90,480),(510,500),(115,690),(485,680),(180,820),(420,835)):
    tower("Greed | distant dominion spire",x,y,GROUND_Z,5.0,25.0)

area_light("Greed R03 | warm vault key", (235,390,115), (300,300,12), 1800, (1.0,0.72,0.42), 55)
area_light("Greed R03 | cold stone fill", (470,520,95), (300,450,15), 900, (0.46,0.58,0.62), 70)
area_light("Greed R03 | citadel amber rim", (300,790,145), (300,730,45), 2200, (1.0,0.58,0.22), 45)
for x,y in ((280,110),(320,110),(270,205),(330,205),(300,445),(280,590),(320,590)):
    data = bpy.data.lights.new("Greed R03 | amber practical", "POINT")
    data.energy = 180
    data.color = (1.0,0.34,0.08)
    data.shadow_soft_size = 2.0
    obj = bpy.data.objects.new("Greed R03 | amber practical", data)
    collection.objects.link(obj)
    obj.location = (x,y,GROUND_Z+8)

# Summary only; intentionally do not save, render, or change scene settings.
created_objects = len(collection.objects)
print("SHG_GREED_R03_1_FULL_REALM_BLOCKOUT_R01")
print(f"Blender: {bpy.app.version_string}")
print(f"Collection: {COLLECTION_NAME}")
print(f"Created objects: {created_objects}")
print("Existing scene objects were not deleted or edited by this script.")
print("No file was saved and no render was executed.")
print("STATUS: SCRIPT_ADDED_TO_SCENE_ONLY — VISUAL_REVIEW_AND_SAVE_PENDING")
