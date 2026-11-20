import bpy,os,tempfile
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_WeightsTest_v09.blend'),load_ui=False);s=bpy.context.scene;cam=s.camera;cam.location=(7,-.4,2.1);cam.rotation_euler=(Vector((0,0,1.35))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.0;s.render.resolution_x=480;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=os.path.join(tempfile.gettempdir(),'bull_arm_close_v09','frame_');bpy.ops.render.render(animation=True)

