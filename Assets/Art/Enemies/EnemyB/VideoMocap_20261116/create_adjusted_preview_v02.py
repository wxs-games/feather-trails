import bpy,os,math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));source=os.path.abspath(os.path.join(base,'..','UserBlenderJumpPreview_v01','UserBuffalo_Jump_v01.blend'))
bpy.ops.wm.open_mainfile(filepath=source,load_ui=False)
scene=bpy.context.scene;rig=bpy.data.objects['BuffaloJump_Trial_Rig'];meshes=[o for o in scene.objects if o.type=='MESH' and o.parent==rig];soles=[o for o in meshes if o.name.startswith('Shoe sole')]
if len(soles)!=2:raise RuntimeError('Expected both soles')
rig.animation_data.action=bpy.data.actions.new('Video_Reference_Jump_ArtistAdjusted')
for b in rig.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0);b.location=(0,0,0)
root=rig.pose.bones['root'];torso=rig.pose.bones['torso'];head=rig.pose.bones['head'];scene.frame_start=1;scene.frame_end=241;scene.render.fps=24
# Timings follow source frames; depth, knees and elbows are interpreted manually.
# frame, vertical pelvis offset, torso lean, knee bend, arm direction outward/forward/up
keys=[(1,0,.02,0,(.22,-.02,-.86)),(20,-.02,.05,.15,(.25,-.05,-.80)),(48,-.12,.18,.48,(.32,-.04,-.65)),(72,-.20,.26,.73,(.36,-.10,-.55)),(80,-.18,.22,.65,(.30,-.20,-.60)),(85,.10,.05,.28,(.24,-.45,-.25)),(95,.45,-.02,.37,(.27,-.50,-.20)),(110,.70,0,.60,(.29,-.48,-.33)),(130,.85,.02,.75,(.32,-.40,-.42)),(150,.85,.02,.75,(.32,-.40,-.42)),(165,.65,.04,.55,(.30,-.38,-.43)),(175,.27,.12,.25,(.28,-.35,-.48)),(181,.02,.22,.18,(.32,-.28,-.54)),(190,-.18,.28,.75,(.37,-.18,-.52)),(198,-.17,.25,.68,(.34,-.13,-.60)),(210,-.06,.10,.25,(.26,-.06,-.76)),(225,0,.03,.05,(.22,-.02,-.86)),(241,0,.02,0,(.22,-.02,-.86))]
for fr,height,lean,knee,target in keys:
 scene.frame_set(fr);root.location=(0,0,height);root.keyframe_insert(data_path='location',frame=fr);torso.rotation_euler=(lean,0,0);torso.keyframe_insert(data_path='rotation_euler',frame=fr);head.rotation_euler=(-lean*.3,0,0);head.keyframe_insert(data_path='rotation_euler',frame=fr)
 for side in ('L','R'):
  for part,value in (('thigh',-knee),('shin',2*knee),('foot',knee)):
   p=rig.pose.bones[part+'.'+side];p.rotation_euler=(value,0,0);p.keyframe_insert(data_path='rotation_euler',frame=fr)
 bpy.context.view_layer.update()
 for side,sgn in (('L',-1),('R',1)):
  p=rig.pose.bones['arm.'+side];p.rotation_mode='QUATERNION';p.rotation_quaternion=(1,0,0,0);bpy.context.view_layer.update();current=(p.tail-p.head).normalized();desired=Vector((sgn*target[0],target[1],target[2])).normalized();basis=p.matrix.to_quaternion();p.rotation_quaternion=basis.inverted()@current.rotation_difference(desired)@basis;p.keyframe_insert(data_path='rotation_quaternion',frame=fr)
# Ground correction sampled at every frame; preserve airborne heights where feet clear floor.
dg=bpy.context.evaluated_depsgraph_get();fix=[]
for fr in range(1,242):
 scene.frame_set(fr);dg.update();lowest=[]
 for obj in soles:
  ev=obj.evaluated_get(dg);m=ev.to_mesh();lowest.append(min((ev.matrix_world@v.co).z for v in m.vertices));ev.to_mesh_clear()
 fix.append((fr,root.location.copy(),min(lowest)))
for fr,loc,low in fix:
 scene.frame_set(fr);root.location=loc;root.location.z+=max(0,.012-low);root.keyframe_insert(data_path='location',frame=fr)
scene.frame_set(1)
world=scene.world or bpy.data.worlds.new('Preview World');scene.world=world;world.color=(.6,.6,.6)
bpy.ops.object.camera_add(location=(0,-9,3.5));cam=bpy.context.object;cam.name='Review Camera Front';cam.rotation_euler=(Vector((0,0,1.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=5.7;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';scene.render.resolution_x=480;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.timeline_markers.clear()
for n,f in [('crouch',72),('takeoff',85),('air',130),('impact',181),('recover',225)]:scene.timeline_markers.new(n,frame=f)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Buffalo_VideoReference_Adjusted_v02.blend'))
for fr in (1,48,72,95,130,175,190,225):
 scene.frame_set(fr);scene.render.filepath=os.path.join(base,'adjusted_front_%03d.png'%fr);bpy.ops.render.render(write_still=True)
cam.location=(8,-.5,3);cam.rotation_euler=(Vector((0,0,1.5))-cam.location).to_track_quat('-Z','Y').to_euler()
for fr in (1,72,130,190):
 scene.frame_set(fr);scene.render.filepath=os.path.join(base,'adjusted_side_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('ANIMATION PREVIEW READY')
