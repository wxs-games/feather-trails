import bpy,os
from mathutils import Vector
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\OptimizedGorilla_v02\AnimationRepair_v01';bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'EnemyC_AnimationRepair_Test.blend'));s=bpy.context.scene;r=bpy.data.objects['Gorilla_Rig_Test'];o=bpy.data.objects['Gorilla_Retopology_Test'];pb=r.pose.bones['root'];r.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];s.frame_set(16)
def zmin():
 bpy.context.view_layer.update();ob=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ob.to_mesh();z=min((ob.matrix_world@v.co).z for v in me.vertices);ob.to_mesh_clear();return z
v=pb.location.copy();z=zmin();print('BASE',z,tuple(v))
for i in range(3):
 pb.location=v.copy();pb.location[i]+=.01;print('AXIS',i,zmin()-z)
pb.location=v
