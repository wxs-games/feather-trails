import bpy
print('VERSION',bpy.app.version_string)
print('SCENES',[(s.name,len(s.objects)) for s in bpy.data.scenes])
print('MATERIALS',[(m.name,[(n.name,n.type) for n in m.node_tree.nodes] if m.node_tree else []) for m in bpy.data.materials])
print('WORLDS',[(w.name,[(n.name,n.type) for n in w.node_tree.nodes] if w.node_tree else []) for w in bpy.data.worlds])
