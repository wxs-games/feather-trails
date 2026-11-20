import bpy,json,sys,math,itertools
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import grip_contact_tools as g
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_repair_v06/Pig_Grip_Repair_Work.blend'))
r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];d=g.setup(m,r)
worldrot={s:(r.matrix_world@r.pose.bones['hand.'+s].matrix).to_quaternion() for s in ('L','R')}
thumb={b.name:b.rotation_quaternion.copy() for b in r.pose.bones if b.name.startswith('thumb')}
base={b.name:b.matrix_basis.copy() for b in r.pose.bones};targets={s:bpy.data.objects['Fit_Target_forearm.'+s].location.copy() for s in ('L','R')}
results=[]
for twist,lift_z,lift_x in itertools.product([-1.8,-1.2,-.6],[0,.02,.04,.08,.12],[0,.04,.08]):
 for name,mat in base.items():r.pose.bones[name].matrix_basis=mat
 for s,sign in [('L',1),('R',-1)]:r.pose.bones['forearm.'+s].rotation_euler.y=twist*sign;bpy.data.objects['Fit_Target_forearm.'+s].location=targets[s]
 states=[]
 for curl in [0,.2,.4,.6,.8,1]:
  lift=1-curl+.25*math.sin(math.pi*curl)
  for side,sign in [('L',1),('R',-1)]:
   target=bpy.data.objects['Fit_Target_forearm.'+side];desired=Vector((-.13+lift_x*lift,-sign*.31,1.58+lift_z*lift))
   for _ in range(50):
    bpy.context.view_layer.update();error=desired-r.matrix_world@r.pose.bones['hand.'+side].head
    if error.length<.00001:break
    target.location+=error*.6
   bpy.context.view_layer.update();b=r.pose.bones['hand.'+side];world=worldrot[side].to_matrix().to_4x4();world.translation=r.matrix_world@b.head;b.matrix=r.matrix_world.inverted()@world
   for i in (1,2,3):
    r.pose.bones[f'finger{i}.{side}'].rotation_euler.x=-.3*curl;r.pose.bones[f'finger{i}_tip.{side}'].rotation_euler.x=-.8*curl
   for name in ('thumb.'+side,'thumb_tip.'+side):r.pose.bones[name].rotation_quaternion=Quaternion().slerp(thumb[name],curl)
  states.append(g.measure(m,d))
 pen=max(h['max_depth_m'] for s in states for h in s['hands'].values());cross=max(s['hand_bar_crossing_face_pairs'] for s in states);edge=max(s['edge_max'] for s in states)
 result={'twist':twist,'lift_z':lift_z,'lift_x':lift_x,'max_pen':pen,'cross':cross,'edge_max':edge,'states':states}
 result['score']=10000*pen+cross+max(0,edge-1.8)*2
 results.append(result)
results.sort(key=lambda x:x['score']);(root/'grip_repair_v06/path_search.json').write_text(json.dumps(results,indent=2))
for x in results[:8]:print('PATH',json.dumps({k:v for k,v in x.items() if k!='states'}),flush=True)
