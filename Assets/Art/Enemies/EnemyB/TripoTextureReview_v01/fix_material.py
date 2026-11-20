import bpy,os
from mathutils import Vector
folder=os.path.dirname(os.path.abspath(__file__))
scene=bpy.context.scene
for mat in bpy.data.materials:
    if not mat.use_nodes: continue
    for node in mat.node_tree.nodes:
        if node.bl_idname != 'ShaderNodeNormalMap' or node.inputs['Color'].is_linked: continue
        for link in list(node.outputs['Normal'].links): mat.node_tree.links.remove(link)
for image in bpy.data.images:
    if image.source=='FILE' and not image.packed_file: image.pack()
objs=[o for o in scene.objects if o.type=='MESH']; pts=[o.matrix_world@Vector(p) for o in objs for p in o.bound_box]; low=Vector(tuple(min(p[i] for p in pts) for i in range(3))); high=Vector(tuple(max(p[i] for p in pts) for i in range(3))); center=(low+high)*.5; size=max(high-low)
camera=scene.camera
for direction,name in ((Vector((3,0,.35)),'fixed_front'),(Vector((3,-2.2,.65)),'fixed_threequarter')):
 camera.location=center+direction*size;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(folder,name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_Material_Review_Packed.blend'))
print('Material fixed and images packed')
