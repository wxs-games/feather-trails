import bpy, os, json, math, time
from mathutils import Vector
source=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\a858716b-92bf-4ff6-b095-3eca5ab675b5.fbx'
out=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview\retopo_trial_v03'
os.makedirs(out,exist_ok=True)
fbx=os.path.join(out,'Pig_Retopo_Trial_v03.fbx');blend=os.path.join(out,'Pig_Retopo_Trial_v03.blend');preview=os.path.join(out,'Pig_Retopo_Trial_v03.png');texpath=os.path.join(out,'Pig_Retopo_Color_v03.png')
if any(os.path.exists(p) for p in (fbx,blend,preview,texpath)):raise RuntimeError('Output exists')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=source,use_image_search=False)
original=next(o for o in bpy.context.scene.objects if o.type=='MESH');original.name='Original_HighPoly';target=original.copy();target.data=original.data.copy();bpy.context.collection.objects.link(target);target.name='Pig_Retopo_Trial'
bpy.ops.object.select_all(action='DESELECT');target.select_set(True);bpy.context.view_layer.objects.active=target
# Generate a closed, clean volume before building a quad-oriented surface.
target.data.remesh_voxel_size=.012;bpy.ops.object.voxel_remesh();print('VOXEL',len(target.data.polygons),flush=True)
mod=target.modifiers.new('Reduce_clean_mesh','DECIMATE');mod.ratio=.052;mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name);print('Clean mesh simplified',len(target.data.polygons),flush=True)
print('QUADRIFLOW',len(target.data.polygons),flush=True)
if len(target.data.polygons)>50000 or len(target.data.polygons)<100:raise RuntimeError('Unexpected retopology result')
for f in target.data.polygons:f.use_smooth=True
# New UV layout; selected-to-active diffuse color bake retains painted features.
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(island_margin=.012);bpy.ops.object.mode_set(mode='OBJECT')
img=bpy.data.images.new('Pig_Retopo_Color',width=2048,height=2048,alpha=False)
mat=bpy.data.materials.new('Pig_Retopo_Baked');mat.use_nodes=True;nodes=mat.node_tree.nodes;p=next(n for n in nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Roughness'].default_value=.8
image_node=nodes.new('ShaderNodeTexImage');image_node.image=img;nodes.active=image_node;mat.node_tree.links.new(image_node.outputs['Color'],p.inputs['Base Color']);target.data.materials.clear();target.data.materials.append(mat)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=1;scene.render.bake.use_pass_direct=False;scene.render.bake.use_pass_indirect=False;scene.render.bake.use_pass_color=True;scene.render.bake.margin=8;scene.render.bake.use_selected_to_active=True;scene.render.bake.cage_extrusion=.04;scene.render.bake.max_ray_distance=.08
bpy.ops.object.select_all(action='DESELECT');original.select_set(True);target.select_set(True);bpy.context.view_layer.objects.active=target
print('BAKE_START',flush=True);bpy.ops.object.bake(type='DIFFUSE');img.filepath_raw=texpath;img.file_format='PNG';img.save();img.pack();print('BAKE_SAVED',os.path.getsize(texpath),flush=True)
bpy.ops.object.select_all(action='DESELECT');target.select_set(True);bpy.context.view_layer.objects.active=target
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
original.hide_render=True;original.hide_set(True)
points=[target.matrix_world@Vector(c) for c in target.bound_box];lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)));center=(lo+hi)/2;size=hi-lo
bpy.ops.object.camera_add(location=center+Vector((0,-1,.32)).normalized()*max(size)*3);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=max(size)*1.45;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=center+Vector((-2,-4,5))*max(size));bpy.context.object.data.energy=800*max(size)**2;bpy.context.object.data.size=4*max(size)
scene.cycles.samples=20;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.world.color=(.32,.32,.32);scene.render.image_settings.file_format='PNG';scene.render.filepath=preview
bpy.ops.wm.save_as_mainfile(filepath=blend);bpy.ops.render.render(write_still=True)
report={'vertices':len(target.data.vertices),'faces':len(target.data.polygons),'triangles':sum(len(p.vertices)-2 for p in target.data.polygons),'quads':sum(len(p.vertices)==4 for p in target.data.polygons),'uv_layers':len(target.data.uv_layers),'fbx_bytes':os.path.getsize(fbx)}
with open(os.path.join(out,'retopo_trial_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)


