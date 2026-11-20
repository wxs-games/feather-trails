import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v08/Buffalo_DirectGame_v08.blend')
for o in bpy.context.scene.objects:
 if o.type=='MESH':
  c=sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
  print(o.name, tuple(round(q,2) for q in c))
