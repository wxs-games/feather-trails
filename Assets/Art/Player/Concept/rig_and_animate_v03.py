import bpy, os, json, math
from mathutils import Vector

folder=CONCEPT_OUTPUT_DIR
source=bpy.data.scenes.get('Goose_Polished_v02')
if source is None: raise RuntimeError('V02 art scene is not open.')
blend_out=os.path.join(folder,'Player_Goose_Animated_v03.blend')
fbx_out=os.path.join(folder,'Player_Goose_Animated_v03.fbx')
if os.path.exists(blend_out) or os.path.exists(fbx_out): raise RuntimeError('V03 output already exists; refusing overwrite.')
scene=bpy.data.scenes.new('Player_Animated_v03_Final')
bpy.context.window.scene=scene
character=bpy.data.collections.new('Player_Character'); preview=bpy.data.collections.new('Preview_Studio')
scene.collection.children.link(character);scene.collection.children.link(preview)
objects={}
for old in source.objects:
    obj=old.copy()
    if old.data:obj.data=old.data.copy()
    key=old.name.split('.')[0]
    objects.setdefault(key,[]).append(obj)
    (preview if old.type in {'CAMERA','LIGHT'} or key in {'Display_Plinth','Studio_Floor'} else character).objects.link(obj)
scene.world=source.world.copy();scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100
scene.view_settings.view_transform=source.view_settings.view_transform
if source.camera:
    camera=source.camera.copy();camera.data=source.camera.data.copy();preview.objects.link(camera);scene.camera=camera
for light in [o for o in source.objects if o.type=='LIGHT']:
    clone=next((x for x in objects.get(light.name.split('.')[0],[]) if x.type=='LIGHT'),None)
# Build a simple humanoid-like Generic rig with clear, animation-friendly pivots.
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0))
rig=bpy.context.object;rig.name='Player_Rig';rig.data.name='Player_Rig_Generic';rig.show_in_front=True
for c in list(rig.users_collection):c.objects.unlink(rig)
character.objects.link(rig)
eb=rig.data.edit_bones;eb.remove(eb[0])
def bone(name,head,tail,parent=None,connect=False):
    b=eb.new(name);b.head=head;b.tail=tail
    if parent:b.parent=eb[parent];b.use_connect=connect
    return b
bone('Root',(0,0,0),(0,0,.45))
bone('Body',(0,0,.45),(0,0,1.27),'Root')
bone('Neck',(0,-.08,1.27),(0,-.18,1.95),'Body')
bone('Head',(0,-.18,1.95),(0,-.30,2.65),'Neck')
bone('Wing.L',(-.42,.02,1.40),(-.70,.02,.98),'Body')
bone('Wing.R',(.42,.02,1.40),(.70,.02,.98),'Body')
bone('Leg.L',(-.265,-.01,.72),(-.265,-.06,.27),'Root')
bone('Foot.L',(-.265,-.06,.27),(-.265,-.36,.12),'Leg.L')
bone('Leg.R',(.265,-.01,.72),(.265,-.06,.27),'Root')
bone('Foot.R',(.265,-.06,.27),(.265,-.36,.12),'Leg.R')
bpy.ops.object.mode_set(mode='OBJECT')
rig.rotation_euler=(0,0,0)
def assign_bone(key,bn):
    for o in objects.get(key,[]):
        if o.type not in {'MESH','CURVE'}:continue
        world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=bn;o.matrix_world=world
        o['rig_bone']=bn
for key in ['Body_Feathers','Overalls_RoundedShorts','Overall_Bib','Chest_Pocket','Pocket_Face','Pocket_LeafBadge','Pocket_Stitch','Bib_TopHem','Waist_DoubleStitch']:
    assign_bone(key,'Body')
for key in ['Neck'] :assign_bone(key,'Neck')
for key in ['Head','Crown_Tuft_A','Crown_Tuft_B','Beak_Upper','Beak_Lower','Beak_Smile','Eye_-1','Eye_1','Eye_Glint_-1','Eye_Glint_1','Cheek_-1','Cheek_1','Eyebrow','Nostril_-1','Nostril_1']:
    assign_bone(key,'Head')
for key,side in [('Wing','L'),('Wing','R')]:
    index=-1 if side=='L' else 1
    for o in objects.get(key+'_'+str(index),[]):
        world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone='Wing.'+side;o.matrix_world=world;o['rig_bone']='Wing.'+side
    for k,o_list in objects.items():
        if k.startswith('Wing_FeatherDetail') or k.startswith('Wing_FeatherSeam'):
            # The paired detail curves follow their nearest wing by original x position.
            for o in o_list:
                xs=[p.co.x for spline in getattr(o.data,'splines',[]) for p in spline.bezier_points]
                side_bone='Wing.L' if (sum(xs)/len(xs) if xs else 0)<0 else 'Wing.R'
                if o.parent is None:
                    world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=side_bone;o.matrix_world=world;o['rig_bone']=side_bone
for side,index in [('L',-1),('R',1)]:
    for key in ['Leg','Continuous_WebbedFoot','Trouser_Cuff','Webbing_Ridge']:
        for o in objects.get(key+'_'+str(index),[]):
            bn=('Foot.' if key in ['Continuous_WebbedFoot','Webbing_Ridge'] else 'Leg.')+side
            world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=bn;o.matrix_world=world;o['rig_bone']=bn
for key in ['Flat_CanvasStrap','Brass_Button','Button_Thread','Button_Hole','Strap_EdgeStitch']:
    assign_bone(key,'Body')
# Attach other visible decorative pieces to body so export includes them and they follow the torso.
used={o for arr in objects.values() for o in arr if o.parent==rig}
for arr in objects.values():
    for o in arr:
        if o.type in {'MESH','CURVE'} and o not in used and o.parent is None and not o.hide_render and o.name.split('.')[0] not in {'Display_Plinth','Studio_Floor'}:
            world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone='Body';o.matrix_world=world;o['rig_bone']='Body'
def set_rotation(bn,frame,rot):
    p=rig.pose.bones[bn];p.rotation_mode='XYZ';p.rotation_euler=rot;p.keyframe_insert('rotation_euler',frame=frame,group=bn)
def set_location(bn,frame,loc):
    p=rig.pose.bones[bn];p.location=loc;p.keyframe_insert('location',frame=frame,group=bn)
def make_action(name,frames,fn,loop=False):
    action=bpy.data.actions.new(name);rig.animation_data_create();rig.animation_data.action=action
    for frame in frames:scene.frame_set(frame);fn(frame)
    if action.slots:
        try:rig.animation_data.action_slot=action.slots[0]
        except Exception:pass
    for fc in action.fcurves:
        for key in fc.keyframe_points:key.interpolation='BEZIER'
        if loop:
            mod=fc.modifiers.new('CYCLES')
    action.use_frame_range=True;action.frame_start=min(frames);action.frame_end=max(frames)
    return action
def idle(f):
    t=(f-1)/30*math.tau
    set_rotation('Body',f,(.012*math.sin(t),0,.018*math.sin(t)))
    set_location('Body',f,(0,0,.018*(1-math.cos(t))))
    set_rotation('Neck',f,(.012*math.sin(t+.4),.018*math.sin(t),0))
    set_rotation('Head',f,(.012*math.sin(t+.8),.012*math.sin(t),.025*math.sin(t/2)))
    for bn,sign in [('Wing.L',-1),('Wing.R',1)]:set_rotation(bn,f,(0,sign*.018*math.sin(t),sign*.018*math.sin(t)))
make_action('Player_Idle',list(range(1,32)),idle,True)
def run(f):
    t=(f-1)/30*math.tau;phase=math.sin(t);lift=max(0,math.cos(t))
    set_location('Body',f,(0,0,.055*(1-math.cos(t*2))))
    set_rotation('Body',f,(.035*math.cos(t),0,.025*phase))
    set_rotation('Neck',f,(.035*math.cos(t+.5),.035*phase,0))
    set_rotation('Head',f,(.025*math.cos(t),.025*phase,.035*math.sin(t*.5)))
    set_rotation('Leg.L',f,(.40*phase,0,0));set_rotation('Leg.R',f,(-.40*phase,0,0))
    set_rotation('Foot.L',f,(-.24*lift,0,0));set_rotation('Foot.R',f,(-.24*max(0,-math.cos(t)),0,0))
    set_rotation('Wing.L',f,(.06*phase,-.15,-.12));set_rotation('Wing.R',f,(.06*phase,.15,.12))
make_action('Player_Run',list(range(1,32)),run,True)
def die(f):
    u=(f-1)/19
    set_location('Body',f,(0,0,-.12*u))
    set_rotation('Body',f,(.22*u,0,.18*u))
    set_rotation('Neck',f,(.18*u,.1*u,0));set_rotation('Head',f,(.12*u,-.12*u,.15*u))
    set_rotation('Wing.L',f,(.25*u,-.25*u,-.8*u));set_rotation('Wing.R',f,(-.25*u,.25*u,.8*u))
    set_rotation('Leg.L',f,(.3*u,0,-.15*u));set_rotation('Leg.R',f,(-.3*u,0,.15*u))
make_action('Player_Die',list(range(1,21)),die,False)
scene.render.fps=30;scene.frame_start=1;scene.frame_end=30
scene.frame_set(1)
# Preserve full editable project and export only the character + rig, excluding studio props.
bpy.ops.wm.save_as_mainfile(filepath=blend_out)
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bpy.context.view_layer.objects.active=rig
for o in character.objects:
    if o==rig or o.type in {'MESH','CURVE'}:o.select_set(True)
try:
    bpy.ops.export_scene.fbx(filepath=fbx_out,use_selection=True,object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_UNITS',bake_anim=True,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='COPY')
except Exception as e:raise RuntimeError('FBX export failed: '+str(e))
report={'scene':scene.name,'rig':rig.name,'bones':[b.name for b in rig.data.bones],'actions':[a.name for a in bpy.data.actions if a.name.startswith('Player_')],'fps':30,'fbx':os.path.basename(fbx_out),'blend':os.path.basename(blend_out),'skinned_mesh_objects':sum(1 for o in character.objects if o.parent==rig and o.parent_type=='BONE'),'scope':'generic rig and three clips; visual review and Unity import pending'}
with open(os.path.join(folder,'animation_v03_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report,ensure_ascii=False))

