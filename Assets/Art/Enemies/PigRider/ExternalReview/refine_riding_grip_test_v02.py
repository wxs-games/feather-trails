import bpy,os,json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_grip_test_v01','Pig_Scooter_Grip_Test_v01.blend');out=os.path.join(root,'riding_grip_test_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Grip_Test_v02.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
for side in ('L','R'):
 for i in (1,2,3):rig.pose.bones['finger%d.%s'%(i,side)].rotation_euler.x=-.45
bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.05,0,1.2));scene.cycles.samples=32
for name,loc in [('front',(-6,0,2.5)),('side',(0,-7,2.3)),('overview',(3,-6,3.1))]:
 cam.location=loc;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.7;scene.render.filepath=os.path.join(out,'grip_'+name+'.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest);report={'bone_count':len(rig.data.bones),'finger_bones':6,'hand_bones':2,'unweighted_vertices':sum(not v.groups for v in mesh.data.vertices),'pose':'static','finger_curl_radians':-.45,'limits':'Low-poly fingers are not individually segmented; visual contact does not prove collision-free animated grip.'}
with open(os.path.join(out,'grip_test_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
