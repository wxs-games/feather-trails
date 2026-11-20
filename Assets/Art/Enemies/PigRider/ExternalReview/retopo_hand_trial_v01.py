import bpy,bmesh,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_weight_refine_v01','Pig_Hand_Weight_Refine_v01.blend');out=os.path.join(root,'hand_retopo_trial_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Retopo_Trial_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh'];bones={g.index:g.name for g in mesh.vertex_groups}
def hand_vertex(v):
 p=mesh.matrix_basis@v.co
 if abs(p.x)<.70 or p.z<-.05 or p.z>.24:return False
 return any((bones.get(g.group,'').startswith('hand.') or bones.get(g.group,'').startswith('finger')) and g.weight>.025 for g in v.groups)
handset={v.index for v in mesh.data.vertices if hand_vertex(v)};before_counts={'vertices':len(mesh.data.vertices),'polygons':len(mesh.data.polygons),'triangles':sum(len(f.vertices)-2 for f in mesh.data.polygons),'quads':sum(len(f.vertices)==4 for f in mesh.data.polygons),'hand_vertices':len(handset),'uv_layers':len(mesh.data.uv_layers)}
# Local topology pass: convert compatible adjacent triangles to quads; preserve UV and seams.
bm=bmesh.new();bm.from_mesh(mesh.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
faces=[f for f in bm.faces if len(f.verts)==3 and all(v.index in handset for v in f.verts)]
res=bmesh.ops.join_triangles(bm,faces=faces,cmp_seam=True,cmp_sharp=True,cmp_uvs=True,cmp_materials=True,angle_face_threshold=math.radians(25),angle_shape_threshold=math.radians(30),topology_influence=.5)
quads_created=sum(len(f.verts)==4 for f in res['faces']);bm.to_mesh(mesh.data);bm.free();mesh.data.update();bpy.context.view_layer.update()
after_counts={'vertices':len(mesh.data.vertices),'polygons':len(mesh.data.polygons),'triangles':sum(len(f.vertices)-2 for f in mesh.data.polygons),'quads':sum(len(f.vertices)==4 for f in mesh.data.polygons),'uv_layers':len(mesh.data.uv_layers),'unweighted':sum(not v.groups for v in mesh.data.vertices)}
# Check geometry remains present after modification and produce identical close-up views.
cam=scene.camera;scene.cycles.samples=32
for name,loc,target,scale in [('front',(-5,0,1.7),(-.26,0,1.48),1.55),('side',(0,-7,2.3),(-.05,0,1.2),3.7)]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;scene.render.filepath=os.path.join(out,'hand_retopo_'+name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'before':before_counts,'after':after_counts,'eligible_triangles':len(faces),'quads_created':quads_created,'scope':'local triangle-to-quad pass; no finger separation, no animation contact verification'}
with open(os.path.join(out,'hand_retopo_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
