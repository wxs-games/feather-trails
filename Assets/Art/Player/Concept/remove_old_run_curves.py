import bpy
s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');a=bpy.data.actions['Player_Run'];bag=a.layers[0].strips[0].channelbag(a.slots[0])
for f in list(bag.fcurves):
 if 'Foot.L' in f.data_path or 'Foot.R' in f.data_path:
  if f.array_index==0:bag.fcurves.remove(f)
print('removed old ankle local-X curves')
