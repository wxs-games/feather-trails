import bpy,os,json,collections
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_weight_refine_v01','Pig_Hand_Weight_Refine_v01.blend');out=os.path.join(root,'wrist_original_repaired_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Wrist_Original_Repaired_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh'];deform={g.index for g in mesh.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform};adj=[[] for _ in mesh.data.vertices]
for e in mesh.data.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
region=set()
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 if abs(p.x)>.58 and -.12<p.z<.26 and abs(p.y)<.27:region.add(v.index)
def sample():
 bpy.context.view_layer.update();o=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());me=o.to_mesh();v=[o.matrix_world@x.co for x in me.vertices];o.to_mesh_clear();return v
rig.data.pose_position='REST';rest=sample();rig.data.pose_position='POSE';posed=sample();edges=[(e.vertices[0],e.vertices[1]) for e in mesh.data.edges if e.vertices[0] in region and e.vertices[1] in region and (rest[e.vertices[0]]-rest[e.vertices[1]]).length>.002]
def stats(pts):
 ratios=sorted((pts[a]-pts[b]).length/(rest[a]-rest[b]).length for a,b in edges);return {'edges':len(ratios),'p95':ratios[int(.95*(len(ratios)-1))],'max':max(ratios),'over_2':sum(x>2 for x in ratios)}
before=stats(posed);weights=[{g.group:g.weight for g in v.groups if g.group in deform and g.weight>1e-6} for v in mesh.data.vertices]
# Smooth weights only at excessively stretched hand/wrist edges; leave other regions untouched.
for iteration in range(12):
 pts=sample();hot=set()
 for a,b in edges:
  if (pts[a]-pts[b]).length/(rest[a]-rest[b]).length>1.85:hot.add(a);hot.add(b)
 if not hot:break
 apply=set(hot)
 for i in list(hot):apply.update(j for j in adj[i] if j in region)
 updates={}
 for i in apply:
  neighbours=[j for j in adj[i] if j in region]
  if not neighbours:continue
  avg=collections.defaultdict(float)
  for j in neighbours:
   for g,w in weights[j].items():avg[g]+=w/len(neighbours)
  keys=set(weights[i])|set(avg);parts=sorted(((g,weights[i].get(g,0)*.35+avg.get(g,0)*.65) for g in keys),key=lambda x:x[1],reverse=True)[:4];total=sum(w for _,w in parts)
  if total>0:updates[i]={g:w/total for g,w in parts}
 for i,w in updates.items():
  for g in list(mesh.data.vertices[i].groups):
   if g.group in deform:mesh.vertex_groups[g.group].remove([i])
  for g,val in w.items():mesh.vertex_groups[g].add([i],val,'REPLACE')
  weights[i]=w
after=stats(sample());cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'wrist_front.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'before':before,'after':after,'iterations':iteration+1,'region_vertices':len(region),'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons),'unweighted':sum(not v.groups for v in mesh.data.vertices),'note':'One static riding pose; not a complete collision or animation test.'}
with open(os.path.join(out,'wrist_validation.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
