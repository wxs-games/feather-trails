import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_Test_v08.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];m=bpy.data.objects['Tripo_Buffalo_RigTrial'];T=r.matrix_world.inverted()@m.matrix_world;torso=m.vertex_groups['torso'];changed=0
for v in m.data.vertices:
 p=T@v.co
 if not (.85<p.z<1.55):continue
 side='L' if p.x<0 else 'R';a=abs(p.x);strength=max(0,min(1,(.92-a)/.20))
 if strength<=0:continue
 moved=0
 for name in ('arm.'+side,'forearm.'+side,'hand.'+side):
  g=m.vertex_groups[name]
  try:w=g.weight(v.index)
  except RuntimeError:continue
  delta=w*strength;remain=w-delta;moved+=delta
  if remain>1e-6:g.add([v.index],remain,'REPLACE')
  else:g.remove([v.index])
 if moved>1e-6:
  try:old=torso.weight(v.index)
  except RuntimeError:old=0
  torso.add([v.index],old+moved,'REPLACE');changed+=1
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_WeightsTest_v09.blend'))
cam=s.camera;cam.location=(8,-.3,3);cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=4.7
for fr in (1,30,40,50):s.frame_set(fr);s.render.filepath=os.path.join(base,'shoulder_weights_v09_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('VERTICES',changed)
