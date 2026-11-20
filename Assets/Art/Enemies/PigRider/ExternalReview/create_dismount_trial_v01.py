import bpy, math
from pathlib import Path
from mathutils import Vector, Quaternion
root=Path(__file__).resolve().parent
out=root/'dismount_trial_v01';out.mkdir(exist_ok=True)
dest=out/'Pig_Dismount_Trial_v01.blend'
if dest.exists(): raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'rider_grip_states_v01/Pig_Rider_Grip_States_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh']
release=bpy.data.actions['Dismount_Release_Hands'];r.animation_data.action=release
poses={}
for f in range(1,22):
 s.frame_set(f);bpy.context.view_layer.update();poses[f]={b.name:b.matrix_basis.copy() for b in r.pose.bones}
clip=bpy.data.actions.new('Dismount_Jump_Trial');clip.use_fake_user=True;r.animation_data.action=clip
for f in range(1,61):
 source=min(f,21)
 for b in r.pose.bones:b.matrix_basis=poses[source][b.name]
 # Shift to the rider's left, rise, then descend; keep vehicle independent.
 t=max(0,min(1,(f-15)/35));e=t*t*(3-2*t);height=.26*math.sin(math.pi*t)
 b=r.pose.bones['root'];b.location+=Vector((-.95*e,0,height-.45*e))
 for side in ('L','R'):
  b=r.pose.bones['upper_leg.'+side];b.rotation_mode='QUATERNION';b.rotation_quaternion=b.rotation_quaternion.slerp(Quaternion(),e)
  b=r.pose.bones['lower_leg.'+side];b.rotation_mode='QUATERNION';b.rotation_quaternion=b.rotation_quaternion.slerp(Quaternion(),e)
 for b in r.pose.bones:
  b.keyframe_insert(data_path='location',frame=f,group=b.name)
  b.keyframe_insert(data_path='rotation_quaternion',frame=f,group=b.name)
  b.keyframe_insert(data_path='scale',frame=f,group=b.name)
s.frame_start=1;s.frame_end=59;s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
print('TRIAL',dest,flush=True)
