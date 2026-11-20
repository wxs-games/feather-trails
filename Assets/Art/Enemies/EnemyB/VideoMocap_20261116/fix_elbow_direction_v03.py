import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_Elbow_Trial_v02.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];r.animation_data.action=r.animation_data.action.copy()
# Forearm direction is authored in character space rather than assuming bone local X.
keys=[(1,(.12,-.10,-.65)),(25,(.15,-.25,-.50)),(43,(.15,-.35,-.42)),(53,(.12,-.65,.18)),(65,(.12,-.65,.40)),(95,(.12,-.65,.30)),(120,(.14,-.60,.05)),(130,(.15,-.40,-.40)),(138,(.15,-.35,-.46)),(162,(.12,-.12,-.65)),(169,(.12,-.10,-.65))]
for fr,target in keys:
 s.frame_set(fr)
 for side,sign in [('L',-1),('R',1)]:
  p=r.pose.bones['forearm.'+side];p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update()
  current=(p.tail-p.head).normalized();desired=Vector((sign*target[0],target[1],target[2])).normalized();basis=p.matrix.to_quaternion();p.rotation_quaternion=basis.inverted()@current.rotation_difference(desired)@basis;p.keyframe_insert(data_path='rotation_quaternion',frame=fr)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_Elbow_Direction_Trial_v03.blend'))
for fr in (1,43,65,95,138):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'elbow_v03_front_%03d.png'%fr);bpy.ops.render.render(write_still=True)
cam=s.camera;cam.location=(8,-.5,3.0);cam.rotation_euler=(Vector((0,0,1.6))-cam.location).to_track_quat('-Z','Y').to_euler()
for fr in (1,43,65,95,138):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'elbow_v03_side_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('FINISHED')
