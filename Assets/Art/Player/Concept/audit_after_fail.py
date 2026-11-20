import bpy
print('scenes',[(s.name,len(s.objects)) for s in bpy.data.scenes if 'v03' in s.name or 'Animated' in s.name])
print('armatures',[(o.name,o.type) for o in bpy.data.objects if o.type=='ARMATURE'])
