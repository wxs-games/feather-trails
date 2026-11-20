import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));source=os.path.join(base,"JumpAnimationTrial_v08","Buffalo_Jump_Trial_v08.blend")
out=os.path.join(base,"JumpAnimationTrial_v09");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_Jump_Trial_v09.blend");fbx=os.path.join(out,"Buffalo_Jump_Trial_v09.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Output exists")
bpy.ops.wm.open_mainfile(filepath=source)
scene=bpy.context.scene;rig=bpy.data.objects["BuffaloJump_Trial_Rig"];root=rig.pose.bones["root"]
soles=[o for o in scene.objects if o.type=="MESH" and o.name.startswith("Shoe sole")]
meshes=[o for o in scene.objects if o.type=="MESH" and o.parent==rig]
if len(soles)!=2 or len(meshes)!=60:raise RuntimeError("Missing source model parts")
dg=bpy.context.evaluated_depsgraph_get();samples=[]
for frame in range(1,50):
    scene.frame_set(frame);dg.update();mins=[]
    for o in soles:
        ev=o.evaluated_get(dg);mesh=ev.to_mesh();mins.append(min((ev.matrix_world@v.co).z for v in mesh.vertices));ev.to_mesh_clear()
    samples.append((frame,root.location.copy(),min(mins)))
for frame,loc,foot in samples:
    scene.frame_set(frame);root.location=loc;root.location.z+=max(0.0,(.014 if frame in (20,21) else .005)-foot)
    root.keyframe_insert(data_path="location",frame=frame)
scene.frame_set(1)
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:obj.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH","ARMATURE"},axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,bake_anim_force_startend_keying=True)
os.makedirs(os.path.join(out,"frames"),exist_ok=True)
for i,frame in enumerate(range(1,50,2)):
    scene.frame_set(frame);scene.render.filepath=os.path.join(out,"frames","frame_%03d.png"%i);bpy.ops.render.render(write_still=True)
# A separate side camera makes knee bending and ground contact reviewable.
camera=scene.camera;camera.location=(6,-2.2,3.0);target=Vector((0,-1.1,1.1));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.ortho_scale=6.0
for frame in (1,10,19,30,41,44,49):
    scene.frame_set(frame);scene.render.filepath=os.path.join(out,"side_%02d.png"%frame);bpy.ops.render.render(write_still=True)
with open(os.path.join(out,"ground_corrections.txt"),"w",encoding="utf8") as f:
    for frame,loc,foot in samples:
        if foot<.005:f.write("frame=%d original_min=%.5f root_correction=%.5f\n"%(frame,foot,.005-foot))
print("CORRECTED",out)


