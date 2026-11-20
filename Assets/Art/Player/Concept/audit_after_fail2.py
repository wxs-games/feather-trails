import bpy
r=bpy.data.objects.get('Player_Rig'); print('mode',r.mode,'active',bpy.context.view_layer.objects.active.name if bpy.context.view_layer.objects.active else None,'ctxscene',bpy.context.scene.name); print('bones',[b.name for b in r.data.bones]);print('edit',list(r.data.edit_bones.keys()) if r.mode=='EDIT' else '')
