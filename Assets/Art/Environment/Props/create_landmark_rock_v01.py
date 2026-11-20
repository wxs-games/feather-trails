"""Create a chunky low-poly landmark boulder for env_ch01 (P1-10)."""

from __future__ import annotations

import math
import os
import random

import bpy
from mathutils import Vector

OUT = r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Environment/Props"
FBX = os.path.join(OUT, "env_ch01_landmark_rock_v01.fbx")
BLEND = os.path.join(OUT, "env_ch01_landmark_rock_v01.blend")
if os.path.exists(FBX) or os.path.exists(BLEND):
    raise RuntimeError("Landmark rock output already exists")

random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def make_boulder(name, location, scale, subdivisions, noise):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for v in obj.data.vertices:
        direction = v.co.normalized()
        v.co += direction * random.uniform(-noise, noise)
        # Flatten the base slightly so the boulder sits convincingly.
        if v.co.z < 0.18:
            v.co.z *= 0.55
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


Big = make_boulder("Boulder_Big", (0, 0, 0), (1.55, 1.25, 1.25), 3, 0.11)
SmallA = make_boulder("Boulder_A", (1.45, 0.65, 0.15), (0.62, 0.58, 0.52), 2, 0.09)
SmallB = make_boulder("Boulder_B", (-1.35, -0.75, 0.10), (0.50, 0.55, 0.42), 2, 0.08)

bpy.ops.object.select_all(action="DESELECT")
for obj in (Big, SmallA, SmallB):
    obj.select_set(True)
bpy.context.view_layer.objects.active = Big
bpy.ops.object.join()
rock = bpy.context.object
rock.name = "env_ch01_landmark_rock_v01"

# Origin at feet center.
mesh = rock.data
n = len(mesh.vertices)
cx = sum(v.co.x for v in mesh.vertices) / n
cy = sum(v.co.y for v in mesh.vertices) / n
minz = min(v.co.z for v in mesh.vertices)
for v in mesh.vertices:
    v.co.x -= cx
    v.co.y -= cy
    v.co.z -= minz
mesh.update()
rock.location = (0, 0, 0)
rock.data.calc_loop_triangles()
tris = len(rock.data.loop_triangles)
print("TRIS", tris, flush=True)
if not (300 <= tris <= 500):
    raise RuntimeError("Boulder tri budget outside 300-500: %d" % tris)

mat = bpy.data.materials.new("Landmark Rock Placeholder")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.42, 0.45, 0.40, 1.0)
bsdf.inputs["Roughness"].default_value = 0.82
rock.data.materials.append(mat)

bpy.ops.object.select_all(action="DESELECT")
rock.select_set(True)
bpy.context.view_layer.objects.active = rock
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
