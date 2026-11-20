import bpy, os, re
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(base,"NormalBakeTrial_v02");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_NormalBake_Trial_v02.blend")
fbx=os.path.join(out,"Buffalo_NormalBake_Trial_v02.fbx")
normal_path=os.path.join(out,"Buffalo_Normal_Trial_v02.png")
if any(os.path.exists(p) for p in (blend,fbx,normal_path)):raise RuntimeError("Output already exists")
bpy.ops.wm.read_factory_settings(use_empty=True)
def import_objects(path):
    before=set(bpy.data.objects);bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.context.scene.objects if o not in before and o.type=="MESH"]
low=import_objects(os.path.join(base,"MobileLowPoly_v01","Buffalo_EnemyB_Mobile_v01.fbx"))
if len(low)!=54:raise RuntimeError("Unexpected low mesh count")
bpy.ops.object.select_all(action="DESELECT")
for o in low:o.select_set(True)
bpy.context.view_layer.objects.active=low[0]
bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.uv.smart_project(island_margin=.008);bpy.ops.object.mode_set(mode="OBJECT")
for o in low:o.data.uv_layers.active.name="BakeUV"
image=bpy.data.images.new("Buffalo_Normal_Trial_v02",width=1024,height=1024,alpha=False)
image.generated_color=(.5,.5,1,1);image.colorspace_settings.name="Non-Color"
materials={m for o in low for m in o.data.materials if m}
for material in materials:
    material.use_nodes=True;nodes=material.node_tree.nodes;node=nodes.new("ShaderNodeTexImage");node.name="Bake Target";node.image=image;nodes.active=node
high=import_objects(os.path.join(base,"ModelDraft_v04","Buffalo_EnemyB_Draft_v04.fbx"))
if len(high)!=len(low):raise RuntimeError("Mesh counts differ")
def center(o):return o.matrix_world@Vector(o.bound_box[0]).lerp(o.matrix_world@Vector(o.bound_box[6]),.5) if False else sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def stem(n):return re.sub(r"(\.\d{3})+$","",n)
available=set(high);pairs=[]
for lo in low:
    candidates=[h for h in available if stem(h.name)==stem(lo.name)]
    if not candidates:raise RuntimeError("No corresponding high part: "+lo.name)
    hi=min(candidates,key=lambda h:(center(h)-center(lo)).length)
    if (center(hi)-center(lo)).length>.2:raise RuntimeError("Poor alignment: "+lo.name)
    available.remove(hi);pairs.append((lo,hi))
scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=4
scene.render.bake.use_selected_to_active=True;scene.render.bake.use_clear=False
scene.render.bake.cage_extrusion=.02;scene.render.bake.max_ray_distance=.06;scene.render.bake.margin=4
for lo,hi in pairs:
    bpy.ops.object.select_all(action="DESELECT");hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
    for m in lo.data.materials:
        if m and m.use_nodes:m.node_tree.nodes.active=m.node_tree.nodes.get("Bake Target")
    bpy.ops.object.bake(type="NORMAL")
image.filepath_raw=normal_path;image.file_format="PNG";image.save();image.pack()
for obj in high:obj.hide_render=True;obj.hide_set(True)
for material in materials:
    nodes=material.node_tree.nodes;links=material.node_tree.links;tex=nodes.get("Bake Target");normal=nodes.new("ShaderNodeNormalMap");normal.space="TANGENT";shader=nodes.get("Principled BSDF")
    if shader:links.new(tex.outputs["Color"],normal.inputs["Color"]);links.new(normal.outputs["Normal"],shader.inputs["Normal"])
world=scene.world
if world is None:world=bpy.data.worlds.new("World");scene.world=world
world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.data.energy=900;light.data.shape="DISK";light.data.size=7
bpy.ops.object.camera_add(location=(5,-8,5));camera=bpy.context.object;target=Vector((0,0,1.65));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="ORTHO";camera.data.ortho_scale=4.6;scene.camera=camera
scene.cycles.samples=24;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX";scene.render.filepath=os.path.join(out,"baked_preview.png");bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT")
for o in low:o.select_set(True)
bpy.context.view_layer.objects.active=low[0];bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",axis_forward="-Z",axis_up="Y",path_mode="AUTO")
for o in low:o.data.calc_loop_triangles()
with open(os.path.join(out,"bake_info.txt"),"w",encoding="utf8") as f:
    f.write("part_pairs=%d\nlow_triangles=%d\nmaterials=%d\nnormal_map=1024x1024 tangent\nsource_triangles=18860\nrig=none\n"%(len(pairs),sum(len(o.data.loop_triangles) for o in low),len(materials)))
print("BAKE V02",out)
