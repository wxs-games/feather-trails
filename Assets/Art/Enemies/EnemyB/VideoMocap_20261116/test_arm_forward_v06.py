import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ArmBinding_Test_v05.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];r.animation_data.action=bpy.data.actions.new('Elbow_Forward_Test')
for fr,target in [(1,(0,0,-1)),(20,(0,-.6,-.8)),(40,(0,-.95,-.31)),(60,(0,0,-1))]:
 s.frame_set(fr)
 for side in ('L','R'):
  p=r.pose.bones['forearm.'+side];p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();v=(p.tail-p.head).normalized();q=p.matrix.to_quaternion();p.rotation_quaternion=q.inverted()@v.rotation_difference(Vector(target).normalized())@q;p.keyframe_insert(data_path='rotation_quaternion',frame=fr)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_ArmBinding_ForwardTest_v06.blend'))
for fr in (1,20,40,60):s.frame_set(fr);s.render.filepath=os.path.join(base,'arm_binding_v06_side_%03d.png'%fr);bpy.ops.render.render(write_still=True)
