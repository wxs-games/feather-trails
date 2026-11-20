import bpy,os
from mathutils import Vector
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\OptimizedGorilla_v02';bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'gorilla_rig_binding_test.blend'));sc=bpy.context.scene;sc.frame_set(13);c=Vector((-.355,.195,.18));sc.camera.location=c+Vector((0,3,0));sc.camera.rotation_euler=(c-sc.camera.location).to_track_quat('-Z','Y').to_euler();light=next(o for o in sc.objects if o.type=='LIGHT');light.location=c+Vector((0,3,3));sc.render.filepath=os.path.join(p,'throw_back_check.png');bpy.ops.render.render(write_still=True)
