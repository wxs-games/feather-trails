import bpy,os,math,json
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_SideReference_Trial_v01.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];m=bpy.data.objects['Tripo_Buffalo_RigTrial'];r.animation_data.action=bpy.data.actions.new('Elbow_Binding_Test')
for p in r.pose.bones:p.rotation_mode='XYZ';p.rotation_euler=(0,0,0);p.location=(0,0,0)
bpy.context.view_layer.objects.active=r;r.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
for side,sign in [('L',-1),('R',1)]:
 a=r.data.edit_bones['arm.'+side];a.head=(sign*.83,.20,1.78);a.tail=(sign*1.02,.05,1.20)
 f=r.data.edit_bones.new('forearm.'+side);f.head=a.tail;f.tail=(sign*1.02,-.13,.98);f.parent=a;f.use_connect=True
 h=r.data.edit_bones.new('hand.'+side);h.head=f.tail;h.tail=(sign*1.09,-.11,.78);h.parent=f;h.use_connect=True
bpy.ops.object.mode_set(mode='OBJECT');T=r.matrix_world.inverted()@m.matrix_world;report={}
for side in ('L','R'):
 arm=m.vertex_groups['arm.'+side];fore=m.vertex_groups.new(name='forearm.'+side);hand=m.vertex_groups.new(name='hand.'+side);count=0
 for v in m.data.vertices:
  try:w=arm.weight(v.index)
  except RuntimeError:continue
  p=T@v.co;f=max(0,min(1,(1.34-p.z)/.28));h=max(0,min(1,(1.07-p.z)/.20));wa=w*(1-f);wf=w*f*(1-h);wh=w*f*h
  if wa>1e-6:arm.add([v.index],wa,'REPLACE')
  else:arm.remove([v.index])
  if wf>1e-6:fore.add([v.index],wf,'REPLACE')
  if wh>1e-6:hand.add([v.index],wh,'REPLACE')
  count+=1
 report[side]=count
for side in ('L','R'):
 p=r.pose.bones['forearm.'+side];p.rotation_mode='XYZ'
 for frame,angle in [(1,0),(20,.55),(40,1.0),(60,0)]:p.rotation_euler=(angle,0,0);p.keyframe_insert(data_path='rotation_euler',frame=frame)
s.frame_start=1;s.frame_end=60;s.render.fps=24;s.frame_set(1)
s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='TEXTURE';s.render.resolution_x=480;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
bpy.ops.object.camera_add(location=(8,-.3,3));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=4.7;s.camera=cam
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_ArmBinding_Test_v05.blend'))
for fr in (1,20,40,60):s.frame_set(fr);s.render.filepath=os.path.join(base,'arm_binding_v05_side_%03d.png'%fr);bpy.ops.render.render(write_still=True)
cam.location=(0,-8,3);cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler()
for fr in (1,20,40,60):s.frame_set(fr);s.render.filepath=os.path.join(base,'arm_binding_v05_front_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('ARM_VERTEX_COUNTS',report)
