import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_wrist_repair_v03','Pig_Hand_Wrist_Repair_v03.blend');out=os.path.join(root,'hand_weld_trial_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Weld_Trial_v01.blend');texture=os.path.join(out,'Pig_Weld_Baked_v01.png');preview=os.path.join(out,'weld_front.png')
if any(os.path.exists(p) for p in (dest,texture,preview)):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];rig.data.pose_position='REST';bpy.context.view_layer.update();original=[bpy.data.objects[n] for n in ('Pig_TestMesh','Rebuilt_Hand_Continuous_L','Rebuilt_Hand_Continuous_R')];copies=[]
for obj in original:
 dup=obj.copy();dup.data=obj.data.copy();scene.collection.objects.link(dup);dup.matrix_world=obj.matrix_world.copy()
 for m in list(dup.modifiers):dup.modifiers.remove(m)
 copies.append(dup)
bpy.ops.object.select_all(action='DESELECT')
for obj in copies:obj.select_set(True)
bpy.context.view_layer.objects.active=copies[0];bpy.ops.object.join();source=copies[0];source.name='Weld_Color_Weight_Source'
print('SOURCE',len(source.data.vertices),len(source.data.polygons),'groups',len(source.vertex_groups),flush=True)
target=source.copy();target.data=source.data.copy();scene.collection.objects.link(target);target.name='Pig_Weld_TestMesh';bpy.ops.object.select_all(action='DESELECT');target.select_set(True);bpy.context.view_layer.objects.active=target
target.data.remesh_voxel_size=.012;bpy.ops.object.voxel_remesh();print('VOXEL',len(target.data.polygons),flush=True)
mod=target.modifiers.new('Mobile_Reduction','DECIMATE');mod.ratio=.065;mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);print('REDUCED',len(target.data.polygons),flush=True)
if len(target.data.polygons)<500 or len(target.data.polygons)>20000:raise RuntimeError('Unexpected mesh size')
for face in target.data.polygons:face.use_smooth=True
# Transfer all existing deform groups from closest original body/hand surfaces.
for group in source.vertex_groups:
 if group.name not in target.vertex_groups:target.vertex_groups.new(name=group.name)
tr=target.modifiers.new('Transfer_Weights','DATA_TRANSFER');tr.object=source;tr.use_vert_data=True;tr.data_types_verts={'VGROUP_WEIGHTS'};tr.vert_mapping='POLYINTERP_NEAREST';tr.layers_vgroup_select_src='ALL';tr.layers_vgroup_select_dst='NAME';bpy.ops.object.modifier_apply(modifier=tr.name)
print('WEIGHTS',len(target.vertex_groups),'unweighted',sum(not v.groups for v in target.data.vertices),flush=True)
# Reproject original materials to a new UV atlas.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.new('Pig_Weld_Baked',width=2048,height=2048,alpha=False);mat=bpy.data.materials.new('Pig_Weld_Baked_Material');mat.use_nodes=True;nodes=mat.node_tree.nodes;principled=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');principled.inputs['Roughness'].default_value=.8;node=nodes.new('ShaderNodeTexImage');node.image=img;nodes.active=node;mat.node_tree.links.new(node.outputs['Color'],principled.inputs['Base Color']);target.data.materials.clear();target.data.materials.append(mat)
scene.render.engine='CYCLES';scene.cycles.samples=1;scene.render.bake.use_pass_direct=False;scene.render.bake.use_pass_indirect=False;scene.render.bake.use_pass_color=True;scene.render.bake.margin=8;scene.render.bake.use_selected_to_active=True;scene.render.bake.cage_extrusion=.04;scene.render.bake.max_ray_distance=.08
bpy.ops.object.select_all(action='DESELECT');source.select_set(True);target.select_set(True);bpy.context.view_layer.objects.active=target;bpy.ops.object.bake(type='DIFFUSE');img.filepath_raw=texture;img.file_format='PNG';img.save();img.pack()
arm=target.modifiers.new('Armature','ARMATURE');arm.object=rig;rig.data.pose_position='POSE';source.hide_render=True;source.hide_set(True)
for obj in original:obj.hide_render=True;obj.hide_set(True)
bpy.context.view_layer.update();cam=scene.camera;target_point=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target_point-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=24;scene.render.filepath=preview;bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'triangles':sum(len(f.vertices)-2 for f in target.data.polygons),'vertices':len(target.data.vertices),'uv_layers':len(target.data.uv_layers),'unweighted':sum(not v.groups for v in target.data.vertices),'groups':len(target.vertex_groups),'limitations':'Voxel union of full character; weights transferred automatically; visual continuity and pose deformation need review.'}
with open(os.path.join(out,'weld_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
