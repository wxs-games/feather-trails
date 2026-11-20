import bpy,os,json,math
from mathutils import Matrix,Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';source=os.path.join(root,'rig_deform_test_v03','Pig_Rig_Deform_Test_v03.blend');out=os.path.join(root,'rig_sit_corrective_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Sit_Corrective_Test_v02.blend')
if os.path.exists(dest):raise RuntimeError('output already exists')
bpy.ops.wm.open_mainfile(filepath=source);mesh=bpy.data.objects['Pig_TestMesh'];rig=bpy.data.objects['Pig_TestRig'];scene=bpy.context.scene
for b in rig.pose.bones:b.rotation_mode='XYZ';b.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
def evaluated():
 o=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());m=o.to_mesh();r=[v.co.copy() for v in m.vertices];o.to_mesh_clear();return r
rest=evaluated()
for n in ('upper_leg.L','upper_leg.R'):rig.pose.bones[n].rotation_euler.x=1.1
for n in ('lower_leg.L','lower_leg.R'):rig.pose.bones[n].rotation_euler.x=-.65
bpy.context.view_layer.update();posed=evaluated();scene.render.filepath=os.path.join(out,'sit_before.png');bpy.ops.render.render(write_still=True)
mesh.shape_key_add(name='Basis');key=mesh.shape_key_add(name='Sit_Coat_Corrective');groups={g.index:g.name for g in mesh.vertex_groups};convert=rig.matrix_world.inverted()@mesh.matrix_world;unconvert=convert.inverted();transforms={name:unconvert@pb.matrix@pb.bone.matrix_local.inverted()@convert for name,pb in rig.pose.bones.items() if pb.bone.use_deform}
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
def factor(v):
 p=mesh.matrix_world@v.co;r=math.sqrt((p.x/.64)**2+(p.y/.45)**2);return smooth(.40,.8,r)*smooth(-.78,-.61,p.z)*(1-smooth(-.24,-.10,p.z))
selected=[]
for v in mesh.data.vertices:
 f=factor(v)
 if f<.01:continue
 active=[(transforms[groups[g.group]],g.weight) for g in v.groups if groups.get(g.group) in transforms and g.weight>0];total=sum(w for m,w in active)
 if total<1e-8:continue
 jac=Matrix(((0.,0.,0.),(0.,0.,0.),(0.,0.,0.)))
 for m,w in active:jac+=m.to_3x3()*(w/total)
 delta=(rest[v.index]-posed[v.index])*f*.70
 try: key.data[v.index].co=v.co+jac.inverted()@delta
 except ValueError:continue
 selected.append(v.index)
# Smooth corrective displacement across connected vertices to avoid hard shape-key seams.
adj=[[] for v in mesh.data.vertices]
for e in mesh.data.edges:
 a,b=e.vertices;adj[a].append(b);adj[b].append(a)
deltas=[key.data[i].co-mesh.data.vertices[i].co for i in range(len(mesh.data.vertices))]
for iteration in range(8):
 next_deltas=[]
 for i,dv in enumerate(deltas):
  if not adj[i]:next_deltas.append(dv);continue
  avg=Vector((0,0,0))
  for j in adj[i]:avg+=deltas[j]
  avg/=len(adj[i]);next_deltas.append(dv*.5+avg*.5)
 deltas=next_deltas
for i,dv in enumerate(deltas):key.data[i].co=mesh.data.vertices[i].co+dv
key.value=1;bpy.context.view_layer.update();corrected=evaluated()
def stat(a,b):
 vals=[(a[i]-b[i]).length for i in selected];return {'mean':sum(vals)/len(vals),'max':max(vals),'count':len(vals)}
before=stat(posed,rest);after=stat(corrected,rest)
scene.render.filepath=os.path.join(out,'sit_after.png');bpy.ops.render.render(write_still=True)
# Driver blends the corrective only when both hips raise into a seated posture.
f=key.driver_add('value');d=f.driver;d.type='SCRIPTED';d.expression='min(max(((left+right)*0.5-0.35)/0.75,0.0),1.0)'
for name,bone in [('left','upper_leg.L'),('right','upper_leg.R')]:
 v=d.variables.new();v.name=name;v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='pose.bones["'+bone+'"].rotation_euler[0]'
for b in rig.pose.bones:b.rotation_euler=(0,0,0)
bpy.context.view_layer.update();rest_driver=key.value;scene.render.filepath=os.path.join(out,'rest_after.png');bpy.ops.render.render(write_still=True)
for n in ('upper_leg.L','upper_leg.R'):rig.pose.bones[n].rotation_euler.x=1.1
for n in ('lower_leg.L','lower_leg.R'):rig.pose.bones[n].rotation_euler.x=-.65
bpy.context.view_layer.update();sit_driver=key.value
for b in rig.pose.bones:b.rotation_euler=(0,0,0)
bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'corrected_vertices':len(selected),'coat_displacement_before':before,'coat_displacement_after':after,'driver_rest':rest_driver,'driver_sitting':sit_driver,'bones':len(rig.data.bones),'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons)}
with open(os.path.join(out,'sit_corrective_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
