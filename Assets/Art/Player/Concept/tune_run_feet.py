import bpy,os,math,json
folder=CONCEPT_OUTPUT_DIR;scene=bpy.context.scene;rig=next(o for o in scene.objects if o.type=='ARMATURE')
a=bpy.data.actions['Player_Run'];rig.animation_data.action=a
if a.slots:rig.animation_data.action_slot=a.slots[0]
def keyrot(bn,frame,rot):
 p=rig.pose.bones[bn];p.rotation_mode='XYZ';p.rotation_euler=rot;p.keyframe_insert('rotation_euler',frame=frame,group=bn)
def keyloc(bn,frame,loc):
 p=rig.pose.bones[bn];p.location=loc;p.keyframe_insert('location',frame=frame,group=bn)
for f in range(1,32):
 t=(f-1)/30*math.tau;phase=math.sin(t);lift=max(0,math.cos(t))
 keyloc('Body',f,(0,0,.055*(1-math.cos(t*2))));keyrot('Body',f,(.035*math.cos(t),0,.025*phase))
 keyrot('Neck',f,(.035*math.cos(t+.5),.035*phase,0));keyrot('Head',f,(.025*math.cos(t),.025*phase,.035*math.sin(t*.5)))
 keyrot('Leg.L',f,(.40*phase,0,0));keyrot('Leg.R',f,(-.40*phase,0,0))
 keyrot('Foot.L',f,(0,0,-.18*lift));keyrot('Foot.R',f,(0,0,-.18*max(0,-math.cos(t))))
 keyrot('Wing.L',f,(.06*phase,-.15,-.12));keyrot('Wing.R',f,(.06*phase,.15,.12))
for layer in a.layers:
 for strip in layer.strips:
  bag=strip.channelbag(rig.animation_data.action_slot)
  if not bag:continue
  for fc in bag.fcurves:
   for k in fc.keyframe_points:k.interpolation='BEZIER'
   if not any(m.type=='CYCLES' for m in fc.modifiers):fc.modifiers.new('CYCLES')
scene.frame_set(9);scene.render.filepath=os.path.join(folder,'Player_Run_Preview.png');bpy.ops.render.render(write_still=True,scene=scene.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Animated_v03.blend'))
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in scene.objects:
 if o.type in {'MESH','CURVE'} and o.parent==rig:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(folder,'Player_Goose_Animated_v03.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_UNITS',bake_anim=True,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='COPY')
with open(os.path.join(folder,'run_tune_complete.json'),'w') as f:json.dump({'changed':'ankle pivot rotation axis'},f)
print('Run ankle axis adjusted and FBX re-exported.')
