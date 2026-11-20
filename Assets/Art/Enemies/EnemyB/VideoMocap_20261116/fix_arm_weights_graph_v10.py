import bpy,os,json,math
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_ShoulderElbow_Test_v08.blend'),load_ui=False)
s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];m=bpy.data.objects['Tripo_Buffalo_RigTrial'];T=r.matrix_world.inverted()@m.matrix_world
neighbors=[[] for _ in m.data.vertices]
for edge in m.data.edges:
 a,b=edge.vertices;neighbors[a].append(b);neighbors[b].append(a)
coords=[T@v.co for v in m.data.vertices];weights=[{m.vertex_groups[g.group].name:g.weight for g in v.groups} for v in m.data.vertices];changes=0
for side,sgn in [('L',-1),('R',1)]:
 names=['arm.'+side,'forearm.'+side,'hand.'+side];total=[sum(w.get(n,0) for n in names) for w in weights]; torso=[w.get('torso',0) for w in weights];budget=[a+b for a,b in zip(total,torso)];values=[a/b if b>.001 else 0 for a,b in zip(total,budget)]
 active=[];fixed={}
 for i,p in enumerate(coords):
  if budget[i]<.5 or sgn*p.x<.35 or not (.80<p.z<2.1):continue
  active.append(i)
  if sgn*p.x>.85 and p.z<1.13:fixed[i]=1.0
  elif sgn*p.x<.64:fixed[i]=0.0
  elif sgn*p.x>.94 and 1.15<p.z<1.80:fixed[i]=1.0
 for it in range(60):
  nxt=values.copy()
  for i in active:
   if i in fixed:nxt[i]=fixed[i];continue
   ns=[j for j in neighbors[i] if budget[j]>.1]
   if ns:nxt[i]=.5*values[i]+.5*sum(values[j] for j in ns)/len(ns)
  values=nxt
 for i in active:
  p=coords[i];armtotal=values[i]*budget[i];z=p.z
  fore=max(0,min(1,(1.34-z)/.28));hand=max(0,min(1,(1.07-z)/.20))
  assign={names[0]:armtotal*(1-fore),names[1]:armtotal*fore*(1-hand),names[2]:armtotal*fore*hand,'torso':budget[i]-armtotal}
  for name,value in assign.items():
   group=m.vertex_groups[name]
   if value>1e-6:group.add([i],value,'REPLACE')
   else:group.remove([i])
  changes+=1
for mod in m.modifiers:
 if mod.type=='ARMATURE':mod.use_deform_preserve_volume=True
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_ArmWeights_Graph_v10.blend'))
cam=s.camera;cam.location=(8,-.3,3);cam.rotation_euler=(Vector((0,0,1.45))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=4.7
for fr in (1,30,40,50):
 s.frame_set(fr);s.render.filepath=os.path.join(base,'arm_graph_v10_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('WEIGHTED',changes)
