import bpy, math
from mathutils import Vector
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\acafa871-7c51-4fa3-a933-a170f4678fcf.fbx')
o=next(x for x in bpy.context.scene.objects if x.type=='MESH');print('UV',[(u.name,len(u.data)) for u in o.data.uv_layers]);print('MATERIAL',[(m.name,[(n.type,n.image.name if n.type=='TEX_IMAGE' and n.image else '') for n in m.node_tree.nodes] if m.use_nodes else []) for m in o.data.materials]);
bpy.ops.object.camera_add(location=(0,-4,0));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.6;bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(0,-3,4));bpy.context.object.data.energy=1000;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=5
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.render.resolution_x=800;s.render.resolution_y=800;s.render.resolution_percentage=100;s.world.color=(.4,.4,.4);s.render.filepath=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\source_inspect.png';bpy.ops.render.render(write_still=True)
