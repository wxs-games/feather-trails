import bpy, json, os

folder = os.path.dirname(os.path.abspath(__file__))
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for obj in meshes:
    obj.data.calc_loop_triangles()
data = {
    'file': bpy.data.filepath,
    'objects': [{'name': o.name, 'type': o.type, 'parent': o.parent.name if o.parent else None,
                 'triangles': len(o.data.loop_triangles) if o.type == 'MESH' else None,
                 'materials': [m.name if m else None for m in o.data.materials] if o.type == 'MESH' else [],
                 'modifiers': [m.type for m in o.modifiers],
                 'dimensions': list(o.dimensions), 'location': list(o.location),
                 'world_position': list(o.matrix_world.translation),
                 'vertex_groups': [g.name for g in o.vertex_groups]} for o in bpy.context.scene.objects],
    'materials': [{'name': m.name, 'color': list(m.diffuse_color), 'nodes': m.use_nodes} for m in bpy.data.materials],
    'actions': [{'name': a.name, 'frames': list(a.frame_range)} for a in bpy.data.actions],
    'triangles': sum(len(o.data.loop_triangles) for o in meshes),
}
with open(os.path.join(folder, 'model_inspection.json'), 'w', encoding='utf8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
print('INSPECTION', len(meshes), 'meshes', data['triangles'], 'triangles', len(data['actions']), 'actions')
