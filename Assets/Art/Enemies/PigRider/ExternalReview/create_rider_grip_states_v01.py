"""Separate persistent riding grip from a one-shot dismount hand release."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root/'rider_grip_states_v01';dest=out/'Pig_Rider_Grip_States_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
out.mkdir(exist_ok=True);(out/'release_frames').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_topdown_v01/Pig_Grip_Topdown_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
def vertices():
 bpy.context.view_layer.update();o=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());data=o.to_mesh();p=[o.matrix_world@v.co for v in data.vertices];o.to_mesh_clear();return p
cache={};reference={}
for source in [26,*range(27,48)]:
 s.frame_set(source);bpy.context.view_layer.update();cache[source]={b.name:b.matrix.copy() for b in r.pose.bones};reference[source]=vertices()
r.animation_data_clear()
removed=0
for b in r.pose.bones:
 for constraint in list(b.constraints):b.constraints.remove(constraint);removed+=1
 b.rotation_mode='QUATERNION'
for side in ('L','R'):bpy.data.objects['Fit_Target_forearm.'+side].animation_data_clear()
def depth(b):return 0 if b.parent is None else 1+depth(b.parent)
bones=sorted(r.pose.bones,key=depth)
def apply_pose(source):
 for b in bones:
  b.matrix=cache[source][b.name];bpy.context.view_layer.update()
def insert_pose(frame):
 for b in bones:
  b.keyframe_insert(data_path='location',frame=frame,group=b.name)
  b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=b.name)
  b.keyframe_insert(data_path='scale',frame=frame,group=b.name)
def action(name):
 a=bpy.data.actions.new(name);a.use_fake_user=True;r.animation_data_create();r.animation_data.action=a;return a
hold=action('Ride_Grip_Hold')
for frame in (1,61):
 s.frame_set(frame);apply_pose(26);insert_pose(frame)
ride_vertices=[]
for frame in range(1,62):s.frame_set(frame);ride_vertices.append(vertices())
ride_variation=max((a-b).length for points in ride_vertices for a,b in zip(points,ride_vertices[0]))
bake_error=(max((a-b).length for a,b in zip(reference[26],ride_vertices[0])))
release=action('Dismount_Release_Hands')
release_checks=[]
for frame,source in enumerate(range(27,48),1):
 s.frame_set(frame);apply_pose(source);insert_pose(frame);points=vertices()
 release_checks.append(max((a-b).length for a,b in zip(reference[source],points)))
if ride_variation>.00001 or bake_error>.00001 or max(release_checks)>.00001:
 raise RuntimeError(f'Bake verification failed {ride_variation} {bake_error} {max(release_checks)}')

cam=bpy.data.objects['Inspection_55deg_Enlarged'];s.camera=cam
s.render.resolution_x=s.render.resolution_y=512;s.cycles.samples=12;s.render.fps=30
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
r.animation_data.action=hold;s.frame_start=1;s.frame_end=61;s.frame_set(1)
s.timeline_markers.new('RIDING_ALWAYS_GRIPPING',frame=1)
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
s.render.filepath=str(out/'riding_hold.png');bpy.ops.render.render(write_still=True)
r.animation_data.action=release;s.frame_start=1;s.frame_end=21;s.frame_set(1)
for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
s.timeline_markers.new('DISMOUNT_START_GRIPPING',frame=1);s.timeline_markers.new('RELEASE_AND_LIFT',frame=6);s.timeline_markers.new('HANDS_CLEAR',frame=15)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pig_Dismount_Hands_Preview_v01.blend'))
for frame in range(1,22):
 s.frame_set(frame);s.render.filepath=str(out/'release_frames'/f'{frame-1:04d}.png');bpy.ops.render.render(write_still=True)
report={'default_file':dest.name,'default_action':hold.name,'ride_frame_range':[1,61],'ride_max_vertex_variation_m':ride_variation,
 'ride_bake_error_m':bake_error,'release_action':release.name,'release_frame_range':[1,21],
 'release_bake_max_error_m':max(release_checks),'baked_constraints':removed,'runtime_external_ik_dependency':False,
 'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons),'bones':len(r.data.bones),
 'rules':{'riding':'Always hold the handlebar. No opening/lifting keys in the riding action.',
 'dismount':'Separate one-shot release/lift action; only selected when dismounting.'},
 'limitations':['Hand release/lift only; full-body jump-off/vehicle entry/walk/attack not authored in this task.',
 'Blender action previews only; no Unity Animator transition or gameplay integration made.']}
(out/'grip_state_validation.json').write_text(json.dumps(report,indent=2))
print('STATES_VERIFIED',json.dumps(report),flush=True)
