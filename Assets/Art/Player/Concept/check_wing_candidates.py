import bpy
s=bpy.data.scenes.get('Player_Animated_v03_Final');r=next(o for o in s.objects if o.type=='ARMATURE' and 'Wing.L' in o.pose.bones)
w=[o for o in s.objects if o.type=='MESH' and o.parent==r and o.parent_bone in {'Wing.L','Wing.R'} and o.name.startswith('Wing_') and not o.hide_render]
t=[o for o in s.objects if o.type=='MESH' and o.parent==r and o.name.startswith('Flat_CanvasStrap_') and not o.hide_render]
print('WINGS',[(o.name,o.parent_bone) for o in w]);print('STRAPS',[(o.name,o.parent_bone) for o in t]);print('mode',[(n,r.pose.bones[n].rotation_mode) for n in ['Wing.L','Wing.R']])
