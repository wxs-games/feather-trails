import bpy
s=bpy.context.scene;r=bpy.data.objects.get('Player_Rig');print('scene',s.name,'rig',bool(r),'bones',len(r.data.bones) if r else 0)
for a in bpy.data.actions:
 if a.name.startswith('Player_'):
  print('ACTION',a.name,'slots',[(x.identifier,x.target_id_type) for x in a.slots],'layers',[(l.name,len(l.strips)) for l in a.layers], 'anim',r.animation_data.action.name if r.animation_data and r.animation_data.action else None)
  for l in a.layers:
   for st in l.strips:
    print('STRIP',st.type,dir(st))
    if hasattr(st,'channelbag'):print('bag',st.channelbag(a.slots[0]) if a.slots else None)
