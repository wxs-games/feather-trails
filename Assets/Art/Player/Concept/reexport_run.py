import bpy,os
folder=CONCEPT_OUTPUT_DIR;s=bpy.context.scene;r=next(o for o in s.objects if o.type=='ARMATURE');a=bpy.data.actions['Player_Run'];r.animation_data.action=a
if a.slots:r.animation_data.action_slot=a.slots[0]
s.frame_set(9);s.render.filepath=os.path.join(folder,'Player_Run_Preview.png');bpy.ops.render.render(write_still=True,scene=s.name)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Animated_v03.blend'))
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);bpy.context.view_layer.objects.active=r
for o in s.objects:
 if o.parent==r and o.type in {'MESH','CURVE'}:o.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(folder,'Player_Goose_Animated_v03.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},apply_scale_options='FBX_SCALE_UNITS',bake_anim=True,bake_anim_use_all_actions=True,bake_anim_simplify_factor=0,add_leaf_bones=False,axis_forward='-Z',axis_up='Y')
print('rendered and re-exported')
