import bpy,os,json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_pose_fit_v03','Pig_Scooter_Fit_Test_v03.blend');out=os.path.join(root,'riding_pose_fit_v04');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Fit_Test_v04.blend');img=os.path.join(out,'riding_fit_v04.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];rig.pose.bones['spine'].rotation_euler.x=.65
for side in ('L','R'):bpy.data.objects['Fit_Target_lower_leg.'+side].location.z=.80
bpy.context.view_layer.update();result={}
for name in ('forearm.L','forearm.R','lower_leg.L','lower_leg.R'):
 p=rig.matrix_world@rig.pose.bones[name].tail;t=bpy.data.objects['Fit_Target_'+name].matrix_world.translation;result[name]={'tail':list(p),'target':list(t),'gap':(p-t).length}
scene.render.filepath=img;bpy.ops.wm.save_as_mainfile(filepath=dest);bpy.ops.render.render(write_still=True)
with open(os.path.join(out,'riding_fit_report.json'),'w') as f:json.dump(result,f,indent=2)
print('RESULT',json.dumps(result),flush=True)
