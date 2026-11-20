import bpy,os,json
folder=CONCEPT_OUTPUT_DIR;s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE')
for o in s.objects:
 if o.name.startswith('Webbing_Ridge'):o.hide_render=True;o.hide_set(True)
for name,frame in [('Player_Idle',16),('Player_Run',9),('Player_Die',20)]:
 a=bpy.data.actions[name];r.animation_data.action=a
 if a.slots:r.animation_data.action_slot=a.slots[0]
 s.frame_set(frame)
 s.render.filepath=os.path.join(folder,name.replace('Player_','Player_')+'_Preview.png');bpy.ops.render.render(write_still=True,scene=s.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Animated_v03.blend'))
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r
for o in s.objects:
 if o.parent==r and o.type in {'MESH','CURVE'}:o.select_set(True)
fbx=os.path.join(folder,'Player_Goose_Animated_v03.fbx')
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_UNITS',bake_anim=True,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,add_leaf_bones=False,axis_forward='-Z',axis_up='Y')
report=json.loads(open(os.path.join(folder,'animation_v03_report.json'),encoding='utf-8').read());report['run_pose_review']='leg swing revised; webbing guide curves hidden';report['fbx_reexported']=True
with open(os.path.join(folder,'animation_v03_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('Final previews and FBX updated.')
