"""Non-destructive, offline open/grip/release validation of the current pig rig."""
import bpy
import json
import os
import sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

root = Path(__file__).resolve().parent
out = root / 'hand_motion_test_v01'
dest = out / 'Pig_Hand_Motion_Test_v01.blend'
validate_only = '--validate-only' in sys.argv
if dest.exists() and not validate_only:
    raise RuntimeError('Refusing to overwrite existing test')
out.mkdir(exist_ok=True)
(out / 'frames').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root / 'wrist_original_repaired_v01' / 'Pig_Wrist_Original_Repaired_v01.blend'))
scene = bpy.context.scene
rig = bpy.data.objects['Pig_TestRig']
mesh = bpy.data.objects['Pig_TestMesh']
rig.animation_data_clear()
scene.frame_start, scene.frame_end = 1, 61
scene.render.fps = 30
keys = [(1, 0.0), (16, -0.45), (31, -0.45), (46, 0.0), (61, 0.0)]
for side in ('L', 'R'):
    for i in (1, 2, 3):
        bone = rig.pose.bones[f'finger{i}.{side}']
        bone.rotation_mode = 'XYZ'
        for frame, angle in keys:
            bone.rotation_euler = (angle, 0, 0)
            bone.keyframe_insert(data_path='rotation_euler', frame=frame, group=bone.name)
rig.animation_data.action.name = 'TEST_Open_Grip_Release_30fps'
for name, frame in [('OPEN', 1), ('GRIP', 16), ('HOLD', 31), ('RELEASE', 46), ('LOOP_END', 61)]:
    scene.timeline_markers.new(name, frame=frame)

def positions():
    bpy.context.view_layer.update()
    evaluated = mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
    data = evaluated.to_mesh()
    points = [evaluated.matrix_world @ v.co for v in data.vertices]
    evaluated.to_mesh_clear()
    return points

rig.data.pose_position = 'REST'
rest = positions()
rig.data.pose_position = 'POSE'
region = {v.index for v in mesh.data.vertices
          if abs((mesh.matrix_basis @ v.co).x) > .58
          and -.12 < (mesh.matrix_basis @ v.co).z < .26
          and abs((mesh.matrix_basis @ v.co).y) < .27}
edges = [(e.vertices[0], e.vertices[1]) for e in mesh.data.edges
         if all(i in region for i in e.vertices)
         and (rest[e.vertices[0]] - rest[e.vertices[1]]).length > .002]
hand_ids = {side: [v.index for v in mesh.data.vertices
                  if any(mesh.vertex_groups[g.group].name in
                         [f'hand.{side}', *[f'finger{i}.{side}' for i in (1, 2, 3)]]
                         and g.weight > .05 for g in v.groups)] for side in ('L', 'R')}
bars = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Handlebar') and not o.hide_render]
if len(bars) != 1:
    raise RuntimeError(f'Expected one handlebar, found {[o.name for o in bars]}')
bar = bars[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
bar_data = bar.to_mesh()
bvh = BVHTree.FromPolygons([bar.matrix_world @ v.co for v in bar_data.vertices],
                          [list(p.vertices) for p in bar_data.polygons])
bar.to_mesh_clear()

def inside_bar(point):
    # Ray parity avoids relying on imported mesh winding or averaged normals.
    direction = Vector((.917, .273, .291)).normalized()
    origin = point.copy()
    crossings = 0
    for _ in range(32):
        hit, _, _, _ = bvh.ray_cast(origin, direction, 10.0)
        if hit is None:
            return crossings % 2 == 1
        crossings += 1
        origin = hit + direction * .000001
    raise RuntimeError('Ambiguous ray parity')

frames = []
open_points = None
for frame in range(1, 62):
    scene.frame_set(frame)
    points = positions()
    if frame == 1:
        open_points = points
    ratios = sorted((points[a] - points[b]).length / (rest[a] - rest[b]).length for a, b in edges)
    contacts = {}
    for side, ids in hand_ids.items():
        signed = []
        for i in ids:
            hit, normal, _, distance = bvh.find_nearest(points[i])
            signed.append(-distance if inside_bar(points[i]) else distance)
        contacts[side] = {'sampled_vertices': len(ids), 'vertices_inside_bar_over_1mm': sum(d < -.001 for d in signed),
                          'max_inside_depth_m': max(0, -min(signed)),
                          'min_surface_distance_m': min(abs(d) for d in signed)}
    frames.append({'frame': frame, 'finger_angle_radians': rig.pose.bones['finger1.L'].rotation_euler.x,
                   'wrist_edge_p95': ratios[int(.95 * (len(ratios) - 1))], 'wrist_edge_max': max(ratios),
                   'wrist_edges_over_2': sum(r > 2 for r in ratios), 'bar_contact': contacts,
                   'max_vertex_motion_from_open_m': max((p - q).length for p, q in zip(points, open_points))})
report = {'source': 'wrist_original_repaired_v01/Pig_Wrist_Original_Repaired_v01.blend',
          'action': rig.animation_data.action.name, 'fps': 30, 'frame_range': [1, 61],
          'triangles': sum(len(p.vertices) - 2 for p in mesh.data.polygons),
          'bones': len(rig.data.bones), 'sampled_wrist_edges': len(edges),
          'worst_wrist_edge_ratio': max(f['wrist_edge_max'] for f in frames),
          'frames_with_wrist_edges_over_2': [f['frame'] for f in frames if f['wrist_edges_over_2']],
          'worst_bar_penetration_m': max(c['max_inside_depth_m'] for f in frames for c in f['bar_contact'].values()),
          'limitations': ['Closed-handlebar ray parity plus nearest-surface vertex distances; not an exact triangle intersection test.',
                          'Wrist edge ratios measure stretching, not visual quality or complete self-collision.',
                          'Finger bones are single segments; current fused finger surface cannot form an anatomical closed grip.',
                          'Offline Blender test only; not imported into Unity.'], 'frames': frames}
(out / 'motion_validation.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
if validate_only:
    print('VALIDATION', json.dumps({k: v for k, v in report.items() if k != 'frames'}), flush=True)
    raise SystemExit(0)

scene.render.resolution_x = scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.cycles.samples = 16
cam = scene.camera
cam.location = (-5, -1.4, 2.15)
target = Vector((-.26, 0, 1.48))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.type = 'ORTHO'
cam.data.ortho_scale = 1.32
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_perspective = 'CAMERA'
        area.spaces.active.shading.type = 'MATERIAL'
scene.frame_set(16)
scene.render.filepath = str(out / 'frames' / 'frame_')
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
print('VALIDATION', json.dumps({k: v for k, v in report.items() if k != 'frames'}), flush=True)
for number, frame in enumerate(range(1, 62, 2)):
    scene.frame_set(frame)
    scene.render.filepath = str(out / 'frames' / f'{number:04d}.png')
    bpy.ops.render.render(write_still=True)
print('DONE', str(dest), flush=True)
