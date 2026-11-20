"""Export evaluated gate geometry for Unity without modifying the source blend."""
import bpy, os, json, bmesh
from mathutils import Vector

out=os.path.dirname(os.path.abspath(__file__))
destination=os.path.join(out,'DesertGate_Skills_v02_Unity.fbx')
if os.path.exists(destination): raise RuntimeError('Export already exists; refusing to overwrite')
geo=bpy.data.collections.get('COL_Geo')
if geo is None: raise RuntimeError('COL_Geo missing')
deps=bpy.context.evaluated_depsgraph_get();by_material={};issues=[];triangles=0
for obj in geo.objects:
    if obj.type!='MESH': continue
    ev=obj.evaluated_get(deps)
    mesh=bpy.data.meshes.new_from_object(ev, depsgraph=deps)
    mesh.transform(obj.matrix_world)
    mesh.calc_loop_triangles();triangles+=len(mesh.loop_triangles)
    bm=bmesh.new();bm.from_mesh(mesh)
    bad=sum(1 for e in bm.edges if not e.is_manifold)
    loose=sum(1 for v in bm.verts if not v.link_edges)
    bm.free()
    if bad or loose:issues.append({'object':obj.name,'nonmanifold_edges':bad,'loose_vertices':loose})
    if len(mesh.materials)!=1 or mesh.materials[0] is None:raise RuntimeError('Expected exactly one material: '+obj.name)
    mat=mesh.materials[0]
    copy=bpy.data.objects.new('Export_'+obj.name,mesh);bpy.context.scene.collection.objects.link(copy)
    by_material.setdefault(mat.name,[]).append(copy)
if issues:raise RuntimeError('Geometry failed evaluated mesh validation: '+str(issues))
if triangles>8000:raise RuntimeError('Triangle budget exceeded: '+str(triangles))
joined=[]
for name,objects in by_material.items():
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    if len(objects)>1:bpy.ops.object.join()
    item=bpy.context.object;item.name='SM_Gate_'+name
    # Every export mesh shares the floor-centred origin.
    bpy.context.scene.cursor.location=(0,0,0)
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    tri=item.modifiers.new('Export triangulation','TRIANGULATE')
    bpy.ops.object.modifier_apply(modifier=tri.name)
    joined.append(item)
bpy.ops.object.select_all(action='DESELECT')
for obj in joined:obj.select_set(True)
bpy.context.view_layer.objects.active=joined[0]
bpy.ops.export_scene.fbx(filepath=destination,use_selection=True,object_types={'MESH'},
                         axis_forward='-Z',axis_up='Y',global_scale=1.0,
                         apply_unit_scale=True,add_leaf_bones=False,bake_anim=False,
                         path_mode='AUTO')
report={'source':'DesertGate_Skills_v02.blend','fbx':os.path.basename(destination),'evaluated_triangles':triangles,
        'export_meshes':len(joined),'materials':sorted(by_material),'evaluated_geometry_issues':issues,
        'units':'metres','fbx_global_scale':1.0,'forward':'-Z','up':'Y','collision':'Unity box colliders'}
with open(os.path.join(out,'DesertGate_Skills_v02_export_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,indent=2)
print('GATE_EXPORT',json.dumps(report,ensure_ascii=False))
