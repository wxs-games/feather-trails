import bpy,json,sys,itertools,math
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import grip_contact_tools as g
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_repair_v03/Pig_Grip_Repair_Work.blend'))
r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];data=g.setup(m,r)
targets={s:bpy.data.objects['Fit_Target_forearm.'+s].location.copy() for s in ('L','R')}
base={n:b.matrix_basis.copy() for n,b in r.pose.bones.items()};results=[]
for x,z,pitch in itertools.product([-.13,-.15,-.17,-.19],[1.58,1.60,1.62,1.64],[-.25,0,.25]):
 for name,mat in base.items():r.pose.bones[name].matrix_basis=mat
 for side,sign in [('L',1),('R',-1)]:
  target=bpy.data.objects['Fit_Target_forearm.'+side];target.location=targets[side]
  for _ in range(40):
   bpy.context.view_layer.update();error=Vector((x,-sign*.31,z))-r.matrix_world@r.pose.bones['hand.'+side].head
   if error.length<.00005:break
   target.location+=error*.6
  bpy.context.view_layer.update();b=r.pose.bones['hand.'+side]
  orientation=Matrix.Rotation(pitch,3,'Y')@Matrix.Diagonal(Vector((-sign,-sign,1)))
  world=(orientation@b.bone.matrix_local.to_3x3()).to_4x4();world.translation=r.matrix_world@b.head;b.matrix=r.matrix_world.inverted()@world
 bpy.context.view_layer.update()
 for proximal,distal in itertools.product([-.3,-.65],[-.8,-1.15]):
  for side in ('L','R'):
   for i in (1,2,3):
    r.pose.bones[f'finger{i}.{side}'].rotation_euler.x=proximal;r.pose.bones[f'finger{i}_tip.{side}'].rotation_euler.x=distal
  res=g.measure(m,data);pen=max(h['max_depth_m'] for h in res['hands'].values());gap=max(h['min_surface_distance_m'] for h in res['hands'].values())
  res['parameters']=[x,z,pitch,proximal,distal]
  res['score']=pen*5000+res['bar_surface_crossing_face_pairs']*.08+gap*1200+max(0,res['edge_p95']-1.5)*10
  results.append(res)
results.sort(key=lambda x:x['score']);(root/'grip_repair_v03/fit_search.json').write_text(json.dumps(results,indent=2))
for res in results[:8]:print('FIT',json.dumps(res),flush=True)
# Diagnose which rest edges/parts account for the strongest deformation and bar intersections.
points,polys=g.evaluated(m);rest,edges,_,bar=data
hot=sorted([((points[a]-points[b]).length/(rest[a]-rest[b]).length,a,b) for a,b in edges],reverse=True)[:12]
print('HOT',[(round(t,2),list(m.matrix_basis@m.data.vertices[a].co),list(m.matrix_basis@m.data.vertices[b].co)) for t,a,b in hot],flush=True)
