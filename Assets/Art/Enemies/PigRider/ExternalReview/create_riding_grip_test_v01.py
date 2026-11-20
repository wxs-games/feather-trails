import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_contact_v01','Pig_Scooter_Contact_v01.blend');out=os.path.join(root,'riding_grip_test_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Grip_Test_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
for side,sign in [('L',1),('R',-1)]:
 parent=rig.data.edit_bones['forearm.'+side];hand=rig.data.edit_bones.new('hand.'+side);hand.head=(sign*.69,0,.065);hand.tail=(sign*.78,0,.065);hand.parent=parent
 for idx,y in enumerate((-.075,0,.075)):
  b=rig.data.edit_bones.new('finger%d.%s'%(idx+1,side));b.head=(sign*.755,y,.065);b.tail=(sign*.875,y,.065);b.parent=hand
bpy.ops.object.mode_set(mode='OBJECT')
for side in ('L','R'):
 for n in ['hand.'+side]+['finger%d.%s'%(i,side) for i in (1,2,3)]:mesh.vertex_groups.new(name=n)
names={g.index:g.name for g in mesh.vertex_groups};changed={'L':0,'R':0}
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 for side,sign in [('L',1),('R',-1)]:
  weight=next((g.weight for g in v.groups if names.get(g.group)=='forearm.'+side),0.)
  if weight<.001 or sign*p.x<.64 or p.z<-.05 or p.z>.24:continue
  hand_factor=smooth(.64,.745,sign*p.x);finger_factor=smooth(.745,.83,sign*p.x)
  transfer=weight*hand_factor
  if transfer<.00001:continue
  mesh.vertex_groups['forearm.'+side].add([v.index],weight-transfer,'REPLACE')
  hand_w=transfer*(1-finger_factor);mesh.vertex_groups['hand.'+side].add([v.index],hand_w,'REPLACE')
  influences=[max(0.,1.-abs(p.y-y)/.10) for y in (-.075,0,.075)];total=sum(influences)
  if total<1e-8:influences=[1.,0.,0.] if p.y<0 else [0.,0.,1.];total=1.
  for i,inf in enumerate(influences,1):
   if inf>0:mesh.vertex_groups['finger%d.%s'%(i,side)].add([v.index],transfer*finger_factor*inf/total,'REPLACE')
  changed[side]+=1
# Pose is a prototype only; finger joints will be refined if the low-poly surface cannot support a clean curl.
for side,sign in [('L',1),('R',-1)]:
 for i in (1,2,3):
  b=rig.pose.bones['finger%d.%s'%(i,side)];b.rotation_mode='XYZ';b.rotation_euler=(sign*.55,0,0)
bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.05,0,1.2));scene.cycles.samples=32
for name,loc in [('front',(-6,0,2.5)),('side',(0,-7,2.3))]:
 cam.location=loc;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.7;scene.render.filepath=os.path.join(out,'grip_'+name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'new_bones':['hand.L','finger1.L','finger2.L','finger3.L','hand.R','finger1.R','finger2.R','finger3.R'],'adjusted_vertices':changed,'bone_count':len(rig.data.bones),'unweighted_vertices':sum(not v.groups for v in mesh.data.vertices),'note':'Prototype static grip, finger weight assignment based on hand-space bands; no continuous animation or Unity test.'}
with open(os.path.join(out,'grip_test_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
