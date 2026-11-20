import bpy
from pathlib import Path
root=Path(__file__).resolve().parent;out=root/'dismount_arms_v02';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Arms_v02.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_arms_v01/Pig_Dismount_Arms_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Arms_Down_Fixed'
s.frame_set(59);poses={b.name:b.matrix_basis.copy() for b in r.pose.bones}
s.frame_set(60)
for b in r.pose.bones:
 b.matrix_basis=poses[b.name]
 for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(data_path=prop,frame=60,group=b.name)
s.frame_end=60;s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));print('FIXED',dest,flush=True)
