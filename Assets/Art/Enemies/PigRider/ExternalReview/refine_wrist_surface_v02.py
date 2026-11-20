import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'wrist_weight_refine_v03','Pig_Wrist_Weight_Refine_v03.blend');out=os.path.join(root,'wrist_surface_refine_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Wrist_Surface_Refine_v02.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_Weld_TestMesh'];adj=[[] for v in mesh.data.vertices]
for e in mesh.data.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
def smoothstep(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
factors=[]
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co;x=abs(p.x)
 factor=smoothstep(.57,.65,x)*(1-smoothstep(.77,.85,x))*smoothstep(-.14,-.06,p.z)*(1-smoothstep(.20,.28,p.z))*(1-smoothstep(.21,.30,abs(p.y)))
 factors.append(factor)
selected=[i for i,x in enumerate(factors) if x>.05];original=[v.co.copy() for v in mesh.data.vertices];coords=list(original)
for iteration in range(25):
 nxt=list(coords)
 for i in selected:
  if not adj[i]:continue
  avg=sum((coords[j] for j in adj[i]),Vector())/len(adj[i]);nxt[i]=coords[i]+(avg-coords[i])*(.48*factors[i])
 coords=nxt
for i in selected:mesh.data.vertices[i].co=coords[i]
mesh.data.update();bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'wrist_front.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
mov=[(coords[i]-original[i]).length for i in selected];report={'modified_vertices':len(selected),'mean_rest_mesh_change':sum(mov)/len(mov),'max_rest_mesh_change':max(mov),'note':'Smoothed localized rest surface; texture pixels unchanged. Static visual test only.'}
with open(os.path.join(out,'surface_refine_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
