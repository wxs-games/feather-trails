import bpy
s=bpy.data.scenes.get('Player_Animated_v03_Final');r=next(o for o in s.objects if o.type=='ARMATURE' and 'Wing.L' in o.pose.bones)
for name in ['Wing.L','Wing.R']:
 p=r.pose.bones[name];m=p.matrix_basis.copy();p.rotation_mode='XYZ';p.matrix_basis=m
print('Wing rotation modes restored:',[(n,r.pose.bones[n].rotation_mode) for n in ['Wing.L','Wing.R']])
