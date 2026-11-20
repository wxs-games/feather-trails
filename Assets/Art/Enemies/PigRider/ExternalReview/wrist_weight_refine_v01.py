import bpy,os,json,collections
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_weld_trial_v01','Pig_Hand_Weld_Trial_v01.blend');out=os.path.join(root,'wrist_weight_refine_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Wrist_Weight_Refine_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_Weld_TestMesh'];deform={g.index for g in mesh.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform};adj=[[] for _ in mesh.data.vertices]
for e in mesh.data.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
region=set()
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 if abs(p.x)>.59 and -.10<p.z<.25 and abs(p.y)<.25:region.add(v.index)
weights=[{g.group:g.weight for g in v.groups if g.group in deform and g.weight>1e-6} for v in mesh.data.vertices]
def sample():
 bpy.context.view_layer.update();o=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());me=o.to_mesh();pts=[o.matrix_world@v.co for v in me.vertices];o.to_mesh_clear();return pts
rig.data.pose_position='REST';rest=sample();rig.data.pose_position='POSE';before=sample()
def metrics(pts):
 ratios=[]
 for e in mesh.data.edges:
  a,b=e.vertices
  if a not in region or b not in region:continue
  d=(rest[a]-rest[b]).length
  if d>.001:ratios.append((pts[a]-pts[b]).length/d)
 ratios.sort();return {'edges':len(ratios),'p95':ratios[int(.95*(len(ratios)-1))],'maximum':max(ratios),'over_2':sum(r>2 for r in ratios)}
before_m=metrics(before)
for step in range(20):
 result=list(weights)
 for i in region:
  near=[j for j in adj[i] if j in region]
  if not near:continue
  avg=collections.defaultdict(float)
  for j in near:
   for g,w in weights[j].items():avg[g]+=w/len(near)
  keys=set(weights[i])|set(avg);result[i]={g:weights[i].get(g,0)*.6+avg.get(g,0)*.4 for g in keys}
 weights=result
for i in region:
 values=sorted(weights[i].items(),key=lambda v:v[1],reverse=True)[:4];total=sum(w for _,w in values)
 if total<1e-6:continue
 for g in list(mesh.data.vertices[i].groups):
  if g.group in deform:mesh.vertex_groups[g.group].remove([i])
 for idx,w in values:mesh.vertex_groups[idx].add([i],w/total,'REPLACE')
after=sample();after_m=metrics(after)
cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'weld_front.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'target_vertices':len(region),'before':before_m,'after':after_m,'unweighted_vertices':sum(not v.groups for v in mesh.data.vertices),'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons)}
with open(os.path.join(out,'weld_weight_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
