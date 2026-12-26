import bpy, math, os
from mathutils import Vector
print("REOPEN_OBJECTS", len(bpy.data.objects))
base = os.path.expanduser("~/workspace/hellgate/greed-env/blender-r01/renders/")
def look_at(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
shots = [
 ("01_overview.png", (620,-760,560), (0,40,0), 42),
 ("02_entrance_approach.png", (0,-470,26), (0,120,60), 50),
 ("03_kings_hoard.png", (-120,-175,70), (0,30,25), 45),
 ("04_cathedral_falls.png", (60,-330,150), (-160,120,70), 40),
]
for name, loc, tgt, lens in shots:
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.active_object; cam.data.lens = lens; cam.data.clip_end = 4000
    look_at(cam, tgt)
    bpy.context.scene.camera = cam
    bpy.context.scene.render.filepath = base + name
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
    bpy.data.objects.remove(cam)
