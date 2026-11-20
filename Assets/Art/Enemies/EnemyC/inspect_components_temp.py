import bpy,bmesh
from collections import deque
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.fbx(filepath=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\acafa871-7c51-4fa3-a933-a170f4678fcf.fbx');o=next(o for o in bpy.context.scene.objects if o.type=='MESH');bm=bmesh.new();bm.from_mesh(o.data);unseen=set(bm.verts);cs=[]
while unseen:
 v=unseen.pop();stack=[v];vs=[v]
 while stack:
  v=stack.pop()
  for e in v.link_edges:
   n=e.other_vert(v)
   if n in unseen:unseen.remove(n);stack.append(n);vs.append(n)
 if len(vs)>50:
  pts=[o.matrix_world@v.co for v in vs];cs.append((len(vs),[(round(min(p[i] for p in pts),3),round(max(p[i] for p in pts),3)) for i in range(3)]))
print('COMPONENTS',sorted(cs,reverse=True)[:30]);print('TOTAL',len(cs))
