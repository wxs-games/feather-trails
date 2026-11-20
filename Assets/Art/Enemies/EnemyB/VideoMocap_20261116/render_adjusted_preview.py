import bpy,os,tempfile
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Buffalo_VideoReference_Adjusted_v02.blend'),load_ui=False)
s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH';s.render.resolution_x=360;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=os.path.join(tempfile.gettempdir(),'buffalo_pose_v02','frame_');bpy.ops.render.render(animation=True)
