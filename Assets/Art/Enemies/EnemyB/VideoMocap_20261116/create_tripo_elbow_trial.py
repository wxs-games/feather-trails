import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_SideReference_Trial_v01.blend'),load_ui=False)
s=bpy.context.scene;rig=bpy.data.objects['BuffaloJump_Trial_Rig'];model=bpy.data.objects['Tripo_Buffalo_RigTrial'];rig.animation_data.action=rig.animation_data.action.copy();s.frame_set(1)
# Preserve the old skin weights, and split each arm smoothly across an elbow.
bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT'); info={}
for side in ('L','R'):
 arm=rig.data.edit_bones['arm.'+side];h=arm.head.copy();t=arm.tail.copy();mid=h.lerp(t,.51);arm.tail=mid
 fore=rig.data.edit_bones.new('forearm.'+side);fore.head=mid;fore.tail=t;fore.parent=arm;fore.use_connect=True;info[side]=(h,t)
bpy.ops.object.mode_set(mode='OBJECT')
to_rig=rig.matrix_world.inverted()@model.matrix_world
for side in ('L','R'):
 old=model.vertex_groups['arm.'+side];new=model.vertex_groups.get('forearm.'+side) or model.vertex_groups.new(name='forearm.'+side);h,t=info[side];axis=t-h
 for v in model.data.vertices:
  try:w=old.weight(v.index)
  except RuntimeError:continue
  u=((to_rig@v.co)-h).dot(axis)/axis.length_squared;fraction=max(0,min(1,(u-.38)/.28));neww=w*fraction
  if neww>.00001:new.add([v.index],neww,'REPLACE')
  remain=w-neww
  if remain>.00001:old.add([v.index],remain,'REPLACE')
  else:old.remove([v.index])
for side in ('L','R'):
 p=rig.pose.bones['forearm.'+side];p.rotation_mode='XYZ'
 for fr,angle in [(1,.12),(25,.28),(43,.55),(53,1.0),(65,1.05),(95,.88),(120,.63),(130,.40),(138,.62),(162,.20),(169,.12)]:
  p.rotation_euler=(angle,0,0);p.keyframe_insert(data_path='rotation_euler',frame=fr)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_Elbow_Trial_v02.blend'))
for fr in (1,43,65,95,138,162):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'tripo_elbow_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('NEW ELBOW RIG AND PREVIEW CREATED')
