import bpy,os,json,math
folder=CONCEPT_OUTPUT_DIR;scene=bpy.context.scene
rig=next((o for o in scene.objects if o.type=='ARMATURE'),None)
if not rig:raise RuntimeError('Animated scene has no rig.')
def curves(action):
    slot=rig.animation_data.action_slot
    return [fc for layer in action.layers for strip in layer.strips for bag in [strip.channelbag(slot)] if bag for fc in bag.fcurves]
def keyrot(bn,frame,rot):
    p=rig.pose.bones[bn];p.rotation_mode='XYZ';p.rotation_euler=rot;p.keyframe_insert('rotation_euler',frame=frame,group=bn)
def keyloc(bn,frame,loc):
    p=rig.pose.bones[bn];p.location=loc;p.keyframe_insert('location',frame=frame,group=bn)
def action(name,frames,fn,loop):
    a=bpy.data.actions.get(name) or bpy.data.actions.new(name);rig.animation_data.action=a
    for frame in frames:scene.frame_set(frame);fn(frame)
    for fc in curves(a):
        for k in fc.keyframe_points:k.interpolation='BEZIER'
        if loop and not any(m.type=='CYCLES' for m in fc.modifiers):fc.modifiers.new('CYCLES')
    a.use_frame_range=True;a.frame_start=min(frames);a.frame_end=max(frames)
    return a
def run(f):
    t=(f-1)/30*math.tau;phase=math.sin(t);lift=max(0,math.cos(t))
    keyloc('Body',f,(0,0,.055*(1-math.cos(t*2))));keyrot('Body',f,(.035*math.cos(t),0,.025*phase))
    keyrot('Neck',f,(.035*math.cos(t+.5),.035*phase,0));keyrot('Head',f,(.025*math.cos(t),.025*phase,.035*math.sin(t*.5)))
    keyrot('Leg.L',f,(.40*phase,0,0));keyrot('Leg.R',f,(-.40*phase,0,0))
    keyrot('Foot.L',f,(-.24*lift,0,0));keyrot('Foot.R',f,(-.24*max(0,-math.cos(t)),0,0))
    keyrot('Wing.L',f,(.06*phase,-.15,-.12));keyrot('Wing.R',f,(.06*phase,.15,.12))
action('Player_Run',range(1,32),run,True)
def die(f):
    u=(f-1)/19;keyloc('Body',f,(0,0,-.12*u));keyrot('Body',f,(.22*u,0,.18*u))
    keyrot('Neck',f,(.18*u,.1*u,0));keyrot('Head',f,(.12*u,-.12*u,.15*u))
    keyrot('Wing.L',f,(.25*u,-.25*u,-.8*u));keyrot('Wing.R',f,(-.25*u,.25*u,.8*u))
    keyrot('Leg.L',f,(.3*u,0,-.15*u));keyrot('Leg.R',f,(-.3*u,0,.15*u))
action('Player_Die',range(1,21),die,False)
idle=bpy.data.actions.get('Player_Idle')
if idle:
    for fc in curves(idle):
        for k in fc.keyframe_points:k.interpolation='BEZIER'
        if not any(m.type=='CYCLES' for m in fc.modifiers):fc.modifiers.new('CYCLES')
scene.render.fps=30;scene.frame_start=1;scene.frame_end=30;scene.frame_set(1)
blend=os.path.join(folder,'Player_Goose_Animated_v03.blend');fbx=os.path.join(folder,'Player_Goose_Animated_v03.fbx')
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in scene.objects:
    if o.type in {'MESH','CURVE'} and o.parent==rig:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_UNITS',bake_anim=True,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='COPY')
report={'scene':scene.name,'rig':rig.name,'bones':[b.name for b in rig.data.bones],'actions':[a.name for a in bpy.data.actions if a.name.startswith('Player_')],'fps':30,'fbx':os.path.basename(fbx),'blend':os.path.basename(blend),'bound_objects':sum(1 for o in scene.objects if o.parent==rig),'scope':'generic rig, Idle/Run/Die; Unity import pending'}
with open(os.path.join(folder,'animation_v03_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report,ensure_ascii=False))
