import bpy, os, json, math
from mathutils import Vector
src=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\a858716b-92bf-4ff6-b095-3eca5ab675b5.fbx'
out=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview'
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=src,use_image_search=False)
scene=bpy.context.scene; meshes=[o for o in scene.objects if o.type=='MESH'];arms=[o for o in scene.objects if o.type=='ARMATURE'];deps=bpy.context.evaluated_depsgraph_get();points=[]
for o in meshes:
 for c in o.bound_box:points.append(o.matrix_world@Vector(c))
if not points:raise RuntimeError('No mesh geometry')
lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)));center=(lo+hi)/2;size=hi-lo
report={'source_bytes':os.path.getsize(src),'mesh_count':len(meshes),'meshes':[{'name':o.name,'vertices':len(o.data.vertices),'polygons':len(o.data.polygons),'triangles':sum(max(0,len(p.vertices)-2) for p in o.data.polygons),'materials':[m.name if m else None for m in o.data.materials],'parent':o.parent.name if o.parent else None,'modifiers':[m.type for m in o.modifiers],'vertex_groups':len(o.vertex_groups)} for o in meshes],'armatures':[{'name':o.name,'bones':[b.name for b in o.data.bones]} for o in arms],'actions':[{'name':a.name,'frame_range':list(a.frame_range)} for a in bpy.data.actions],'materials':[{'name':m.name,'nodes':m.use_nodes} for m in bpy.data.materials],'images':[{'name':i.name,'size':list(i.size),'source':i.source,'packed':bool(i.packed_file),'path':i.filepath} for i in bpy.data.images if i.name not in ('Render Result','Viewer Node')],'bounds_min':list(lo),'bounds_max':list(hi),'dimensions':list(size)}
with open(os.path.join(out,'fbx_inspection.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
for side,di in [('front',Vector((0,-1,.32))),('back',Vector((0,1,.32)))]:
 bpy.ops.object.camera_add(location=center+di.normalized()*max(size)*3);cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=max(size)*1.45;scene.camera=cam
 bpy.ops.object.light_add(type='AREA',location=center+Vector((-2,-4,5))*max(size));bpy.context.object.data.energy=800*max(size)**2;bpy.context.object.data.size=4*max(size)
 scene.render.engine='CYCLES';scene.cycles.samples=20;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.world.color=(.32,.32,.32);scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(out,'external_pig_'+side+'.png');bpy.ops.render.render(write_still=True)
 bpy.data.objects.remove(cam,do_unlink=True)
print('REPORT',json.dumps({'meshes':len(meshes),'triangles':sum(m['triangles'] for m in report['meshes']),'vertices':sum(m['vertices'] for m in report['meshes']),'armatures':len(arms),'actions':len(report['actions']),'images':report['images'],'dimensions':report['dimensions']},ensure_ascii=False))
