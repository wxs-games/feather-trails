import bpy
for o in bpy.data.objects:
 if o.type=='ARMATURE':print('RIG',o.name,'scene', [s.name for s in bpy.data.scenes if o.name in s.objects], 'bones',len(o.data.bones),'mode',o.mode,'action',o.animation_data.action.name if o.animation_data and o.animation_data.action else None)
for a in bpy.data.actions:
 if a.name.startswith('Player_'):
  print('A',a.name,'slots',[(x.identifier,x.target_id_type) for x in a.slots])
  for l in a.layers:
   for st in l.strips:
    bag=st.channelbag(a.slots[0]); print('channels',len(bag.fcurves),[(f.data_path,len(f.keyframe_points)) for f in bag.fcurves[:4]])
