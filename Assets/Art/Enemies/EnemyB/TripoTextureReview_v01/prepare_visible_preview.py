import bpy, os
from mathutils import Vector
folder=os.path.dirname(os.path.abspath(__file__))
mesh=next((o for o in bpy.context.scene.objects if o.type=='MESH'),None)
if mesh is None: raise RuntimeError('Model missing')
bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True);bpy.context.view_layer.objects.active=mesh
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.shading.type='MATERIAL'
        space.overlay.show_overlays=False
        space.region_3d.view_location=(0,0,0)
        space.region_3d.view_distance=2.4
        space.region_3d.view_rotation=Vector((3,-2,.6)).to_track_quat('Z','Y')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_TextureVisible_Review.blend'))
print('VISIBLE_PREVIEW_READY')
