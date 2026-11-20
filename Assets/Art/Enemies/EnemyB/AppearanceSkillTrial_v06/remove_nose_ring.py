import bpy, os
folder = os.path.dirname(os.path.abspath(__file__))
ring = bpy.data.objects.get('SM_NoseRing_Head')
if ring is None:
    raise RuntimeError('Nose ring not found; source file may differ')
bpy.data.objects.remove(ring, do_unlink=True)
scene = bpy.context.scene
scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, 'Buffalo_Clothing_NoRing_v06.blend'))
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(folder, 'no_ring_preview.png')
bpy.ops.render.render(write_still=True)
print('NO_RING_SAVED', len(bpy.data.actions), 'actions')
