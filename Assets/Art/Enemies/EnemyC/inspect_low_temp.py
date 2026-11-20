import bpy
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\ExtractedGorilla_v02\gorilla_low_bake_test.blend');o=bpy.data.objects['Gorilla_Low_Prototype'];p=[o.matrix_world@v.co for v in o.data.vertices];print('bounds',[(min(v[i] for v in p),max(v[i] for v in p)) for i in range(3)]);print('material',[(n.name,n.type) for n in o.active_material.node_tree.nodes]);print('groups',len(o.vertex_groups))
