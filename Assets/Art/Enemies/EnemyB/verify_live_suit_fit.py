import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
body=bpy.data.objects['Jacket'];bvh=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
for obj in bpy.context.scene.objects:
 if obj.name.startswith(('Jacket front panel','Shirt front','Suit lapel','Shirt collar','Pocket flap')):
  vals=[]
  for v in obj.data.vertices:
   hit,normal,index,d=bvh.ray_cast(Vector((v.co.x,-3,v.co.z)),Vector((0,1,0)),6)
   if hit: vals.append(hit.y-v.co.y)
  print(obj.name,'vertices',len(obj.data.vertices),'offset',round(min(vals),4),round(max(vals),4))
print('current=',bpy.data.filepath,'dirty=',bpy.data.is_dirty)
