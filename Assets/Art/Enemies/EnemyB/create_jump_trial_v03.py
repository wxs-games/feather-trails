import bpy, os, math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
src=os.path.join(base,"DirectGameModel_v08","Buffalo_DirectGame_v08.blend")
out=os.path.join(base,"JumpAnimationTrial_v03");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_Jump_Trial_v03.blend")
fbx=os.path.join(out,"Buffalo_Jump_Trial_v03.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Trial already exists")
bpy.ops.wm.open_mainfile(filepath=src,load_ui=False)
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
if len(meshes)!=60:raise RuntimeError("Unexpected source mesh count")
bpy.ops.object.select_all(action="DESELECT")
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0))
rig=bpy.context.object;rig.name="BuffaloJump_Trial_Rig";arm=rig.data;arm.name="BuffaloJump_Skeleton"
for b in list(arm.edit_bones):arm.edit_bones.remove(b)
def bone(name,head,tail,parent=None):
    b=arm.edit_bones.new(name);b.head=head;b.tail=tail
    if parent:b.parent=arm.edit_bones[parent]
    return b
bone("root",(0,0,0),(0,1,0))
bone("torso",(0,0,.84),(0,0,1.92),"root")
bone("head",(0,0,1.92),(0,0,2.8),"torso")
for side,x in (("L",-.32),("R",.32)):
    bone("leg."+side,(x,0,.78),(x,0,.14),"root")
    sx=-1 if x<0 else 1
    bone("arm."+side,(sx*.58,0,1.78),(sx*.90,0,1.05),"torso")
bpy.ops.object.mode_set(mode="OBJECT")
for obj in meshes:
    center=sum((obj.matrix_world@Vector(v) for v in obj.bound_box),Vector())/8
    name=obj.name
    if center.z>=2.02:group="head"
    elif any(t in name for t in ("suit sleeve","White cuff","Closed hand","Knuckle")):group="arm.L" if center.x<0 else "arm.R"
    elif any(t in name for t in ("trouser leg","Leather shoe","Shoe sole")):group="leg.L" if center.x<0 else "leg.R"
    elif name=="Trousers":group="root"
    else:group="torso"
    obj.parent=rig
    vg=obj.vertex_groups.new(name=group);vg.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    mod=obj.modifiers.new("Trial rigid skin","ARMATURE");mod.object=rig

scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=49;scene.render.fps=30
rig.animation_data_create()
rig.animation_data.action=bpy.data.actions.new("Buffalo_Jump_Attack_Trial")
root=rig.pose.bones["root"];torso=rig.pose.bones["torso"];head=rig.pose.bones["head"]
for p in rig.pose.bones:p.rotation_mode="XYZ"
schedule=[
 # frame, forward -Y, height Z, torso lean, head lift, left/right arms, left/right legs
 (1, 0,0, 0,0, 0,0, 0,0),
 (10,0,0,.10,-.05, -.12,.12, 0,0),
 (19,0,0,.24,-.08, -.35,.35, 0,0),
 (22,-.08,.10,.31,-.10, -.55,.55, -.16,.16),
 (30,-1.05,1.10,.42,-.14, -.75,.75, .22,-.22),
 (38,-2.0,.32,.32,-.07, -.48,.48, .16,-.16),
 (41,-2.2,0,.18,-.04, -.30,.30, 0,0),
 (44,-2.2,0,.18,-.03, -.25,.25, 0,0),
 (49,-2.2,0,.08,0, -.08,.08, 0,0)]
for frame,forward,height,lean,headrot,al,ar,ll,lr in schedule:
    root.location=(0,forward,height);root.keyframe_insert(data_path="location",frame=frame)
    torso.location=(0,{10:-.06,19:-.14,44:-.10}.get(frame,0),0);torso.keyframe_insert(data_path="location",frame=frame)
    for name,values in (("torso",(lean,0,0)),("head",(headrot,0,0)),("arm.L",(al,0,0)),("arm.R",(-ar,0,0)),("leg.L",(ll,0,0)),("leg.R",(lr,0,0))):
        p=rig.pose.bones[name];p.rotation_euler=values;p.keyframe_insert(data_path="rotation_euler",frame=frame)
scene.timeline_markers.new("warning_start (animation reference)",frame=11)
scene.timeline_markers.new("takeoff",frame=22);scene.timeline_markers.new("land",frame=41)
scene.frame_set(1)
world=scene.world
if world is None:world=bpy.data.worlds.new("Preview World");scene.world=world
world.color=(.65,.65,.65)
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.015));floor=bpy.context.object;floor.name="Preview Ground (not exported)"
mat=bpy.data.materials.new("Preview Grass");mat.diffuse_color=(.26,.39,.19,1);mat.use_nodes=True;mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.26,.39,.19,1);floor.data.materials.append(mat)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.name="Preview Light (not exported)";light.data.energy=900;light.data.size=7
bpy.ops.object.camera_add(location=(0,-6.6,8.5));cam=bpy.context.object;cam.name="TopDown Preview Camera (not exported)";target=Vector((0,-1.1,.75));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=5.8;scene.camera=cam
scene.render.engine="CYCLES";scene.cycles.samples=8;scene.render.resolution_x=480;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX"
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:obj.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH","ARMATURE"},axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=False,bake_anim_force_startend_keying=True)
os.makedirs(os.path.join(out,"frames"),exist_ok=True)
for i,frame in enumerate(range(1,50,2)):
    scene.frame_set(frame);scene.render.filepath=os.path.join(out,"frames","frame_%03d.png"%i);bpy.ops.render.render(write_still=True)
with open(os.path.join(out,"trial_info.txt"),"w",encoding="utf8") as f:
    f.write("fps=30\nframes=1-49\nwarning_reference=11\ntakeoff=22\nland=41\nrig=7 bones, per-object rigid test weights\npreview_only=true\n")
print("ANIMATION TRIAL",out)


