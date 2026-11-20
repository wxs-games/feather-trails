import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_pose_fit_v01','Pig_Scooter_Fit_Test_v01.blend');out=os.path.join(root,'riding_pose_fit_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Fit_Test_v02.blend');img=os.path.join(out,'riding_fit_v02.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig']
for n in ('upper_leg.L','upper_leg.R'):rig.pose.bones[n].rotation_euler.x=-1.1
for n in ('lower_leg.L','lower_leg.R'):rig.pose.bones[n].rotation_euler.x=.65
bpy.context.view_layer.update()
points={}
for n in ('forearm.L','forearm.R','lower_leg.L','lower_leg.R','root'):
 b=rig.pose.bones[n];points[n]={'head':list(rig.matrix_world@b.head),'tail':list(rig.matrix_world@b.tail)}
handles=[Vector((-.56,-.26,1.32)),Vector((-.56,.26,1.32))]
hand_gaps={n:min(((rig.matrix_world@rig.pose.bones[n].tail)-h).length for h in handles) for n in ('forearm.L','forearm.R')}
scene.render.filepath=img;bpy.ops.wm.save_as_mainfile(filepath=dest);bpy.ops.render.render(write_still=True)
result={'bone_points':points,'approx_hand_to_bar_gaps':hand_gaps,'footboard_top_approx':.60,'seat_top_approx':1.08,'note':'Static rough fit; bone endpoints are not exact surface-contact points.'}
with open(os.path.join(out,'riding_fit_report.json'),'w') as f:json.dump(result,f,indent=2)
print('RESULT',json.dumps(result),flush=True)
