# -*- coding: utf-8 -*-
# 合并三个装饰模型到一个展示场景，供用户在 Blender 中查看
import bpy, math, os

root = os.path.dirname(os.path.abspath(__file__))

def import_at(filepath, offset_x):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.blend(filepath=os.path.join(root, filepath), directory=os.path.join(root, filepath) + '/', files=[{'name': 'Object'}])
    # 上面的目录式导入可能不稳定，改用 link 方式
    return before

# 简化：直接 append 整个场景对象
def append_object(blend_name, offset_x):
    filepath = os.path.join(root, blend_name)
    names_before = set(o.name for o in bpy.data.objects)
    with bpy.data.libraries.load(filepath, link=False) as (data_from, data_to):
        data_to.objects = [n for n in data_from.objects if n.startswith('env_')]
    new_objs = [o for o in bpy.data.objects if o.name not in names_before and o.type == 'MESH']
    for o in new_objs:
        o.location.x += offset_x
    return new_objs

bpy.ops.wm.read_homefile(use_empty=True)
all_objs = []
all_objs += append_object('env_ch01_grass_tuft_v02.blend', -1.2)
all_objs += append_object('env_ch01_flower_v02.blend', 0.0)
all_objs += append_object('env_ch01_rock_v01.blend', 1.2)

# 地面参考平面
bpy.ops.mesh.primitive_plane_add(size=8, location=(0, 0, -0.001))
plane = bpy.context.active_object
plane.name = 'ReferencePlane'

print('SHOWCASE_DONE objects=%d' % len(all_objs))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(root, 'props_showcase.blend'))
print('SAVED props_showcase.blend')
