import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ArmBinding_ForwardTest_v06.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];r.animation_data.action=bpy.data.actions.new('Shoulder_Elbow_Test_v08')
# Test shoulder and elbow together, with joints pointing toward the character front.
def aim(p,d,fr):
 p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();v=(p.tail-p.head).normalized();q=p.matrix.to_quaternion();p.rotation_quaternion=q.inverted()@v.rotation_difference(d.normalized())@q;p.keyframe_insert(data_path='rotation_quaternion',frame=fr)
for fr,upper,fore in [(1,(.18,0,-1),(.08,-.1,-1)),(16,(.18,.15,-1),(.08,.05,-1)),(30,(.20,-.45,-.9),(.08,-.8,-.3)),(40,(.20,-.70,-.6),(.08,-.65,.5)),(50,(.20,-.45,-.9),(.08,-.8,-.3)),(60,(.18,0,-1),(.08,-.1,-1))]:
 s.frame_set(fr)
 for side,sgn in [('L',-1),('R',1)]:
  aim(r.pose.bones['arm.'+side],Vector((sgn*upper[0],upper[1],upper[2])),fr)
  aim(r.pose.bones['forearm.'+side],Vector((sgn*fore[0],fore[1],fore[2])),fr)
s.frame_start=1;s.frame_end=60;s.frame_set(1);s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='TEXTURE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_Test_v08.blend'))
cam=s.camera;cam.location=(8,-.3,3);cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=4.7
for fr in (1,16,30,40,50,60):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'shoulder_elbow_v08_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('DONE')
