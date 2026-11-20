import bpy,os,json,math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ArmWeights_Graph_v10.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];r.animation_data.action=r.animation_data.action.copy();a=r.animation_data.action;curves=a.layers[0].strips[0].channelbags[0].fcurves
with bpy.data.libraries.load(os.path.join(base,'Tripo_SideReference_Trial_v01.blend'),link=False) as (src,dst):dst.actions=[n for n in src.actions if n.startswith('Video_Reference_Jump_ArtistAdjusted')][:1]
src=dst.actions[0];sourcecurves=src.layers[0].strips[0].channelbags[0].fcurves
mapping=[(1,1),(43,48),(53,61),(95,86),(130,119),(169,169)]
def timewarp(x):
 for (a,b),(c,d) in zip(mapping,mapping[1:]):
  if x<=c:return b+(x-a)*(d-b)/(c-a)
 return x
for fc in sourcecurves:
 if 'arm.' in fc.data_path:continue
 old=next((x for x in curves if x.data_path==fc.data_path and x.array_index==fc.array_index),None)
 if old:curves.remove(old)
 n=curves.new(fc.data_path,index=fc.array_index);n.keyframe_points.add(len(fc.keyframe_points))
 for dest,key in zip(n.keyframe_points,fc.keyframe_points):dest.co=(timewarp(key.co.x),key.co.y);dest.interpolation='LINEAR'
 n.update()
# Replace arm animation with side-video directions, smoothed over 7 source frames.
for fc in list(curves):
 if 'arm.' in fc.data_path:curves.remove(fc)
with open(os.path.join(base,'pose_true_side_landmarks.json'),encoding='utf8') as f:frames=json.load(f)['frames']
def direction(idx,start,end,sgn):
 vectors=[]
 for k in range(max(0,idx-3),min(len(frames),idx+4)):
  lm=frames[k]['image']
  if lm:vectors.append(Vector((sgn*.04,-(lm[end][0]-lm[start][0]),lm[start][1]-lm[end][1])))
 return sum(vectors,Vector()).normalized()
def aim(p,d,fr):
 p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();v=(p.tail-p.head).normalized();q=p.matrix.to_quaternion();p.rotation_quaternion=q.inverted()@v.rotation_difference(d)@q;p.keyframe_insert(data_path='rotation_quaternion',frame=fr)
for fr in range(1,170,2):
 s.frame_set(fr);idx=round((fr-1)*240/168)
 for side,sgn in [('L',-1),('R',1)]:
  aim(r.pose.bones['arm.'+side],direction(idx,12,14,sgn),fr);aim(r.pose.bones['forearm.'+side],direction(idx,14,16,sgn),fr)
s.frame_start=1;s.frame_end=169;s.render.fps=24;s.frame_set(1)
cam=s.camera;cam.location=(8,-.5,3.5);cam.rotation_euler=(Vector((0,0,1.9))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.4
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_TrueSide_Jump_v11.blend'))
for fr in (1,40,60,75,95,119,130,169):s.frame_set(fr);s.render.filepath=os.path.join(base,'true_side_jump_v11_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('FULL JUMP BUILT')
