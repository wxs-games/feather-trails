import bpy,os,json
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(base,'pose_true_side_landmarks.json'),encoding='utf8') as f:frames=json.load(f)['frames']
bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_Elbow_Trial_v02.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];r.animation_data.action=r.animation_data.action.copy()
# Clear prior shoulder and elbow curves so the new tracking is the only arm input.
a=r.animation_data.action
curves=a.layers[0].strips[0].channelbags[0].fcurves
for curve in list(curves):
 if 'pose.bones["arm.' in curve.data_path or 'pose.bones["forearm.' in curve.data_path:curves.remove(curve)
def aim(p,d,frame):
 p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();current=(p.tail-p.head).normalized();basis=p.matrix.to_quaternion();p.rotation_quaternion=basis.inverted()@current.rotation_difference(d.normalized())@basis;p.keyframe_insert(data_path='rotation_quaternion',frame=frame)
def target(lm,i,j,side):
 dx=lm[j][0]-lm[i][0];dy=lm[j][1]-lm[i][1];return Vector((side*.045,-dx,-dy))
last=None
for frame in range(1,170,2):
 idx=round((frame-1)*240/168);lm=frames[idx]['image']
 if lm is None:continue
 s.frame_set(frame)
 # In profile the near arm is visible; mirror its planar motion to the far arm.
 for side,sgn in [('L',-1),('R',1)]:
  upper=r.pose.bones['arm.'+side];fore=r.pose.bones['forearm.'+side]
  aim(upper,target(lm,12,14,sgn),frame);aim(fore,target(lm,14,16,sgn),frame)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_TrueSide_ArmTrial_v04.blend'))
cam=s.camera;cam.location=(8,-.5,3);cam.rotation_euler=(Vector((0,0,1.6))-cam.location).to_track_quat('-Z','Y').to_euler()
for fr in (1,35,55,70,95,125,145,168):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'true_side_v04_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('DONE')

