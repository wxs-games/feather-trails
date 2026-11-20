import bpy,json
s=bpy.data.scenes.get('Player_Animated_v03_Final');r=next(o for o in s.objects if o.type=='ARMATURE')
print('Actions',[(a.name,[(a.frame_start,a.frame_end)]) for a in bpy.data.actions if a.name.startswith('Player_')])
print('bound',sum(o.parent==r for o in s.objects),'visible_unbound',[(o.name,o.type) for o in s.objects if o.type in {'MESH','CURVE'} and not o.hide_render and o.parent!=r][:12])
