import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v04/Buffalo_Jump_Trial_v04.blend')
r=bpy.data.objects['BuffaloJump_Trial_Rig'];s=bpy.context.scene
for f in [1,10,19,30,41,44]:
 s.frame_set(f);print('FRAME',f)
 for n in ['root','thigh.L','shin.L','foot.L']:
  b=r.pose.bones[n];print(n,'head',tuple(round(v,3) for v in b.head),'tail',tuple(round(v,3) for v in b.tail),'rot',tuple(round(v,3) for v in b.rotation_euler))
