import bpy, math, os
from mathutils import Vector
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\OptimizedGorilla_v02'; out=os.path.join(p,'AnimationDraft_v01');os.makedirs(out,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'gorilla_rig_binding_test.blend'));rig=bpy.data.objects['Gorilla_Rig_Test'];mesh=bpy.data.objects['Gorilla_Retopology_Test'];sc=bpy.context.scene;sc.render.fps=30
poses={
'Idle':[(1,{}),(16,{'spine':(.045,0,0),'head':(-.025,0,0)}),(31,{})],
'Move':[(1,{'thigh.L':(.35,0,0),'thigh.R':(-.35,0,0),'upper_arm.L':(-.18,0,0),'upper_arm.R':(.18,0,0)}),(9,{'thigh.L':(0,0,0),'thigh.R':(0,0,0)}),(16,{'thigh.L':(-.35,0,0),'thigh.R':(.35,0,0),'upper_arm.L':(.18,0,0),'upper_arm.R':(-.18,0,0)}),(24,{'thigh.L':(0,0,0),'thigh.R':(0,0,0)}),(31,{'thigh.L':(.35,0,0),'thigh.R':(-.35,0,0),'upper_arm.L':(-.18,0,0),'upper_arm.R':(.18,0,0)})],
'Throw':[(1,{}),(9,{'spine':(0,0,-.16),'upper_arm.R':(0,-.55,0),'forearm.R':(-.8,0,0)}),(17,{'spine':(0,0,.18),'upper_arm.R':(.55,-.9,0),'forearm.R':(-.12,0,0)}),(25,{})],
'Hurt':[(1,{}),(5,{'spine':(-.22,0,0),'head':(.15,0,0),'upper_arm.L':(0,0,.15),'upper_arm.R':(0,0,-.15)}),(16,{})],
'Die':[(1,{}),(12,{'root':(.3,0,0),'spine':(.18,0,0)}),(26,{'root':(1.15,0,0),'spine':(.25,0,0)}),(35,{'root':(1.15,0,0),'spine':(.25,0,0)})]}
for name,keys in poses.items():
 rig.animation_data_clear();rig.animation_data_create();act=bpy.data.actions.new('EnemyC_'+name+'_Draft');act.use_fake_user=True;rig.animation_data.action=act
 for frame,rot in keys:
  for pb in rig.pose.bones:
   pb.rotation_mode='XYZ';pb.rotation_euler=rot.get(pb.name,(0,0,0));pb.keyframe_insert(data_path='rotation_euler',frame=frame,group=pb.name)
 print(name,'frames',keys[-1][0],flush=True)
rig.animation_data.action=bpy.data.actions['EnemyC_Throw_Draft'];sc.frame_end=25;sc.frame_set(17);sc.render.filepath=os.path.join(out,'throw_peak.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];sc.frame_end=31;sc.frame_set(16);sc.render.filepath=os.path.join(out,'move_peak.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Die_Draft'];sc.frame_end=35;sc.frame_set(26);sc.render.filepath=os.path.join(out,'die_peak.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Idle_Draft'];sc.frame_end=31;sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'EnemyC_Animation_Draft.blend'));print('SAVED')
