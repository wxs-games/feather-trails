import bpy
s=bpy.context.scene
print('mode=',bpy.context.mode,'filepath=',bpy.data.filepath,'dirty=',bpy.data.is_dirty,'mesh=',sum(o.type=='MESH' for o in s.objects),'armature=',sum(o.type=='ARMATURE' for o in s.objects),'active=',bpy.context.view_layer.objects.active.name if bpy.context.view_layer.objects.active else None)
print('body=',[(o.name,len(o.data.vertices),tuple(round(x,4) for x in o.location)) for o in s.objects if o.type=='MESH' and (o.name=='Jacket' or o.name.startswith('Suit lapel') or o.name.startswith('Shirt front'))])
