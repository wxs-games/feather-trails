import bpy
p=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v09/Buffalo_Jump_Trial_v09.blend';bpy.ops.wm.open_mainfile(filepath=p);rig=bpy.data.objects['BuffaloJump_Trial_Rig'];print('bones',len(rig.data.bones))
for side in ('L','R'):
 o=bpy.data.objects[side+' trouser leg'];a=o.vertex_groups['thigh.'+side];b=o.vertex_groups['shin.'+side];mixed=0
 for v in o.data.vertices:
  ws={x.group:x.weight for x in v.groups}
  if ws.get(a.index,0)>1e-5 and ws.get(b.index,0)>1e-5:mixed+=1
 print(side,'vertices',len(o.data.vertices),'mixed',mixed)


