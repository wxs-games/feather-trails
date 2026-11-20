import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_pose_fit_v04','Pig_Scooter_Fit_Test_v04.blend');out=os.path.join(root,'riding_proportions_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Proportions_v02.blend');img=os.path.join(out,'riding_proportions_v02.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];col=bpy.data.collections.get('Scooter_Fit_Test')
if not col:raise RuntimeError('Scooter collection missing')
# Bring upper steering assembly closer and slightly higher, blending into its stationary lower fork.
prefixes=('Front_fork','Scooter_front_fork_detail','Handlebar','Mirror_stem','Mirror','Headlamp','Basket_')
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
changed=[]
for obj in col.objects:
 if obj.type!='MESH' or not obj.name.startswith(prefixes) or obj.hide_render:continue
 if not obj.name.startswith(('Front_fork','Scooter_front_fork_detail')):
  obj.location.x+=.28;obj.location.z+=.18;changed.append(obj.name);continue
 inv=obj.matrix_world.inverted();count=0
 for v in obj.data.vertices:
  w=obj.matrix_world@v.co;alpha=smooth((w.z-.42)/.72)
  if alpha>0:
   w.x+=.28*alpha;w.z+=.18*alpha;v.co=inv@w;count+=1
 obj.data.update()
 if count:changed.append(obj.name)
# Lower seat and rider slightly, retain separate meshes and test rig.
for obj in col.objects:
 if obj.name=='Seat':obj.location.z-=.10
 elif obj.name=='Seat_post':obj.location.z-=.05;obj.scale.z*=.8
rig.location.z-=.10;rig.pose.bones['spine'].rotation_euler.x=.45
for name in ('forearm.L','forearm.R'):
 t=bpy.data.objects['Fit_Target_'+name];t.location.x+=.28;t.location.z+=.18
for name in ('lower_leg.L','lower_leg.R'):
 t=bpy.data.objects['Fit_Target_'+name];t.location.z=.65
bpy.context.view_layer.update();result={}
for name in ('forearm.L','forearm.R','lower_leg.L','lower_leg.R'):
 p=rig.matrix_world@rig.pose.bones[name].tail;t=bpy.data.objects['Fit_Target_'+name].matrix_world.translation;result[name]={'tail':list(p),'target':list(t),'gap':(p-t).length}
scene.render.filepath=img;scene.cycles.samples=32;bpy.ops.wm.save_as_mainfile(filepath=dest);bpy.ops.render.render(write_still=True)
report={'changed_scooter_parts':changed,'steering_upper_offset':[.28,0,.18],'seat_offset_z':-.10,'spine_forward_radians':.45,'bone_to_approx_target':result,'limitation':'Static visual prototype; bone endpoints are not exact hand/foot surface contacts.'}
with open(os.path.join(out,'proportions_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
