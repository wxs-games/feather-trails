import bpy, json, os, math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
src=os.path.abspath(os.path.join(base,'..','UserBlenderJumpPreview_v01','UserBuffalo_Jump_v01.blend'))
with open(os.path.join(base,'pose_landmarks.json'),encoding='utf8') as f: data=json.load(f)
bpy.ops.wm.open_mainfile(filepath=src,load_ui=False)
scene=bpy.context.scene;rig=bpy.data.objects['BuffaloJump_Trial_Rig']
meshes=[o for o in scene.objects if o.type=='MESH' and o.parent==rig]
rig.animation_data.action=bpy.data.actions.new('VideoPose_Experimental')
for p in rig.pose.bones:p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);p.location=(0,0,0)
frames=data['frames'];scene.frame_start=1;scene.frame_end=len(frames);scene.render.fps=24
basefoot=sum(frames[0]['image'][i][1] for i in (27,28))/2
# Shoulder and elbow screen directions drive arms. Frontal depth is not observable.
def target_direction(lm,a,b):
 x=lm[b][0]-lm[a][0];z=lm[a][1]-lm[b][1];return Vector((x,0,z)).normalized()
def aim(p,desired):
 p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();current=(p.tail-p.head).normalized();basis=p.matrix.to_quaternion();p.rotation_quaternion=basis.inverted() @ current.rotation_difference(desired) @ basis
for row in frames:
 frame=row['frame']+1;lm=row['image']
 if not lm:continue
 scene.frame_set(frame)
 foot=sum(lm[i][1] for i in (27,28))/2
 lift=max(0,min(1.3,(basefoot-foot)*4.3))
 root=rig.pose.bones['root'];root.location=(0,0,lift);root.keyframe_insert(data_path='location',frame=frame)
 # Symmetric estimated compression; front view cannot determine knee depth.
 sh=(lm[11][1]+lm[12][1])/2; hip=(lm[23][1]+lm[24][1])/2
 ratio=max(.0,min(1.,(.34-(hip-sh))/.16));bend=ratio*.60
 for side in ('L','R'):
  for part,value in (('thigh',-bend),('shin',2*bend),('foot',-bend)):
   p=rig.pose.bones[part+'.'+side];p.rotation_mode='XYZ';p.rotation_euler=(value,0,0);p.keyframe_insert(data_path='rotation_euler',frame=frame)
 for side,shoulder,elbow,wrist in [('L',12,14,16),('R',11,13,15)]:
  p=rig.pose.bones['arm.'+side];aim(p,target_direction(lm,shoulder,elbow));p.keyframe_insert(data_path='rotation_quaternion',frame=frame)
scene.frame_set(1)
world=scene.world or bpy.data.worlds.new('Preview World');scene.world=world;world.color=(.6,.6,.6)
bpy.ops.object.camera_add(location=(0,-8,3));cam=bpy.context.object;cam.name='Preview Camera';cam.rotation_euler=(Vector((0,0,1.3))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=6.0;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(1,-5,7));bpy.context.object.data.energy=900;bpy.context.object.data.size=6
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=400;scene.render.resolution_y=400;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Buffalo_VideoPose_Experimental.blend'))
for frame in (1,48,84,132,180,205,240):
 scene.frame_set(frame);scene.render.filepath=os.path.join(base,'preview_%03d.png'%frame);bpy.ops.render.render(write_still=True)
print('POSE PREVIEW CREATED',scene.frame_end)


