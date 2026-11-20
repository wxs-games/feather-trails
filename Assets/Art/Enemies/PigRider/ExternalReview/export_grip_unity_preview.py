import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parent
out=root.parent/'UnityGripPreview_v01';out.mkdir(exist_ok=True);(out/'Textures').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'rider_grip_states_v01/Pig_Rider_Grip_States_v01.blend'))
r=bpy.data.objects['Pig_TestRig'];pig=bpy.data.objects['Pig_TestMesh'];scene=bpy.context.scene
allowed={'Ride_Grip_Hold','Dismount_Release_Hands'}
for a in list(bpy.data.actions):
 if a.name not in allowed:bpy.data.actions.remove(a)
manifest={'materials':[],'pig_materials':[x.name for x in pig.data.materials],'clips':sorted(allowed)}
materials=set(pig.data.materials)
bikes=[o for o in bpy.data.collections['Scooter_Fit_Test'].objects if o.type=='MESH' and not o.hide_render]
for o in bikes:materials.update(o.data.materials)
for mat in materials:
 if mat is None:continue
 principled=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if mat.use_nodes else None
 entry={'name':mat.name,'color':list(principled.inputs['Base Color'].default_value) if principled else list(mat.diffuse_color),
        'roughness':principled.inputs['Roughness'].default_value if principled else mat.roughness,
        'metallic':principled.inputs['Metallic'].default_value if principled else mat.metallic}
 if principled:
  socket=principled.inputs['Base Color']
  if socket.is_linked and socket.links[0].from_node.type=='TEX_IMAGE':
   image=socket.links[0].from_node.image;filename='Pig_Albedo.png' if mat in pig.data.materials[:] else image.name.replace('.','_')+'.png'
   image.filepath_raw=str(out/'Textures'/filename);image.file_format='PNG';image.save();entry['texture']='Textures/'+filename
 manifest['materials'].append(entry)
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);pig.select_set(True);bpy.context.view_layer.objects.active=r
r.animation_data.action=bpy.data.actions['Ride_Grip_Hold'];scene.frame_set(1)
bpy.ops.export_scene.fbx(filepath=str(out/'Pig_Grip_Animated.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},
 add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,
 bake_anim_simplify_factor=0.0,axis_forward='-Z',axis_up='Y',path_mode='STRIP',use_mesh_modifiers=True)
bpy.ops.object.select_all(action='DESELECT')
for o in bikes:o.select_set(True)
bpy.context.view_layer.objects.active=bikes[0]
bpy.ops.export_scene.fbx(filepath=str(out/'Scooter_Separate.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,
 add_leaf_bones=False,axis_forward='-Z',axis_up='Y',path_mode='STRIP',use_mesh_modifiers=True)
manifest['scooter_objects']=len(bikes);manifest['pig_triangles']=sum(len(p.vertices)-2 for p in pig.data.polygons)
(out/'import_manifest.json').write_text(json.dumps(manifest,indent=2))
print('EXPORTED',json.dumps({'out':str(out),'scooter_objects':len(bikes),'materials':len(manifest['materials'])}),flush=True)
