import bpy, os, math
folder=os.path.dirname(os.path.abspath(__file__))
rig=bpy.data.objects.get('BuffaloJump_Trial_Rig'); model=bpy.data.objects.get('Tripo_Buffalo_RigTrial')
if not rig or not model:raise RuntimeError('Missing rig or model')
jump=rig.animation_data.action
run=bpy.data.actions.new('Buffalo_Run_Trial')
rig.animation_data.action=run
for pose in rig.pose.bones:
 pose.rotation_mode='XYZ';pose.location=(0,0,0);pose.rotation_euler=(0,0,0)
for frame,phase in ((1,0),(5,math.pi/2),(9,math.pi),(13,math.pi*1.5),(17,math.tau)):
 s=math.sin(phase); lift=abs(math.sin(phase))
 values={'torso':(.045,0,.04*s),'head':(-.025,0,-.02*s),'arm.L':(-.35*s,0,-.08),'arm.R':(.35*s,0,.08),'thigh.L':(.40*s,0,0),'thigh.R':(-.40*s,0,0),'shin.L':(max(0,-s)*.35,0,0),'shin.R':(max(0,s)*.35,0,0),'foot.L':(-max(0,-s)*.15,0,0),'foot.R':(-max(0,s)*.15,0,0)}
 for name,rotation in values.items():
  bone=rig.pose.bones.get(name)
  if bone:bone.rotation_euler=rotation;bone.keyframe_insert(data_path='rotation_euler',frame=frame)
 root=rig.pose.bones.get('root')
 if root:root.location=(0,0,.035*lift);root.keyframe_insert(data_path='location',frame=frame)
run.use_fake_user=True;jump.use_fake_user=True
scene=bpy.context.scene;scene.frame_set(1);rig.animation_data.action=jump
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_Buffalo_AnimationTrial_v02.blend'))
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);model.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.fbx(filepath=os.path.join(folder,'Tripo_Buffalo_AnimationTrial_v02.fbx'),use_selection=True,object_types={'MESH','ARMATURE'},axis_forward='-Z',axis_up='Y',apply_scale_options='FBX_SCALE_ALL',add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,path_mode='COPY',embed_textures=True)
rig.animation_data.action=run
for frame in (1,5,9,13):
 scene.frame_set(frame);scene.render.filepath=os.path.join(folder,'run_%02d.png'%frame);bpy.ops.render.render(write_still=True)
print('EXPORTED',jump.name,run.name)
