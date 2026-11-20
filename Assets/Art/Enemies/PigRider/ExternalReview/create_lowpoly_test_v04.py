import bpy, os, json
from mathutils import Vector
src=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\a858716b-92bf-4ff6-b095-3eca5ab675b5.fbx'
out=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview\lowpoly_test_v04'
os.makedirs(out,exist_ok=True)
fbx=os.path.join(out,'Pig_External_LowPoly_Test_v04.fbx');blend=os.path.join(out,'Pig_External_LowPoly_Test_v04.blend');preview=os.path.join(out,'Pig_External_LowPoly_Test_v04.png')
if any(os.path.exists(p) for p in (fbx,blend,preview)):raise RuntimeError('Output already exists')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=src,use_image_search=False)
meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];assert len(meshes)==1
obj=meshes[0];obj.name='Pig_LowPoly_Test';bpy.context.view_layer.objects.active=obj;obj.select_set(True)
original=sum(len(p.vertices)-2 for p in obj.data.polygons)
modifier=obj.modifiers.new('Reduce_triangles_test','DECIMATE');modifier.decimate_type='COLLAPSE';modifier.ratio=.06;modifier.use_collapse_triangulate=True
bpy.ops.object.modifier_apply(modifier=modifier.name)
print('DECIMATE',original,'->',sum(len(p.vertices)-2 for p in obj.data.polygons),flush=True)
images=[]
for i,img in enumerate([im for im in bpy.data.images if im.name not in ('Render Result','Viewer Node') and im.size[0]>0]):
 img.scale(2048,2048);path=os.path.join(out,'Pig_Texture_%02d.png'%i);img.filepath_raw=path;img.file_format='PNG';img.save();fresh=bpy.data.images.load(path,check_existing=False);fresh.pack();
 for mat in bpy.data.materials:
  if mat.use_nodes:
   for node in mat.node_tree.nodes:
    if node.type=='TEX_IMAGE' and node.image==img:node.image=fresh
 images.append({'name':img.name,'size':list(img.size),'path':path,'bytes':os.path.getsize(path)})
 print('TEXTURE',img.name,list(img.size),os.path.getsize(path),flush=True)
bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},path_mode='COPY',embed_textures=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
# Isolated orthographic preview, framed from the same direction as the source check.
points=[obj.matrix_world@Vector(c) for c in obj.bound_box];lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)));center=(lo+hi)/2;size=hi-lo
scene=bpy.context.scene;direction=Vector((0,-1,.32));bpy.ops.object.camera_add(location=center+direction.normalized()*max(size)*3);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=max(size)*1.45;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=center+Vector((-2,-4,5))*max(size));bpy.context.object.data.energy=800*max(size)**2;bpy.context.object.data.size=4*max(size)
scene.render.engine='CYCLES';scene.cycles.samples=20;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.world.color=(.32,.32,.32);scene.render.image_settings.file_format='PNG';scene.render.filepath=preview
bpy.ops.wm.save_as_mainfile(filepath=blend);bpy.ops.render.render(write_still=True)
report={'source_triangles':original,'test_triangles':sum(len(p.vertices)-2 for p in obj.data.polygons),'test_vertices':len(obj.data.vertices),'images':images,'fbx_bytes':os.path.getsize(fbx),'uv_layers':[uv.name for uv in obj.data.uv_layers]}
with open(os.path.join(out,'lowpoly_test_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('RESULT',json.dumps(report,ensure_ascii=False),flush=True)
