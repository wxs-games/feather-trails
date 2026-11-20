import bpy, os, json, math
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview'
src=os.path.join(root,'retopo_trial_v03','Pig_Retopo_Trial_v03.fbx');out=os.path.join(root,'rig_deform_test_v01');os.makedirs(out,exist_ok=True)
blend=os.path.join(out,'Pig_Rig_Deform_Test_v01.blend')
if os.path.exists(blend):raise RuntimeError('Output already exists')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False);bpy.ops.import_scene.fbx(filepath=src,use_image_search=False)
mesh=next(o for o in bpy.context.scene.objects if o.type=='MESH');mesh.name='Pig_TestMesh'
# Build an experimental Generic skeleton; coordinates follow the original model bounds.
bpy.ops.object.armature_add(enter_editmode=True,location=(0,0,0));rig=bpy.context.object;rig.name='Pig_TestRig';bones=rig.data.edit_bones;bones.remove(bones[0])
def bone(name,a,b,parent=None):
 e=bones.new(name);e.head=a;e.tail=b
 if parent:e.parent=bones[parent]
 return e
bone('root',(0,0,-.66),(0,0,-.43));bone('spine',(0,0,-.43),(0,0,.28),'root');bone('head',(0,0,.28),(0,0,.82),'spine')
for side,sign in [('L',1),('R',-1)]:
 bone('upper_arm.'+side,(sign*.30,0,.20),(sign*.60,0,.16),'spine');bone('forearm.'+side,(sign*.60,0,.16),(sign*.82,-.01,.15),'upper_arm.'+side)
 bone('upper_leg.'+side,(sign*.23,0,-.45),(sign*.23,0,-.68),'root');bone('lower_leg.'+side,(sign*.23,0,-.68),(sign*.23,-.03,-.87),'upper_leg.'+side)
bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO');print('AUTO_WEIGHT',len(mesh.vertex_groups),[(m.name,m.type) for m in mesh.modifiers],flush=True)
missing=sum(1 for v in mesh.data.vertices if not v.groups)
# Make front-oblique visual checks on the original baked material, leaving the source untouched.
scene=bpy.context.scene;center=Vector((0,0,0));bpy.ops.object.camera_add(location=(2.8,-5.8,1.6));cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=2.9;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-3,-5,7));bpy.context.object.data.energy=2000;bpy.context.object.data.size=6
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.render.resolution_x=900;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.world.color=(.32,.32,.32);scene.render.image_settings.file_format='PNG'
poses={'rest':{},'arms':{'upper_arm.L':(0,0,-.7),'upper_arm.R':(0,0,.7),'forearm.L':(0,.35,0),'forearm.R':(0,-.35,0)},'legs':{'upper_leg.L':(.65,0,0),'upper_leg.R':(-.4,0,0),'lower_leg.L':(-.35,0,0)}}
for label,values in poses.items():
 for b in rig.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0)
 for name,rot in values.items():rig.pose.bones[name].rotation_euler=rot
 bpy.context.view_layer.update();scene.render.filepath=os.path.join(out,'deform_'+label+'.png');bpy.ops.render.render(write_still=True);print('RENDER',label,flush=True)
for b in rig.pose.bones:b.rotation_euler=(0,0,0)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=blend)
report={'mesh_vertices':len(mesh.data.vertices),'triangles':sum(len(f.vertices)-2 for f in mesh.data.polygons),'bones':len(rig.data.bones),'vertex_groups':len(mesh.vertex_groups),'unweighted_vertices':missing,'poses':list(poses)}
with open(os.path.join(out,'rig_deform_report.json'),'w') as f:json.dump(report,f,indent=2)
print('REPORT',json.dumps(report),flush=True)
