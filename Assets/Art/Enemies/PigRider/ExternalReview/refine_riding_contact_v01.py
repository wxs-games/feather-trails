import bpy,os,json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_proportions_v02','Pig_Scooter_Proportions_v02.blend');out=os.path.join(root,'riding_contact_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Contact_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output already exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;mesh=bpy.data.objects['Pig_TestMesh'];rig=bpy.data.objects['Pig_TestRig']
for side,sign in [('L',-1),('R',1)]:
 t=bpy.data.objects['Fit_Target_forearm.'+side];t.location.x=-.25;t.location.z=1.59
 t=bpy.data.objects['Fit_Target_lower_leg.'+side];t.location.y=sign*.11
bpy.context.view_layer.update();ob=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());ev=ob.to_mesh();groups={g.index:g.name for g in mesh.vertex_groups};report={}
for side,sign in [('L',1),('R',-1)]:
 hand=[];foot=[]
 for i,v in enumerate(mesh.data.vertices):
  rest=mesh.matrix_basis@v.co;w={groups[g.group]:g.weight for g in v.groups};pt=ob.matrix_world@ev.vertices[i].co
  if sign*rest.x>.68 and rest.z>0 and w.get('forearm.'+side,0)>.15:hand.append(pt)
  if sign*rest.x>.10 and rest.z<-.72 and w.get('lower_leg.'+side,0)>.15:foot.append(pt)
 def stats(a):return {'count':len(a),'center':[sum(p[j] for p in a)/len(a) for j in range(3)],'min':[min(p[j] for p in a) for j in range(3)],'max':[max(p[j] for p in a) for j in range(3)]}
 report[side]={'hand':stats(hand),'foot':stats(foot)}
ob.to_mesh_clear();cam=scene.camera;target=Vector((-.05,0,1.2));scene.cycles.samples=32
for name,location in [('side',(0,-7,2.3)),('front',(-6,0,2.5)),('overview',(3,-6,3.1))]:
 cam.location=location;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.7;scene.render.filepath=os.path.join(out,'contact_'+name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest)
with open(os.path.join(out,'contact_report.json'),'w') as f:json.dump({'sampled_vertices':report,'handle_bounds':{'x':[-.325,-.235],'y':[-.405,.405],'z':[1.455,1.545]},'footboard_top':.6,'note':'Approximate regions selected by rest coordinates and vertex weights; not full surface-intersection testing.'},f,indent=2)
print('RESULT',json.dumps(report),flush=True)
