import bpy, math, os
from mathutils import Vector

base=os.path.dirname(os.path.abspath(__file__))
source=os.path.join(base,"ModelDraft_v06","Buffalo_EnemyB_Draft_v06.fbx")
out=os.path.join(base,"MobileLowPoly_v02");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_EnemyB_Mobile_v02.blend")
fbx=os.path.join(out,"Buffalo_EnemyB_Mobile_v02.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Output exists")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source)
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
if not meshes:raise RuntimeError("No meshes")

def count_triangles():
    for o in meshes:o.data.calc_loop_triangles()
    return sum(len(o.data.loop_triangles) for o in meshes)

before=count_triangles()
world=bpy.context.scene.world
if world is None:world=bpy.data.worlds.new("World");bpy.context.scene.world=world
world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8))
light=bpy.context.object;light.data.energy=900;light.data.shape="DISK";light.data.size=7
bpy.ops.object.camera_add(location=(5,-8,5))
camera=bpy.context.object;target=Vector((0,0,1.65));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="ORTHO";camera.data.ortho_scale=4.6
scene=bpy.context.scene;scene.camera=camera;scene.render.engine="CYCLES";scene.cycles.samples=24
scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX"
scene.render.filepath=os.path.join(out,"before.png");bpy.ops.render.render(write_still=True)
for o in meshes:
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True);bpy.context.view_layer.objects.active=o
    mod=o.modifiers.new("Mobile reduction","DECIMATE")
    mod.decimate_type="COLLAPSE"
    if "Horn" in o.name:mod.ratio=.58
    elif any(x in o.name for x in ("Eye","Iris","Pupil","Nostril","Brow")):mod.ratio=.58
    elif len(o.data.polygons)<60:mod.ratio=.75
    else:mod.ratio=.42
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for face in o.data.polygons:face.use_smooth=True
after=count_triangles()
scene.render.filepath=os.path.join(out,"after.png");bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:obj.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",axis_forward="-Z",axis_up="Y")
with open(os.path.join(out,"reduction_stats.txt"),"w",encoding="utf8") as f:
    f.write("source_triangles=%d\nmobile_triangles=%d\nreduction_percent=%.1f\nmesh_objects=%d\nrig=none\n"%(before,after,100*(before-after)/before,len(meshes)))
print("MOBILE",before,after,out)

