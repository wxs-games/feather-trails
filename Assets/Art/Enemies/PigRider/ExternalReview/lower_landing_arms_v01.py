import bpy,json
from pathlib import Path
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parent;out=root/'dismount_arms_v01';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Arms_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_landing_v01/Pig_Dismount_Landing_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Arms_Down_Trial'
for frame in range(1,60):
 s.frame_set(frame);t=max(0,min(1,(frame-30)/25));t=t*t*(3-2*t)
 for side,sign in [('L',-1),('R',1)]:
  for name,desired in [('upper_arm.'+side,Vector((.04,sign*.18,-.98))),('forearm.'+side,Vector((.04,sign*.10,-.99)))]:
   b=r.pose.bones[name];bpy.context.view_layer.update();world=r.matrix_world@b.matrix;direction=(r.matrix_world.to_3x3()@(b.tail-b.head)).normalized();q=Quaternion().slerp(direction.rotation_difference(desired.normalized()),t);rot=(q@world.to_quaternion()).to_matrix().to_4x4();rot.translation=world.translation;b.matrix=r.matrix_world.inverted()@rot;b.rotation_mode='QUATERNION';b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=b.name)
s.frame_set(59);bpy.context.view_layer.update();report={}
for side in ('L','R'):
 report[side]={n:list(r.matrix_world@r.pose.bones[n+'.'+side].tail) for n in ('upper_arm','forearm')}
s.cycles.samples=16;s.render.resolution_x=s.render.resolution_y=640;s.render.filepath=str(out/'landing_top.png');bpy.ops.render.render(write_still=True)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));(out/'arms_check.json').write_text(json.dumps(report,indent=2));print('ARMS',json.dumps(report),flush=True)
