import bpy, math
from mathutils import Vector
exec(compile(open(r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props\create_props_lowpoly_v2_preview.py',encoding='utf-8-sig').read(),'preview','exec'))
bpy.ops.object.camera_add(location=(6,-11.5,5));cam=bpy.context.object;cam.rotation_euler=(Vector((3,-6.0,.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=3.8;bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(1,-7.5,6));bpy.context.object.data.energy=700;bpy.context.object.data.shape='DISK';bpy.context.object.data.size=6
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.render.resolution_x=1200;s.render.resolution_y=600;s.render.resolution_percentage=100;s.world.color=(.3,.3,.3);s.render.image_settings.file_format='PNG';s.render.filepath=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props\lowpoly_v2_preview.png';bpy.ops.render.render(write_still=True)
