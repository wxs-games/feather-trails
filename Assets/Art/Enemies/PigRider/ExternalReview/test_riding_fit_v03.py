import bpy,os,json,math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'riding_pose_fit_v02','Pig_Scooter_Fit_Test_v02.blend');out=os.path.join(root,'riding_pose_fit_v03');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Scooter_Fit_Test_v03.blend');img=os.path.join(out,'riding_fit_v03.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];rig.pose.bones['spine'].rotation_mode='XYZ';rig.pose.bones['spine'].rotation_euler.x=.85
controls=bpy.data.collections.new('Pose_Fit_Controls');scene.collection.children.link(controls)
# IK anchors are local test-only objects; originals remain unchanged.
anchors={'forearm.L':(-.56,-.30,1.32),'forearm.R':(-.56,.30,1.32),'lower_leg.L':(0,-.18,.65),'lower_leg.R':(0,.18,.65)}
for n,xyz in anchors.items():
 target=bpy.data.objects.new('Fit_Target_'+n,None);controls.objects.link(target);target.location=xyz;target.empty_display_size=.08
 c=rig.pose.bones[n].constraints.new('IK');c.name='Preview_Fit_IK';c.target=target;c.chain_count=2
bpy.context.view_layer.update();result={}
for n,xyz in anchors.items():
 actual=rig.matrix_world@rig.pose.bones[n].tail;target=Vector(xyz);result[n]={'bone_tail':list(actual),'target':list(target),'gap':(actual-target).length}
scene.render.filepath=img;bpy.ops.wm.save_as_mainfile(filepath=dest);bpy.ops.render.render(write_still=True)
with open(os.path.join(out,'riding_fit_report.json'),'w') as f:json.dump({'test':'static IK preview','bone_to_target':result,'note':'Targets approximate grip and footboard; evaluate visible mesh contact and clothing.'},f,indent=2)
print('RESULT',json.dumps(result),flush=True)
