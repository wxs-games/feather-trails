import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parent;out=root/'dismount_early_arms_v01';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Early_Arms_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_lean_v01/Pig_Dismount_Lean_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];names=[n+'.'+side for side in ('L','R') for n in ('upper_arm','forearm')]
base={}
for frame in range(1,61):
 s.frame_set(frame);bpy.context.view_layer.update();base[frame]={n:r.pose.bones[n].rotation_quaternion.copy() for n in names}
target=base[55];r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Early_Arms_Trial'
for frame in range(1,61):
 s.frame_set(frame);t=max(0,min(1,(frame-15)/8));t=t*t*(3-2*t)
 for name in names:
  b=r.pose.bones[name];b.rotation_mode='QUATERNION';b.rotation_quaternion=base[frame][name].slerp(target[name],t);b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));(out/'timing_check.json').write_text(json.dumps({'motion_start_frame':15,'lowering_start_frame':15,'lowering_complete_frame':23,'fps':30,'limitation':'Trial requires Unity visual and vehicle overlap verification.'},indent=2));print('SAVED',dest,flush=True)
