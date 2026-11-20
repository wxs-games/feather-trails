import bpy,json,os
from mathutils import Vector
base=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyB\VideoMocap_20261116';bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_WeightsTest_v09.blend'),load_ui=False);s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];m=bpy.data.objects['Tripo_Buffalo_RigTrial'];dg=bpy.context.evaluated_depsgraph_get();s.frame_set(40);dg.update();ev=m.evaluated_get(dg);mesh=ev.to_mesh();bad=[]
for edge in m.data.edges:
 i,j=edge.vertices;rest=(m.data.vertices[i].co-m.data.vertices[j].co).length;posed=(mesh.vertices[i].co-mesh.vertices[j].co).length
 if rest>.005:bad.append((posed/rest,i,j,rest,posed))
for ratio,i,j,rest,posed in sorted(bad,reverse=True)[:15]:
 v=m.data.vertices[i];print('EDGE',round(ratio,2),i,j,'pos',tuple(round(x,2) for x in m.matrix_world@v.co),'weights',[(m.vertex_groups[g.group].name,round(g.weight,2)) for g in v.groups])
print('SUM_RANGE',min(sum(g.weight for g in v.groups) for v in m.data.vertices),max(sum(g.weight for g in v.groups) for v in m.data.vertices))
ev.to_mesh_clear()
