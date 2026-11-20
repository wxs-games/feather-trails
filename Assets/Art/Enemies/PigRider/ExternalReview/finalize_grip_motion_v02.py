import bpy,bmesh,json,sys,collections,math
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import grip_contact_tools as g
out=root/'grip_motion_repaired_v02';dest=out/'Pig_Grip_Motion_Repaired_v02.blend'
if dest.exists():raise RuntimeError('Refusing to overwrite completed deliverable')
out.mkdir(exist_ok=True);(out/'frames').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_repair_v06/Pig_Grip_Repair_Work.blend'))
scene=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh']
closed_world={s:(r.matrix_world@r.pose.bones['hand.'+s].matrix).to_quaternion() for s in ('L','R')}
closed_thumb={b.name:b.rotation_quaternion.copy() for b in r.pose.bones if b.name.startswith('thumb')}
scene.frame_start,scene.frame_end=1,61;scene.render.fps=30
r.animation_data_clear()
for side,sign in [('L',1),('R',-1)]:r.pose.bones['forearm.'+side].rotation_euler.y=-.6*sign
for side in ('L','R'):bpy.data.objects['Fit_Target_forearm.'+side].animation_data_clear()

def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def phases(frame):
 curl=smooth((frame-11)/10) if frame<=31 else 1-smooth((frame-31)/10)
 lift=1-curl+.25*math.sin(math.pi*curl)
 return lift,curl

for frame in range(1,62):
 scene.frame_set(frame);lift,curl=phases(frame)
 for side,sign in [('L',1),('R',-1)]:
  target=bpy.data.objects['Fit_Target_forearm.'+side]
  desired=Vector((-.13+.01*lift,-sign*.31,1.58+.055*lift))
  for _ in range(50):
   bpy.context.view_layer.update();error=desired-r.matrix_world@r.pose.bones['hand.'+side].head
   if error.length<.00001:break
   target.location+=error*.6
  bpy.context.view_layer.update();b=r.pose.bones['hand.'+side];b.rotation_mode='QUATERNION'
  world=closed_world[side].to_matrix().to_4x4();world.translation=r.matrix_world@b.head;b.matrix=r.matrix_world.inverted()@world
  b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=b.name)
  target.keyframe_insert(data_path='location',frame=frame)
  for i in (1,2,3):
   for name,angle in [(f'finger{i}.{side}',-.3),(f'finger{i}_tip.{side}',-.8)]:
    b=r.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler=(angle*curl,0,0);b.keyframe_insert(data_path='rotation_euler',frame=frame,group=name)
  for name in ('thumb.'+side,'thumb_tip.'+side):
   b=r.pose.bones[name];b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion().slerp(closed_thumb[name],curl)
   b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
r.animation_data.action.name='TEST_Approach_Grip_Release_Repaired_30fps'
for name,frame in [('OPEN_ABOVE',1),('APPROACH',11),('GRIP',21),('HOLD',31),('OPEN_ABOVE',41),('LIFT_HOLD',51),('LOOP',61)]:
 scene.timeline_markers.new(name,frame=frame)

# Local wrist weight continuity. Finger surfaces and all other body regions stay unchanged.
setup=g.setup(m,r);rest,edges,_,_=setup
region={v.index for v in m.data.vertices if .58<abs((m.matrix_basis@v.co).x)<.78 and -.12<(m.matrix_basis@v.co).z<.26}
adj=[[] for _ in m.data.vertices]
for e in m.data.edges:a,b=e.vertices;adj[a].append(b);adj[b].append(a)
def weights(i):return {g.group:g.weight for g in m.data.vertices[i].groups if g.weight>1e-7}
before=[]
for f in range(1,62):scene.frame_set(f);before.append(g.measure(m,setup))
iterations=0
best_max=max(x['edge_max'] for x in before)
best_pen=max(h['max_depth_m'] for x in before for h in x['hands'].values())
best_cross=max(x['hand_bar_crossing_face_pairs'] for x in before)
for iteration in range(10):
 hot=set()
 for f in range(1,62,5):
  scene.frame_set(f);pts,_=g.evaluated(m)
  for a,b in edges:
   if (pts[a]-pts[b]).length/(rest[a]-rest[b]).length>1.95:
    if a in region:hot.add(a)
    if b in region:hot.add(b)
 if not hot:break
 apply=set(hot)
 for i in hot:apply.update(j for j in adj[i] if j in region)
 old={i:weights(i) for i in region};updates={}
 for i in apply:
  neighbours=[j for j in adj[i] if j in region]
  if not neighbours:continue
  avg=collections.defaultdict(float)
  for j in neighbours:
   for group,w in old[j].items():avg[group]+=w/len(neighbours)
  combined={group:old[i].get(group,0)*.85+avg.get(group,0)*.15 for group in set(old[i])|set(avg)}
  parts=list(combined.items());total=sum(w for _,w in parts)
  updates[i]={group:w/total for group,w in parts}
 for i,w in updates.items():
  for entry in list(m.data.vertices[i].groups):m.vertex_groups[entry.group].remove([i])
  for group,weight in w.items():m.vertex_groups[group].add([i],weight,'REPLACE')
 candidate=[]
 for f in range(1,62):scene.frame_set(f);candidate.append(g.measure(m,setup))
 candidate_max=max(x['edge_max'] for x in candidate)
 candidate_pen=max(h['max_depth_m'] for x in candidate for h in x['hands'].values())
 candidate_cross=max(x['hand_bar_crossing_face_pairs'] for x in candidate)
 if candidate_max>=best_max or candidate_pen>best_pen+.00001 or candidate_cross>best_cross:
  for i in updates:
   for entry in list(m.data.vertices[i].groups):m.vertex_groups[entry.group].remove([i])
   for group,weight in old[i].items():m.vertex_groups[group].add([i],weight,'REPLACE')
  break
 best_max=candidate_max;best_pen=candidate_pen;best_cross=candidate_cross;iterations+=1

frames=[];first=None
for frame in range(1,62):
 scene.frame_set(frame);res=g.measure(m,setup);pts,_=g.evaluated(m)
 if first is None:first=pts
 res['frame']=frame;res['lift'],res['curl']=phases(frame)
 res['max_vertex_motion_from_first_m']=max((a-b).length for a,b in zip(first,pts));frames.append(res)
bm=bmesh.new();bm.from_mesh(m.data);nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free()
report={'triangles':sum(len(p.vertices)-2 for p in m.data.polygons),'vertices':len(m.data.vertices),'bones':len(r.data.bones),'nonmanifold_edges':nonmanifold,
 'unweighted_vertices':sum(not v.groups for v in m.data.vertices),'source':'grip_repair_v06/Pig_Grip_Repair_Work.blend',
 'fps':30,'frame_range':[1,61],'sampled_hand_vertices':{s:len(ids) for s,ids in setup[2].items()},'weight_smoothing_iterations':iterations,
 'edge_max_before_smoothing':max(x['edge_max'] for x in before),'edge_max_after_smoothing':max(x['edge_max'] for x in frames),
 'max_hand_penetration_m':max(h['max_depth_m'] for x in frames for h in x['hands'].values()),
 'frames_with_hand_surface_crossings':[x['frame'] for x in frames if x['hand_bar_crossing_face_pairs']],
 'frames_with_edges_over_2':[x['frame'] for x in frames if x['edges_over_2']],
 'other_body_crossing_face_pairs':max(x['other_body_bar_crossing_face_pairs'] for x in frames),
 'limitations':['Offline Blender validation; not a Unity or mobile runtime test.',
 'Other body/bar intersections (nose area) are counted separately and remain outside this hand-only correction.',
 'Ray parity vertex depths and BVH surface overlap supplement rendered visual checks; not a continuous-time collision proof.',
 'Stylized fused finger surface retained; no claim of production anatomical hand retopology.'], 'frames':frames}
(out/'motion_validation.json').write_text(json.dumps(report,indent=2))
print('VALIDATION',json.dumps({k:v for k,v in report.items() if k!='frames'}),flush=True)

cam=scene.camera;target=Vector((-.25,0,1.51));cam.location=(-5,-1.4,2.15);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.32
scene.render.resolution_x=scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.cycles.samples=16
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
scene.frame_set(26);bpy.ops.wm.save_as_mainfile(filepath=str(dest))
if '--no-render' in sys.argv:raise SystemExit(0)
for number,frame in enumerate(range(1,62,2)):
 scene.frame_set(frame);scene.render.filepath=str(out/'frames'/f'{number:04d}.png');bpy.ops.render.render(write_still=True)
scene.frame_set(26)
for name,loc in [('hand_side',(0,-3,1.6)),('hand_front',(-3,-.31,1.7))]:
 target=Vector((-.25,-.31,1.56));cam.location=loc;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.46
 scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
print('DONE',str(dest),flush=True)
