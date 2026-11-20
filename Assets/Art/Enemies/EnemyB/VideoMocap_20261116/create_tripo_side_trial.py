import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__))
source=os.path.abspath(os.path.join(base,'..','TripoRigTrial_v01','Tripo_Buffalo_AnimationTrial_v02.blend'))
action_source=os.path.join(base,'Buffalo_SideReference_Trial_v03.blend')
bpy.ops.wm.open_mainfile(filepath=source,load_ui=False)
rig=bpy.data.objects['BuffaloJump_Trial_Rig'];model=bpy.data.objects['Tripo_Buffalo_RigTrial']
with bpy.data.libraries.load(action_source,link=False) as (src,dst):
 names=[n for n in src.actions if n.startswith('Video_Reference_Jump_ArtistAdjusted')]
 if len(names)!=1:raise RuntimeError('Expected one action: '+str(names))
 dst.actions=names
rig.animation_data.action=dst.actions[0];s=bpy.context.scene;s.frame_start=1;s.frame_end=169;s.render.fps=24
if model.hide_render or model.parent!=rig:raise RuntimeError('New model not active on rig')
s.render.engine='BLENDER_WORKBENCH';s.display.shading.color_type='TEXTURE';s.render.resolution_x=480;s.render.resolution_y=480;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
bpy.ops.object.camera_add(location=(0,-9,3.6));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.8))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=6;s.camera=cam
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_SideReference_Trial_v01.blend'))
for fr in (1,43,65,95,130,138,162):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'tripo_trial_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('TRIPO TEST FINISHED')
