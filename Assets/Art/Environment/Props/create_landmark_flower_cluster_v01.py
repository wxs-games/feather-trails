"""Create a low-poly flower cluster landmark for env_ch01 (P1-10)."""

from __future__ import annotations

import math
import os

import bpy

OUT = r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Environment/Props"
FBX = os.path.join(OUT, "env_ch01_landmark_flower_cluster_v01.fbx")
BLEND = os.path.join(OUT, "env_ch01_landmark_flower_cluster_v01.blend")
if os.path.exists(FBX) or os.path.exists(BLEND):
    raise RuntimeError("Flower cluster output already exists")

bpy.ops.wm.read_factory_settings(use_empty=True)


def material(name, color):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.8
    return mat


petal = material("Landmark Flower Petal", (1.0, 0.48, 0.62))
center = material("Landmark Flower Center", (1.0, 0.84, 0.28))
green = material("Landmark Flower Green", (0.06, 0.30, 0.10))


def cube(name, location, scale, rotation, mat):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.rotation_euler = rotation
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def ico(name, location, radius, mat):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=radius, location=location)
    obj = bpy.context.object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.data.materials.append(mat)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def stem(name, x, y, height):
    bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.03, depth=height, location=(x, y, height * 0.5))
    obj = bpy.context.object
    obj.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    obj.data.materials.append(green)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


flowers = [
    (0.0, 0.0, 0.9, 1.0),
    (0.8, 0.45, 1.05, 0.9),
    (-0.7, 0.55, 0.75, 0.8),
    (0.35, -0.75, 0.85, 0.85),
]
parts = []
for i, (x, y, h, s) in enumerate(flowers):
    parts.append(stem("Stem_%d" % i, x, y, h))
    for k in range(6):
        a = 2.0 * math.pi * k / 6.0
        px = x + math.cos(a) * 0.17 * s
        py = y + math.sin(a) * 0.17 * s
        parts.append(cube("Petal_%d_%d" % (i, k), (px, py, h), (0.18 * s, 0.075 * s, 0.035), (0, 0, a), petal))
    parts.append(ico("Center_%d" % i, (x, y, h + 0.02), 0.075 * s, center))
    parts.append(cube("Leaf_%d_A" % i, (x + 0.12, y - 0.08, h * 0.45), (0.20, 0.06, 0.02), (0, 0.35, 0.6), green))
    parts.append(cube("Leaf_%d_B" % i, (x - 0.10, y + 0.10, h * 0.35), (0.18, 0.055, 0.02), (0, -0.4, -0.7), green))

bpy.ops.object.select_all(action="DESELECT")
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
bpy.ops.object.join()
cluster = bpy.context.object
cluster.name = "env_ch01_landmark_flower_cluster_v01"

mesh = cluster.data
n = len(mesh.vertices)
cx = sum(v.co.x for v in mesh.vertices) / n
cy = sum(v.co.y for v in mesh.vertices) / n
minz = min(v.co.z for v in mesh.vertices)
for v in mesh.vertices:
    v.co.x -= cx
    v.co.y -= cy
    v.co.z -= minz
mesh.update()
cluster.location = (0, 0, 0)
cluster.data.calc_loop_triangles()
tris = len(cluster.data.loop_triangles)
print("TRIS", tris, flush=True)
if not (300 <= tris <= 800):
    raise RuntimeError("Flower cluster tri budget outside 300-800: %d" % tris)

bpy.ops.object.select_all(action="DESELECT")
cluster.select_set(True)
bpy.context.view_layer.objects.active = cluster
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.fbx(
    filepath=FBX,
    use_selection=True,
    object_types={"MESH"},
    axis_forward="-Z",
    axis_up="Y",
    apply_scale_options="FBX_SCALE_ALL",
)
print("EXPORTED", FBX, "tris", tris, flush=True)
