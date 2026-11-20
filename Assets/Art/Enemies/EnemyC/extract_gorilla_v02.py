import bpy,bmesh,os
from mathutils import Vector
out=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\ExtractedGorilla_v02';os.makedirs(out,exist_ok=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.fbx(filepath=r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\Downloads\acafa871-7c51-4fa3-a933-a170f4678fcf.fbx')
o=next(x for x in bpy.context.scene.objects if x.type=='MESH');o.name='Gorilla_Front_Extracted';bm=bmesh.new();bm.from_mesh(o.data);remove=[v for v in bm.verts if (o.matrix_world@v.co).x > 0.25 or (o.matrix_world@v.co).z < -0.33];bmesh.ops.delete(bm,geom=remove,context='VERTS');bm.to_mesh(o.data);bm.free();o.data.update();o.data.calc_loop_triangles();print('EXTRACTED',len(o.data.vertices),len(o.data.loop_triangles),flush=True)
pts=[o.matrix_world@v.co for v in o.data.vertices]; center=Vector(tuple((min(p[i] for p in pts)+max(p[i] for p in pts))/2 for i in range(3)))
bpy.ops.object.camera_add(location=center+Vector((0,3,0)));cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.8;bpy.context.scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=center+Vector((0,3,3)));bpy.context.object.data.energy=700;bpy.context.object.data.size=4
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.render.resolution_x=800;s.render.resolution_y=800;s.render.resolution_percentage=100;s.world.color=(.4,.4,.4);s.render.filepath=os.path.join(out,'back_inspection.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'gorilla_extracted_inspection.blend'))

