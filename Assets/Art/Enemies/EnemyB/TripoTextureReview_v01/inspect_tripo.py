import bpy, os, json, math
from mathutils import Vector
folder=os.path.dirname(os.path.abspath(__file__))
source=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\tripo_convert_70d88a21-f628-4a3f-935b-347579ef848f\tripo_convert_70d88a21-f628-4a3f-935b-347579ef848f.fbx'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=source)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes: raise RuntimeError('No mesh')
deps=bpy.context.evaluated_depsgraph_get(); coords=[o.matrix_world@Vector(p) for o in meshes for p in o.bound_box]; low=Vector(tuple(min(p[i] for p in coords) for i in range(3))); high=Vector(tuple(max(p[i] for p in coords) for i in range(3))); center=(low+high)*.5; size=max(high-low)
report={'objects':[{'name':o.name,'verts':len(o.data.vertices),'faces':len(o.data.polygons),'uvs':[u.name for u in o.data.uv_layers],'materials':[m.name if m else None for m in o.data.materials]} for o in meshes], 'images':[{'name':i.name,'path':i.filepath,'exists':os.path.exists(bpy.path.abspath(i.filepath)),'size':list(i.size)} for i in bpy.data.images], 'materials':[{'name':m.name,'nodes':[{'name':n.name,'type':n.bl_idname,'image':n.image.name if n.bl_idname=='ShaderNodeTexImage' and n.image else None} for n in m.node_tree.nodes] if m.use_nodes else [],'links':[(l.from_node.name,l.to_node.name,l.to_socket.name) for l in m.node_tree.links] if m.use_nodes else []} for m in bpy.data.materials]}
with open(os.path.join(folder,'inspection.json'),'w',encoding='utf8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16;scene.render.resolution_x=scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
if scene.world is None: scene.world=bpy.data.worlds.new('Review World')
scene.world.color=(.3,.3,.3)
bpy.ops.object.light_add(type='AREA',location=center+Vector((size*1.3,-size*2,size*2)));bpy.context.object.data.energy=500*size*size;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=size*2
bpy.ops.object.camera_add();camera=bpy.context.object;scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=size*1.55
for direction,name in ((Vector((0,-3,0.5)),'front'),(Vector((2.2,-3,1)),'threequarter'),(Vector((0,3,.5)),'back')):
 camera.location=center+direction*size;camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler();scene.render.filepath=os.path.join(folder,name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_Original_Review.blend'))
print('REVIEW',json.dumps(report,ensure_ascii=False))
