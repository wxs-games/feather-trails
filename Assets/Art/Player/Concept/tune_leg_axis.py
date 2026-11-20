import bpy,os,math
from mathutils import Vector
p=CONCEPT_OUTPUT_DIR;s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');a=bpy.data.actions['Player_Run'];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0] if a.slots else None
bag=a.layers[0].strips[0].channelbag(r.animation_data.action_slot)
for f in list(bag.fcurves):
 if 'Leg.L' in f.data_path or 'Leg.R' in f.data_path:
  if f.array_index==0:bag.fcurves.remove(f)
for bn in ['Leg.L','Leg.R']:
 for frame in range(1,32):
  phase=math.sin((frame-1)/30*math.tau)*(1 if bn.endswith('L') else -1)
  pose=r.pose.bones[bn];pose.rotation_mode='XYZ';pose.rotation_euler=(0,0,.22*phase);pose.keyframe_insert('rotation_euler',frame=frame,group=bn)
s.frame_set(9);s.render.filepath=os.path.join(p,'Player_Run_Preview.png');bpy.ops.render.render(write_still=True,scene=s.name);print('leg axis updated')
