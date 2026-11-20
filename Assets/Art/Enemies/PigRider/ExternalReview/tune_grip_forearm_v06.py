import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
import grip_contact_tools as g
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_repair_v06/Pig_Grip_Repair_Work.blend'))
r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];data=g.setup(m,r)
base={n:b.matrix_basis.copy() for n,b in r.pose.bones.items()};targets={s:bpy.data.objects['Fit_Target_forearm.'+s].location.copy() for s in ('L','R')}
results=[]
for angle in [-2.4,-1.8,-1.2,-.6,0,.6,1.2,1.8,2.4]:
 for name,mat in base.items():r.pose.bones[name].matrix_basis=mat
 for side,sign in [('L',1),('R',-1)]:
  b=r.pose.bones['forearm.'+side];b.rotation_mode='XYZ';b.rotation_euler.y=sign*angle
  t=bpy.data.objects['Fit_Target_forearm.'+side];t.location=targets[side]
  for _ in range(40):
   bpy.context.view_layer.update();error=Vector((-.13,-sign*.31,1.58))-r.matrix_world@r.pose.bones['hand.'+side].head
   if error.length<.00005:break
   t.location+=error*.5
  bpy.context.view_layer.update();b=r.pose.bones['hand.'+side];world=(Matrix.Diagonal(Vector((-sign,-sign,1)))@b.bone.matrix_local.to_3x3()).to_4x4();world.translation=r.matrix_world@b.head;b.matrix=r.matrix_world.inverted()@world
 bpy.context.view_layer.update();res=g.measure(m,data);res['angle']=angle
 results.append(res);print('ANGLE',angle,'MAX',res['edge_max'],'P95',res['edge_p95'],'CROSS',res['bar_surface_crossing_face_pairs'],flush=True)
(root/'grip_repair_v06/twist_search.json').write_text(json.dumps(results,indent=2))

