import bpy
print('filepath=',bpy.data.filepath or '(未保存的新文件)')
print('dirty=',bpy.data.is_dirty)
print('scene=',bpy.context.scene.name)
print('objects=',[(o.name,o.type) for o in bpy.context.scene.objects][:25])
