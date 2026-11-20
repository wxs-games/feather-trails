import bpy,os,math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
source=os.path.join(base,"UserBlenderJumpPreview_v01","UserBuffalo_Jump_v01.blend")
out=os.path.join(base,"UserBuffaloImpact_v05");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"UserBuffalo_Impact_v05.blend");fbx=os.path.join(out,"UserBuffalo_Impact_v05.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Output exists")
bpy.ops.wm.open_mainfile(filepath=source)
scene=bpy.context.scene;rig=bpy.data.objects["BuffaloJump_Trial_Rig"]
meshes=[o for o in scene.objects if o.type=="MESH" and o.parent==rig]
soles=[o for o in meshes if o.name.startswith("Shoe sole")]
if len(meshes)!=60 or len(soles)!=2:raise RuntimeError("Snapshot model not as expected")
old=rig.animation_data.action;rig.animation_data.action=bpy.data.actions.new("Buffalo_Impact_Power_Trial")
if old is not None and old.users==0:bpy.data.actions.remove(old)
for b in rig.pose.bones:
    b.rotation_mode="XYZ";b.rotation_euler=(0,0,0);b.location=(0,0,0)
root=rig.pose.bones["root"];torso=rig.pose.bones["torso"];head=rig.pose.bones["head"]
scene.frame_start=1;scene.frame_end=56;scene.render.fps=30
# Arm vectors are direction targets from the shoulder in model space; head and
# torso pose are applied first so both arms rise and strike together.
# frame, forward, height, torso lean, head tilt, knee bend, arm target (x,y,z)
keys=[
 (1, 0,0, .06,0, 0, (.30,-.05,-.72)),
 (8, 0,0, .08,-.02, 0, (.30,.05,-.70)),
 (13,0,-.10,.20,-.05,None, (.30,.28,-.56)),
 (18,0,-.20,.30,-.08,None, (.26,.36,-.48)),
 (20,0,-.16,.21,-.04,None, (.23,.20,-.58)),
 (22,-.10,.09,.08,-.03,.14, (.18,-.20,.68)),
 (26,-.50,.92,-.06,.04,.32, (.20,-.20,.67)),
 (30,-1.05,1.34,.05,0,.46, (.18,-.32,.62)),
 (32,-1.33,1.29,.16,-.04,.36, (.18,-.42,.55)),
 (35,-1.70,.85,.32,-.08,.20, (.18,-.54,.30)),
 (38,-2.03,.27,.45,-.12,.08, (.24,-.59,-.32)),
 (40,-2.20,0,.48,-.12,0, (.22,-.55,-.46)),
 (41,-2.20,-.09,.56,-.15,None, (.21,-.50,-.55)),
 (43,-2.20,-.27,.60,-.17,None, (.23,-.43,-.62)),
 (46,-2.20,-.27,.60,-.17,None, (.23,-.43,-.62)),
 (49,-2.20,-.10,.22,-.06,None, (.30,-.18,-.70)),
 (52,-2.20,.025,-.04,.03,0, (.32,-.03,-.72)),
 (56,-2.20,0,.08,0,0, (.30,-.05,-.72))]
for frame,forward,height,lean,headtilt,knee,target in keys:
    scene.frame_set(frame)
    root.location=(0,forward,height);root.keyframe_insert(data_path="location",frame=frame)
    torso.rotation_euler=(lean,0,0);torso.keyframe_insert(data_path="rotation_euler",frame=frame)
    head.rotation_euler=(headtilt,0,0);head.keyframe_insert(data_path="rotation_euler",frame=frame)
    depth=max(0,-height);angle=math.acos(max(-1,min(1,(.66-depth)/.66))) if knee is None else knee
    for side in ("L","R"):
        for part,value in (("thigh",-angle),("shin",2*angle),("foot",angle)):
            p=rig.pose.bones[part+"."+side];p.rotation_euler=(value,0,0);p.keyframe_insert(data_path="rotation_euler",frame=frame)
    bpy.context.view_layer.update()
    for side,sgn in (("L",-1),("R",1)):
        p=rig.pose.bones["arm."+side];p.rotation_mode="QUATERNION";p.rotation_quaternion=(1,0,0,0)
        bpy.context.view_layer.update()
        current=(p.tail-p.head).normalized();desired=Vector((sgn*target[0],target[1],target[2])).normalized()
        basis=p.matrix.to_quaternion();p.rotation_quaternion=basis.inverted()@current.rotation_difference(desired)@basis
        p.keyframe_insert(data_path="rotation_quaternion",frame=frame)
scene.timeline_markers.clear();scene.timeline_markers.new("warning reference",frame=10);scene.timeline_markers.new("takeoff",frame=22);scene.timeline_markers.new("impact",frame=40)
# Correct ground penetration at each authored frame without changing horizontal trajectory.
dg=bpy.context.evaluated_depsgraph_get();samples=[]
for frame in range(1,57):
    scene.frame_set(frame);dg.update();mins=[]
    for o in soles:
        ev=o.evaluated_get(dg);mesh=ev.to_mesh();mins.append(min((ev.matrix_world@v.co).z for v in mesh.vertices));ev.to_mesh_clear()
    samples.append((frame,root.location.copy(),min(mins)))
for frame,loc,foot in samples:
    scene.frame_set(frame);root.location=loc;root.location.z+=max(0,(.022 if frame in (40,41) else .012)-foot);root.keyframe_insert(data_path="location",frame=frame)
scene.frame_set(40,subframe=.5);dg.update();middle=[]
for o in soles:
    ev=o.evaluated_get(dg);mesh=ev.to_mesh();middle.append(min((ev.matrix_world@v.co).z for v in mesh.vertices));ev.to_mesh_clear()
root.location.z+=max(0,.008-min(middle));root.keyframe_insert(data_path="location",frame=40.5)
scene.frame_set(1)
world=scene.world
if world is None:world=bpy.data.worlds.new("Preview World");scene.world=world
world.color=(.65,.65,.65)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));floor=bpy.context.object;floor.name="Preview Ground (not exported)"
mat=bpy.data.materials.new("Preview Grass");mat.diffuse_color=(.26,.39,.19,1);mat.use_nodes=True;mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.26,.39,.19,1);floor.data.materials.append(mat)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.data.energy=900;light.data.size=7
bpy.ops.object.camera_add(location=(0,-6.6,8.5));cam=bpy.context.object;target=Vector((0,-1.1,.75));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=5.8;scene.camera=cam
scene.render.engine="CYCLES";scene.cycles.samples=8;scene.render.resolution_x=480;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX"
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:obj.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH","ARMATURE"},axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=True,bake_anim_step=.5,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,bake_anim_force_startend_keying=True)
os.makedirs(os.path.join(out,"frames"),exist_ok=True)
for i,frame in enumerate(range(1,57,2)):
    scene.frame_set(frame);scene.render.filepath=os.path.join(out,"frames","frame_%03d.png"%i);bpy.ops.render.render(write_still=True)
camera=scene.camera;camera.location=(6,-2.2,3.0);target=Vector((0,-1.1,1.1));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.ortho_scale=6
for frame in (1,18,26,30,38,40,43,56):
    scene.frame_set(frame);scene.render.filepath=os.path.join(out,"side_%02d.png"%frame);bpy.ops.render.render(write_still=True)
print("IMPACT ANIMATION",out)




