import bpy,os,json,collections
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_grip_test_v02','Pig_Scooter_Grip_Test_v02.blend');out=os.path.join(root,'hand_weight_refine_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Weight_Refine_v01.blend')
if os.path.exists(dest):raise RuntimeError('Destination exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh'];names={g.index:g.name for g in mesh.vertex_groups};deform={g.index for g in mesh.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
vertices=mesh.data.vertices;adj=[[] for v in vertices]
for e in mesh.data.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
hand=set()
for v in vertices:
 p=mesh.matrix_basis@v.co
 if abs(p.x)>.69 and -.05<p.z<.24 and any(names.get(g.group,'').startswith(('hand.','finger')) and g.weight>.01 for g in v.groups):hand.add(v.index)
if len(hand)<50:raise RuntimeError('Hand selection too small')
weights=[{g.group:g.weight for g in v.groups if g.group in deform and g.weight>.000001} for v in vertices]
def positions():
 bpy.context.view_layer.update();o=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh();pts=[o.matrix_world@v.co for v in m.vertices];o.to_mesh_clear();return pts
rig.data.pose_position='REST';rest=positions();rig.data.pose_position='POSE';before=positions()
def edge_stats(pts):
 vals=[]
 for e in mesh.data.edges:
  a,b=e.vertices
  if a not in hand or b not in hand:continue
  base=(rest[a]-rest[b]).length
  if base>.001:vals.append((pts[a]-pts[b]).length/base)
 vals.sort();return {'edge_count':len(vals),'p95_ratio':vals[int((len(vals)-1)*.95)],'max_ratio':max(vals),'over_1_8':sum(x>1.8 for x in vals)}
before_stats=edge_stats(before)
# Smooth only the hand weights using neighbouring hand vertices. Keep the rest unchanged.
for _ in range(3):
 updated=list(weights)
 for i in hand:
  neighbours=[j for j in adj[i] if j in hand]
  if not neighbours:continue
  avg=collections.defaultdict(float)
  for j in neighbours:
   for k,w in weights[j].items():avg[k]+=w/len(neighbours)
  keys=set(weights[i])|set(avg);updated[i]={k:weights[i].get(k,0)*.65+avg.get(k,0)*.35 for k in keys}
 weights=updated
max_before=max(len([g for g in vertices[i].groups if g.group in deform and g.weight>.0001]) for i in hand)
for i in hand:
 w=sorted(weights[i].items(),key=lambda p:p[1],reverse=True)[:4];total=sum(x[1] for x in w)
 if total<=0:raise RuntimeError('Lost weights')
 for g in list(vertices[i].groups):
  if g.group in deform:mesh.vertex_groups[g.group].remove([i])
 for idx,value in w:mesh.vertex_groups[idx].add([i],value/total,'REPLACE')
after=positions();after_stats=edge_stats(after)
# Record a close front view as well as a full view.
cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'hands_front.png');bpy.ops.render.render(write_still=True)
cam.location=(3,-6,3.1);target=Vector((-.05,0,1.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.7;scene.render.filepath=os.path.join(out,'rider_overview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'target_hand_vertices':len(hand),'max_influences_before':max_before,'max_influences_after':max(len([g for g in vertices[i].groups if g.group in deform and g.weight>.0001]) for i in hand),'edge_stretch_before':before_stats,'edge_stretch_after':after_stats,'mesh_triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons),'note':'Only selected hand weights smoothed; mesh topology unchanged; static-pose comparison is not a full animation or collision test.'}
with open(os.path.join(out,'hand_weight_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
