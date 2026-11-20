import bpy
bpy.ops.wm.open_mainfile(filepath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v01/Buffalo_DirectGame_v01.blend')
for o in sorted([x for x in bpy.context.scene.objects if x.type=='MESH'],key=lambda o:len(o.data.polygons),reverse=True)[:12]:
 o.data.calc_loop_triangles();print(o.name,len(o.data.loop_triangles))
