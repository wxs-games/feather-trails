import bpy
s=bpy.data.scenes['Player_Animated_v03'];bpy.context.window.scene=s
r=bpy.data.objects['Player_Rig'];r.select_set(True);bpy.context.view_layer.objects.active=r
bpy.ops.object.mode_set(mode='OBJECT')
print('scene',bpy.context.scene.name,'mode',r.mode,'objects',len(s.objects))
