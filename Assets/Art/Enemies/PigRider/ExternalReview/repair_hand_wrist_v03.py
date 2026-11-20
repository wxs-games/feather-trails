import bpy,os,math,json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_wrist_repair_v01','Pig_Hand_Wrist_Repair_v01.blend');out=os.path.join(root,'hand_wrist_repair_v03');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Wrist_Repair_v03.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];col=bpy.data.collections['Rebuilt_Hands_Trial'];rig.data.pose_position='REST';bpy.context.view_layer.update()
def smooth(a,b,x):
 t=max(0.,min(1.,(x-a)/(b-a)));return t*t*(3-2*t)
results={}
for side,sign in [('L',1),('R',-1)]:
 names=['Palm_'+side,'Thumb_'+side,'Wrist_Connector_'+side]+['Finger%d_%s'%(i,side) for i in (1,2,3)];objs=[bpy.data.objects.get(n) for n in names]
 if any(o is None for o in objs):raise RuntimeError('Missing hand component '+side)
 # Join only the newly created prototype pieces, then create a continuous hand surface.
 bpy.ops.object.select_all(action='DESELECT')
 for o in objs:o.select_set(True)
 o=objs[0];bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o.name='Rebuilt_Hand_Continuous_'+side
 for m in list(o.modifiers):o.modifiers.remove(m)
 o.data.remesh_voxel_size=.008;bpy.ops.object.voxel_remesh()
 sm=o.modifiers.new('Surface_smooth','SMOOTH');sm.factor=.7;sm.iterations=3;bpy.ops.object.modifier_apply(modifier=sm.name)
 dec=o.modifiers.new('Mobile_triangles','DECIMATE');dec.ratio=.055;dec.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=dec.name)
 for poly in o.data.polygons:poly.use_smooth=True
 o.vertex_groups.clear();fg=o.vertex_groups.new(name='forearm.'+side);hg=o.vertex_groups.new(name='hand.'+side);fingers=[o.vertex_groups.new(name='finger%d.%s'%(i,side)) for i in (1,2,3)]
 for v in o.data.vertices:
  p=v.co; t=smooth(.60,.75,sign*p.x);q=smooth(.745,.84,sign*p.x);fw=1-t;hw=t*(1-q);gw=t*q
  if fw>0:fg.add([v.index],fw,'REPLACE')
  if hw>0:hg.add([v.index],hw,'REPLACE')
  weights=[max(0,1-abs(p.y-y)/.1) for y in (-.075,0,.075)];total=sum(weights)
  if total==0:weights=[1,0,0] if p.y<0 else [0,0,1];total=1
  for group,w in zip(fingers,weights):
   if gw*w>0:group.add([v.index],gw*w/total,'REPLACE')
 arm=o.modifiers.new('Armature','ARMATURE');arm.object=rig
 results[side]={'vertices':len(o.data.vertices),'triangles':sum(len(p.vertices)-2 for p in o.data.polygons),'unweighted':sum(not v.groups for v in o.data.vertices)}
rig.data.pose_position='POSE';bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'wrist_front.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
with open(os.path.join(out,'wrist_repair_report.json'),'w') as f:json.dump(results,f,indent=2)
print('RESULT',json.dumps(results),flush=True)
