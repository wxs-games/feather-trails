import bpy,os
bpy.ops.wm.open_mainfile(filepath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/UserBuffaloImpact_v04/UserBuffalo_Impact_v04.blend')
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get();shoes=[o for o in s.objects if o.type=='MESH' and o.name.startswith('Shoe sole')];rows=[]
for i in range(221):
 f=1+i*.25;s.frame_set(int(f),subframe=f%1);dg.update();vals=[]
 for o in shoes:
  e=o.evaluated_get(dg);m=e.to_mesh();vals.append(min((e.matrix_world@v.co).z for v in m.vertices));e.to_mesh_clear()
 rows.append((f,min(vals)))
print('samples',len(rows),'lowest',min(rows,key=lambda x:x[1]),'below_ground',[(f,round(z,4)) for f,z in rows if z<-.001])
with open(r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/UserBuffaloImpact_v04/subframe_check.txt','w',encoding='utf8') as out:out.write(str(rows))






