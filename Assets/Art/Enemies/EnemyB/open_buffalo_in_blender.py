import bpy
from mathutils import Vector
path=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v05/Buffalo_DirectGame_v05.blend'
if bpy.data.is_dirty:
    raise RuntimeError('Current Blender document has unsaved changes')
bpy.ops.wm.open_mainfile(filepath=path, load_ui=False)
for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
        if area.type == 'VIEW_3D':
            space=area.spaces.active
            space.shading.type='SOLID'
            space.shading.color_type='MATERIAL'
            region=space.region_3d
            region.view_location=Vector((0,0,1.5))
            region.view_distance=6.0
            region.view_rotation=Vector((5,-8,4)).to_track_quat('Z','Y')
            area.tag_redraw()
print('opened=',bpy.data.filepath,'mesh_count=',sum(o.type=='MESH' for o in bpy.context.scene.objects))
