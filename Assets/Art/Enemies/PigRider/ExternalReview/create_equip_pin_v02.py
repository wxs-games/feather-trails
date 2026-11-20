import bpy,json
from pathlib import Path
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parent;out=root/'equip_pin_trial_v02';out.mkdir(exist_ok=True);dest=out/'Pig_Equip_Pin_Trial_v02.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_early_arms_v01/Pig_Dismount_Early_Arms_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];s.frame_set(60);bpy.context.view_layer.update();standing={b.name:b.matrix_basis.copy() for b in r.pose.bones};action=bpy.data.actions.new('Equip_RollingPin_Trial');action.use_fake_user=True;r.animation_data.action=action
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
for f in range(1,23):
 s.frame_set(f)
 for b in r.pose.bones:b.matrix_basis=standing[b.name]
 reach=smooth((f-1)/8)*(1-smooth((f-11)/10))
 for name in ('upper_arm.R','forearm.R'):
  b=r.pose.bones[name];bpy.context.view_layer.update();world=r.matrix_world@b.matrix;direction=(r.matrix_world.to_3x3()@(b.tail-b.head)).normalized();desired=Vector((.95,.15,-.30)).normalized();q=Quaternion().slerp(direction.rotation_difference(desired),reach);pose=(q@world.to_quaternion()).to_matrix().to_4x4();pose.translation=world.translation;b.matrix=r.matrix_world.inverted()@pose;b.rotation_mode='QUATERNION'
 for b in r.pose.bones:
  for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(data_path=prop,frame=f,group=b.name)
s.frame_start=1;s.frame_end=22;s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));(out/'equip_info.json').write_text(json.dumps({'action':action.name,'frames':[1,22],'fps':30,'peak_reach_frame':9,'notes':'Trial arm reach; weapon transfer handled as a separate object in Unity preview.'},indent=2));print('EQUIP',dest,flush=True)

