import bpy, os, math, json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'rig_deform_test_v01','Pig_Rig_Deform_Test_v01.blend');out=os.path.join(root,'rig_deform_test_v03');os.makedirs(out,exist_ok=True);dst=os.path.join(out,'Pig_Rig_Deform_Test_v03.blend')
if os.path.exists(dst):raise RuntimeError('destination exists')
bpy.ops.wm.open_mainfile(filepath=src);mesh=bpy.data.objects['Pig_TestMesh'];rig=bpy.data.objects['Pig_TestRig'];scene=bpy.context.scene
names={g.index:g.name for g in mesh.vertex_groups};indices={g.name:g.index for g in mesh.vertex_groups};legnames=['upper_leg.L','upper_leg.R','lower_leg.L','lower_leg.R'];body=mesh.vertex_groups['spine']
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
def coat_factor(v):
 p=mesh.matrix_world@v.co;rad=math.sqrt((p.x/.64)**2+(p.y/.45)**2);return smooth(.46,.78,rad)*smooth(-.76,-.59,p.z)*(1-smooth(-.30,-.15,p.z))
hem=[v.index for v in mesh.data.vertices if coat_factor(v)>.8]
legfoot=[v.index for v in mesh.data.vertices if (mesh.matrix_world@v.co).z<-.75]
def setpose(active):
 for b in rig.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0)
 if active:
  rig.pose.bones['upper_leg.L'].rotation_euler=(.8,0,0);rig.pose.bones['lower_leg.L'].rotation_euler=(-.75,0,0);rig.pose.bones['upper_leg.R'].rotation_euler=(-.45,0,0)
 bpy.context.view_layer.update()
def positions():
 e=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();p=[e.matrix_world@v.co for v in m.vertices];e.to_mesh_clear();return p
setpose(False);base=positions();setpose(True);before=positions()
changed=0;removed_total=0.
for v in mesh.data.vertices:
 factor=coat_factor(v)
 if factor<.001:continue
 current={names[g.group]:g.weight for g in v.groups if g.group in names};removed=0.
 for name in legnames:
  w=current.get(name,0.);new=w*(1-factor*.96)
  if w>0:mesh.vertex_groups[name].add([v.index],new,'REPLACE');removed+=w-new
 if removed>0:
  body.add([v.index],current.get('spine',0.)+removed,'REPLACE');changed+=1;removed_total+=removed
setpose(False);after_rest=positions();setpose(True);after=positions()
def stats(ids,posed,rest):
 vals=[(posed[i]-rest[i]).length for i in ids];return {'count':len(vals),'mean':sum(vals)/len(vals) if vals else 0,'max':max(vals) if vals else 0}
report={'changed_vertices':changed,'selected_hem_vertices':len(hem),'hem_displacement_before':stats(hem,before,base),'hem_displacement_after':stats(hem,after,after_rest),'foot_displacement_before':stats(legfoot,before,base),'foot_displacement_after':stats(legfoot,after,after_rest),'rest_max_shift':max((a-b).length for a,b in zip(base,after_rest))}
scene.render.filepath=os.path.join(out,'deform_hip_knee_after.png');bpy.ops.render.render(write_still=True)
for b in rig.pose.bones:b.rotation_euler=(0,0,0)
bpy.context.view_layer.update();scene.render.filepath=os.path.join(out,'deform_rest_after.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dst)
with open(os.path.join(out,'weight_comparison.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
