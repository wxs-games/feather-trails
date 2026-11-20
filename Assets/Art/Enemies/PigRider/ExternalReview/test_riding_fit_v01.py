import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';pig=os.path.join(root,'rig_deform_test_v05','Pig_Rig_Deform_Test_v05.blend');scooter=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\PigRider_models_draft_v02.blend';out=os.path.join(root,'riding_pose_fit_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Fit_Test_v01.blend');img=os.path.join(out,'riding_fit_v01.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('Destination exists')
bpy.ops.wm.open_mainfile(filepath=pig);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
with bpy.data.libraries.load(scooter,link=False) as (source,target):target.collections=['Scooter']
col=target.collections[0];col.name='Scooter_Fit_Test';scene.collection.children.link(col)
rig.location=(.38,0,1.53);rig.rotation_euler=(0,0,-math.pi/2)
for n in ('upper_leg.L','upper_leg.R'):rig.pose.bones[n].rotation_mode='XYZ';rig.pose.bones[n].rotation_euler=(1.1,0,0)
for n in ('lower_leg.L','lower_leg.R'):rig.pose.bones[n].rotation_mode='XYZ';rig.pose.bones[n].rotation_euler=(-.65,0,0)
for name,z in [('upper_arm.L',-.9),('upper_arm.R',.9)]:rig.pose.bones[name].rotation_mode='XYZ';rig.pose.bones[name].rotation_euler=(.1,0,z)
bpy.context.view_layer.update()
points={}
for n in ('forearm.L','forearm.R','lower_leg.L','lower_leg.R','root'):
 b=rig.pose.bones[n];points[n]={'head':list(rig.matrix_world@b.head),'tail':list(rig.matrix_world@b.tail)}
handles=[Vector((-.56,-.26,1.32)),Vector((-.56,.26,1.32))];hand_gaps={}
for n in ('forearm.L','forearm.R'):
 p=Vector(points[n]['tail']);hand_gaps[n]=min((p-h).length for h in handles)
seat=bpy.data.objects.get('Seat');seat_bounds=[seat.matrix_world@Vector(c) for c in seat.bound_box] if seat else [];seat_top=max(v.z for v in seat_bounds) if seat_bounds else None
scene.camera.location=(3,-6,3.1);target=Vector((-.1,0,1.35));scene.camera.rotation_euler=(target-scene.camera.location).to_track_quat('-Z','Y').to_euler();scene.camera.data.type='ORTHO';scene.camera.data.ortho_scale=3.7;scene.render.filepath=img;scene.cycles.samples=32
bpy.ops.wm.save_as_mainfile(filepath=dest);bpy.ops.render.render(write_still=True)
result={'seat_top':seat_top,'rider_root_location':list(rig.location),'bone_points':points,'approx_hand_to_bar_gaps':hand_gaps,'limitations':'Static pose, gaps compare bone endpoints with approximate grip points, not actual finger contact.'}
with open(os.path.join(out,'riding_fit_report.json'),'w') as f:json.dump(result,f,indent=2)
print('RESULT',json.dumps(result),flush=True)
