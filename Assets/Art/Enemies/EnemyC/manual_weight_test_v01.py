import bpy,math,os
from mathutils import Vector
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\ExtractedGorilla_v02';bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'gorilla_rig_test.blend'));o=bpy.data.objects['Gorilla_Low_Prototype'];rig=bpy.data.objects['Gorilla_Rig_Test'];bones=[b for b in rig.data.bones if b.use_deform];segments=[(b.name,rig.matrix_world@b.head_local,rig.matrix_world@b.tail_local) for b in bones]
for v in o.data.vertices:
 pt=o.matrix_world@v.co; vals=[]
 for name,a,b in segments:
  d=b-a;t=max(0,min(1,(pt-a).dot(d)/d.length_squared));dist=(pt-(a+t*d)).length;vals.append((dist,name))
 vals.sort();near=vals[:2]; weights=[1/(d+.015)**6 for d,n in near];total=sum(weights)
 for (_,n),w in zip(near,weights):o.vertex_groups[n].add([v.index],w/total,'REPLACE')
print('weighted',sum(1 for v in o.data.vertices if v.groups),'total',len(o.data.vertices),flush=True);bpy.context.scene.frame_set(13);bpy.context.scene.render.filepath=os.path.join(p,'throw_manual_weight_test.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(p,'gorilla_manual_weight_test.blend'));print('saved')
