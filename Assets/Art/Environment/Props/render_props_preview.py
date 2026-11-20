# -*- coding: utf-8 -*-
# 渲染装饰模型预览图：blender.exe -b -P render_props_preview.py
import bpy, os, math

root = os.path.dirname(os.path.abspath(__file__))

def render_preview(blend_name, out_name):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(root, blend_name))
    obj = None
    for o in bpy.data.objects:
        if o.type == 'MESH':
            obj = o
            break
    if obj is None:
        print('NO_MESH ' + blend_name)
        return
    # 清掉旧相机灯光
    for o in list(bpy.data.objects):
        if o.type in {'CAMERA', 'LIGHT'}:
            bpy.data.objects.remove(o, do_unlink=True)
    # 相机：45° 俯视对准物体
    cam_data = bpy.data.cameras.new('Cam')
    cam_data.type = 'ORTHO'
    cam_data.ortho_scale = 1.2
    cam = bpy.data.objects.new('Cam', cam_data)
    bpy.context.collection.objects.link(cam)
    cam.location = (0.9, -0.9, 0.9)
    direction = obj.location - cam.location
    cam.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = cam
    light_data = bpy.data.lights.new('Sun', type='SUN')
    light_data.energy = 3.0
    light = bpy.data.objects.new('Sun', light_data)
    bpy.context.collection.objects.link(light)
    light.location = (1.0, -1.0, 2.0)
    light.rotation_euler = (math.radians(30), math.radians(-20), math.radians(30))
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.light = 'STUDIO'
    scene.display.shading.color_type = 'MATERIAL'
    scene.render.resolution_x = 800
    scene.render.resolution_y = 800
    scene.render.filepath = os.path.join(root, out_name)
    bpy.ops.render.render(write_still=True)
    print('PREVIEW_DONE ' + out_name)

render_preview('env_ch01_grass_tuft_v02.blend', 'preview_grass_tuft_v02.png')
render_preview('env_ch01_flower_v02.blend', 'preview_flower_v02.png')
render_preview('env_ch01_rock_v01.blend', 'preview_rock_v01.png')
print('ALL_PREVIEWS_DONE')
