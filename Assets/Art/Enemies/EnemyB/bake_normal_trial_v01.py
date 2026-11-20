import bpy, os, math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(base,"NormalBakeTrial_v01");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_NormalBake_Trial_v01.blend")
fbx=os.path.join(out,"Buffalo_NormalBake_Trial_v01.fbx")
normal_path=os.path.join(out,"Buffalo_Normal_Trial.png")
if any(os.path.exists(p) for p in (blend,fbx,normal_path)):raise RuntimeError("Output already exists")
bpy.ops.wm.read_factory_settings(use_empty=True)

def import_join(path,name):
    before=set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    meshes=[o for o in bpy.context.scene.objects if o not in before and o.type=="MESH"]
    if not meshes:raise RuntimeError("No mesh in "+path)
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:o.select_set(True)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.join();o=bpy.context.object;o.name=name
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    return o

low=import_join(os.path.join(base,"MobileLowPoly_v01","Buffalo_EnemyB_Mobile_v01.fbx"),"Buffalo Low (baked trial)")
bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(island_margin=.012)
bpy.ops.object.mode_set(mode="OBJECT")
low.data.uv_layers.active.name="BakeUV"
image=bpy.data.images.new("Buffalo_Normal_Trial",width=1024,height=1024,alpha=False)
image.colorspace_settings.name="Non-Color"
for material in low.data.materials:
    if material is None:continue
    material.use_nodes=True;nodes=material.node_tree.nodes
    node=nodes.new("ShaderNodeTexImage");node.name="Bake Target";node.image=image
    nodes.active=node
high=import_join(os.path.join(base,"ModelDraft_v04","Buffalo_EnemyB_Draft_v04.fbx"),"Buffalo High (source)")
scene=bpy.context.scene;scene.render.engine="CYCLES";scene.cycles.samples=8
scene.render.bake.use_selected_to_active=True
scene.render.bake.cage_extrusion=.03
scene.render.bake.max_ray_distance=.08
scene.render.bake.margin=8
bpy.ops.object.select_all(action="DESELECT");high.select_set(True);low.select_set(True)
bpy.context.view_layer.objects.active=low
bpy.ops.object.bake(type="NORMAL")
image.filepath_raw=normal_path;image.file_format="PNG";image.save()
image.pack()
high.hide_render=True;high.hide_set(True)
for material in low.data.materials:
    if material is None:continue
    nodes=material.node_tree.nodes;links=material.node_tree.links
    tex=nodes.get("Bake Target");normal=nodes.new("ShaderNodeNormalMap");normal.space="TANGENT"
    shader=nodes.get("Principled BSDF")
    if shader is not None:links.new(tex.outputs["Color"],normal.inputs["Color"]);links.new(normal.outputs["Normal"],shader.inputs["Normal"])
world=scene.world
if world is None:world=bpy.data.worlds.new("World");scene.world=world
world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.data.energy=900;light.data.shape="DISK";light.data.size=7
bpy.ops.object.camera_add(location=(5,-8,5));camera=bpy.context.object;target=Vector((0,0,1.65));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="ORTHO";camera.data.ortho_scale=4.6;scene.camera=camera
scene.cycles.samples=24;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX";scene.render.filepath=os.path.join(out,"baked_preview.png");bpy.ops.render.render(write_still=True)
bpy.ops.object.select_all(action="DESELECT");low.select_set(True);bpy.context.view_layer.objects.active=low
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",axis_forward="-Z",axis_up="Y",path_mode="AUTO")
low.data.calc_loop_triangles()
with open(os.path.join(out,"bake_info.txt"),"w",encoding="utf8") as f:f.write("normal_map=1024x1024 tangent space\nlow_triangles=%d\nlow_material_slots=%d\nsource=18860 triangles, procedural assembled mesh\ncage_extrusion=0.03\nmax_ray_distance=0.08\nrig=none\n"%(len(low.data.loop_triangles),len(low.data.materials)))
print("BAKE OUTPUT",out)
