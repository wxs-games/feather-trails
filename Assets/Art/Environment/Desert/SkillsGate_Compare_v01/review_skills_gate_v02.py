import bpy, os, json, math
from mathutils import Vector
from collections import Counter

out=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
cam=scene.camera
cam.location=(0,-16,4.8)
cam.rotation_euler=(Vector((0,0,2.6))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=8.3
scene.render.filepath=os.path.join(out,'DesertGate_Skills_v02_front.png')
scene.cycles.samples=20
bpy.ops.render.render(write_still=True)
geo=bpy.data.collections['COL_Geo'];stats={};non_manifold=[]
for obj in geo.objects:
    if obj.type!='MESH':continue
    edge_use=Counter()
    for poly in obj.data.polygons:
        for edge in poly.edge_keys: edge_use[tuple(sorted(edge))]+=1
    if any(n!=2 for n in edge_use.values()): non_manifold.append(obj.name)
    stats[obj.name]={'vertices':len(obj.data.vertices),'faces':len(obj.data.polygons),'modifiers':[m.type for m in obj.modifiers]}
data={'objects':len(stats),'non_manifold_base_meshes':non_manifold,'note':'Banner base is intentionally an open sheet with Solidify; other objects should be closed.', 'items':stats}
with open(os.path.join(out,'DesertGate_Skills_v02_topology.json'),'w',encoding='utf-8') as f:json.dump(data,f,indent=2)
print('REVIEW_NONMANIFOLD',non_manifold)
