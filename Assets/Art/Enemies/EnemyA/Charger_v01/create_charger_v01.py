"""Build EnemyA_Charger_v01: low-poly red blob minion, 4 clips, baked albedo.

Run inside Blender through the MCP blender bridge. Deterministic primitive
modelling keeps the triangle budget and the flat clay palette under control.
"""

from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

ROOT = r"E:/desktop/UnityXiangMu/Weixin"
OUT = os.path.join(ROOT, "Assets/Art/Enemies/EnemyA/Charger_v01")
TEX = os.path.join(OUT, "Tex")
QA = os.path.join(OUT, "_qa")
os.makedirs(TEX, exist_ok=True)
os.makedirs(QA, exist_ok=True)

FBX = os.path.join(OUT, "EnemyA_Charger_v01.fbx")
BLEND = os.path.join(OUT, "EnemyA_Charger_v01.blend")
ALBEDO = os.path.join(TEX, "EnemyA_Charger_albedo.png")

if os.path.exists(FBX) or os.path.exists(BLEND):
    raise RuntimeError("EnemyA output already exists")

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_start = 1
scene.frame_end = 31


def srgb(c):
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return (f(c[0]), f(c[1]), f(c[2]), 1.0)


RED = srgb((255, 82, 82))
DARK_RED = srgb((198, 40, 40))
BELLY = srgb((255, 180, 168))
HORN = srgb((255, 241, 214))
WHITE = srgb((255, 255, 255))
PUPIL = srgb((43, 43, 43))


def make_material():
    mat = bpy.data.materials.new("EnemyA_Charger_mat")
    mat.use_nodes = True
    nodes = mat.node_tree.nodes
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    bsdf = nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.78
    bsdf.inputs["Metallic"].default_value = 0.0
    attr = nodes.new("ShaderNodeAttribute")
    attr.attribute_name = "Col"
    attr.attribute_type = "GEOMETRY"
    mat.node_tree.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


MAT = make_material()


def apply_transform(obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


def ico(name, location, scale, subdivisions=2, smooth=True):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=subdivisions, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    apply_transform(obj)
    obj.data.materials.append(MAT)
    for p in obj.data.polygons:
        p.use_smooth = smooth
    return obj


def uv_sphere(name, location, scale, segments=12, rings=8, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1.0, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    apply_transform(obj)
    obj.data.materials.append(MAT)
    for p in obj.data.polygons:
        p.use_smooth = smooth
    return obj


def cone(name, location, radius, depth, rotation_y=0.0, vertices=8):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=radius, radius2=0.0, depth=depth, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler[1] = rotation_y
    apply_transform(obj)
    obj.data.materials.append(MAT)
    for p in obj.data.polygons:
        p.use_smooth = False
    return obj


def set_colors(obj, fn):
    mesh = obj.data
    attr = mesh.color_attributes.new(name="Col", type="FLOAT_COLOR", domain="CORNER")
    for loop in mesh.loops:
        co = mesh.vertices[loop.vertex_index].co
        attr.data[loop.index].color = fn(co)


def add_group(obj, name):
    vg = obj.vertex_groups.new(name=name)
    vg.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")


body = ico("Body", (0.0, 0.0, 1.05), (0.75, 0.65, 0.68))
legs = []
for side, x in (("L", -0.36), ("R", 0.36)):
    upper = uv_sphere("Leg." + side, (x, 0.0, 0.30), (0.23, 0.25, 0.32), 10, 6)
    foot = uv_sphere("Foot." + side, (x, -0.05, 0.10), (0.27, 0.34, 0.12), 10, 5)
    legs.extend([upper, foot])

eyes = []
for side, x in (("L", -0.28), ("R", 0.28)):
    eye = uv_sphere("Eye." + side, (x, -0.58, 1.27), (0.16, 0.10, 0.17), 12, 8)
    pupil = uv_sphere("Pupil." + side, (x, -0.665, 1.27), (0.070, 0.040, 0.090), 8, 4, smooth=True)
    glint = uv_sphere("Glint." + side, (x - 0.035, -0.700, 1.315), (0.028, 0.018, 0.032), 8, 4)
    eyes.extend([eye, pupil, glint])

horns = [
    cone("Horn.L", (-0.32, 0.0, 1.74), 0.12, 0.28, rotation_y=-0.28),
    cone("Horn.R", (0.32, 0.0, 1.74), 0.12, 0.28, rotation_y=0.28),
]

# Body palette: red with a darker underside and a soft front belly patch.
belly_center = Vector((0.0, -0.58, 0.92))
belly_radii = Vector((0.34, 0.22, 0.30))


def body_color(co):
    d = Vector(((co.x - belly_center.x) / belly_radii.x,
                (co.y - belly_center.y) / belly_radii.y,
                (co.z - belly_center.z) / belly_radii.z))
    if d.length < 1.0 and co.y < -0.30:
        return BELLY
    if co.z < 0.58:
        return DARK_RED
    return RED


set_colors(body, body_color)
add_group(body, "body")

for leg in legs:
    is_foot = leg.name.startswith("Foot")
    set_colors(leg, lambda co, foot=is_foot: DARK_RED if foot or co.z < 0.16 else RED)
    add_group(leg, "leg." + ("L" if leg.name.endswith(".L") else "R"))

for eye in eyes:
    if eye.name.startswith("Pupil"):
        color = PUPIL
    elif eye.name.startswith("Glint"):
        color = WHITE
    else:
        color = WHITE
    set_colors(eye, lambda co, c=color: c)
    add_group(eye, "body")

for horn in horns:
    set_colors(horn, lambda co: HORN)
    add_group(horn, "body")

# Join into one skinned mesh with one material slot.
parts = [body] + legs + eyes + horns
bpy.ops.object.select_all(action="DESELECT")
for obj in parts:
    obj.select_set(True)
bpy.context.view_layer.objects.active = body
bpy.ops.object.join()
mesh_obj = bpy.context.object
mesh_obj.name = "EnemyA_Charger_Mesh"
mesh = mesh_obj.data
mesh.calc_loop_triangles()
print("TRIS", len(mesh.loop_triangles), flush=True)
if not (900 <= len(mesh.loop_triangles) <= 1500):
    raise RuntimeError("Triangle budget outside 900-1500: %d" % len(mesh.loop_triangles))

# UV layout for the baked albedo.
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.02)
bpy.ops.object.mode_set(mode="OBJECT")

# Rig: root / body / two stubby legs.
bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
rig = bpy.context.object
rig.name = "EnemyA_Charger_Rig"
arm = rig.data
arm.name = "EnemyA_Charger_Skeleton"
for b in list(arm.edit_bones):
    arm.edit_bones.remove(b)


def bone(name, head, tail, parent=None):
    b = arm.edit_bones.new(name)
    b.head = head
    b.tail = tail
    if parent:
        b.parent = arm.edit_bones[parent]
    return b


bone("root", (0, 0, 0), (0, 0.2, 0))
bone("body", (0, 0, 0.45), (0, 0, 1.35), "root")
bone("leg.L", (-0.36, 0, 0.45), (-0.36, 0, 0.02), "root")
bone("leg.R", (0.36, 0, 0.45), (0.36, 0, 0.02), "root")
bpy.ops.object.mode_set(mode="OBJECT")

mesh_obj.parent = rig
mesh_obj.matrix_parent_inverse = rig.matrix_world.inverted()
mod = mesh_obj.modifiers.new("Armature", "ARMATURE")
mod.object = rig
mod.use_vertex_groups = True

rig.animation_data_create()
for pb in rig.pose.bones:
    pb.rotation_mode = "XYZ"


def reset_pose():
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_euler = (0, 0, 0)
        pb.scale = (1, 1, 1)


def key(frame, body_scale=(1, 1, 1), body_lift=0.0, body_tilt=0.0, leg_l=0.0, leg_r=0.0):
    reset_pose()
    b = rig.pose.bones["body"]
    b.scale = body_scale
    b.location = (0, body_lift, 0)
    b.rotation_euler = (body_tilt, 0, 0)
    rig.pose.bones["leg.L"].rotation_euler = (leg_l, 0, 0)
    rig.pose.bones["leg.R"].rotation_euler = (leg_r, 0, 0)

    b.keyframe_insert(data_path="scale", frame=frame)
    b.keyframe_insert(data_path="location", frame=frame)
    b.keyframe_insert(data_path="rotation_euler", frame=frame)
    for side in ("L", "R"):
        rig.pose.bones["leg." + side].keyframe_insert(data_path="rotation_euler", frame=frame)


def make_action(name, keys):
    act = bpy.data.actions.new(name)
    act.use_fake_user = True
    rig.animation_data.action = act
    for frame, kwargs in keys:
        key(frame, **kwargs)
    return act


idle = make_action("Idle", [
    (1, {}),
    (16, dict(body_scale=(1.04, 0.97, 1.04), body_lift=0.025)),
    (31, {}),
])
move = make_action("Move", [
    (1, dict(body_tilt=0.06, leg_l=0.38, leg_r=-0.38)),
    (6, dict(body_tilt=0.03, body_lift=0.045, leg_l=0.0, leg_r=0.0)),
    (11, dict(body_tilt=0.06, leg_l=-0.38, leg_r=0.38)),
    (16, dict(body_tilt=0.03, body_lift=0.045, leg_l=0.0, leg_r=0.0)),
    (21, dict(body_tilt=0.06, leg_l=0.38, leg_r=-0.38)),
])
hurt = make_action("Hurt", [
    (1, {}),
    (3, dict(body_scale=(1.12, 0.82, 1.12), body_lift=-0.05, body_tilt=-0.12, leg_l=0.10, leg_r=-0.10)),
    (6, dict(body_scale=(0.97, 1.04, 0.97), body_lift=0.02)),
    (11, {}),
])
die = make_action("Die", [
    (1, {}),
    (5, dict(body_scale=(1.10, 0.85, 1.10), body_lift=-0.06, leg_l=0.22, leg_r=-0.22)),
    (12, dict(body_scale=(1.38, 0.22, 1.38), body_lift=-0.25, body_tilt=-0.10, leg_l=0.55, leg_r=-0.55)),
    (21, dict(body_scale=(1.38, 0.22, 1.38), body_lift=-0.25, body_tilt=-0.10, leg_l=0.55, leg_r=-0.55)),
])

# Bake vertex colours to the 1024 albedo.
img = bpy.data.images.new("EnemyA_Charger_albedo", width=1024, height=1024, alpha=False)
nodes = MAT.node_tree.nodes
bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
tex_node = nodes.new("ShaderNodeTexImage")
tex_node.image = img
tex_node.location = (bsdf.location.x - 400, bsdf.location.y - 260)
tex_node.select = True
nodes.active = tex_node

bpy.ops.object.select_all(action="DESELECT")
mesh_obj.select_set(True)
bpy.context.view_layer.objects.active = mesh_obj
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 1
scene.cycles.use_denoising = False
bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=8, use_clear=True, target="IMAGE_TEXTURES")
img.filepath_raw = ALBEDO
img.file_format = "PNG"
img.save()
print("BAKED", ALBEDO, flush=True)

# Preview renders use the baked texture so seams/palette are visible.
attr_node = next((n for n in nodes if n.type == "ATTRIBUTE"), None)
if attr_node is not None:
    for link in list(MAT.node_tree.links):
        if link.to_socket == bsdf.inputs["Base Color"]:
            MAT.node_tree.links.remove(link)
    MAT.node_tree.links.new(tex_node.outputs["Color"], bsdf.inputs["Base Color"])

rig.animation_data.action = idle
scene.frame_set(1)

# Export only the mesh + rig.
bpy.ops.object.select_all(action="DESELECT")
mesh_obj.select_set(True)
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.fbx(
    filepath=FBX,
    use_selection=True,
    object_types={"MESH", "ARMATURE"},
    axis_forward="-Z",
    axis_up="Y",
    apply_scale_options="FBX_SCALE_ALL",
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_step=1.0,
    bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False,
    bake_anim_use_all_bones=True,
    bake_anim_simplify_factor=0.0,
    bake_anim_force_startend_keying=True,
    path_mode="AUTO",
    embed_textures=False,
)
print("EXPORTED", FBX, flush=True)

# Preview scene.
world = bpy.data.worlds.new("Preview World")
scene.world = world
world.color = (0.6, 0.6, 0.6)
bpy.ops.mesh.primitive_plane_add(size=20, location=(0, 0, -0.01))
floor = bpy.context.object
floor.name = "Preview Floor (not exported)"
fm = bpy.data.materials.new("Preview Floor")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.22, 0.35, 0.17, 1)
floor.data.materials.append(fm)
bpy.ops.object.light_add(type="AREA", location=(3.5, -5.0, 6.0))
light = bpy.context.object
light.data.energy = 700
light.data.size = 5
bpy.ops.object.camera_add(location=(0, -6.0, 1.1))
cam = bpy.context.object
target = Vector((0, 0, 1.0))
cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.type = "ORTHO"
cam.data.ortho_scale = 2.7
scene.camera = cam
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16
scene.cycles.use_denoising = False
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"


def render(name):
    scene.render.filepath = os.path.join(QA, name + ".png")
    bpy.ops.render.render(write_still=True)


rig.animation_data.action = idle
scene.frame_set(1)
render("front_idle")
cam.location = (3.8, -4.8, 3.0)
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
render("three_quarter")
cam.location = (6.0, 0.0, 1.4)
cam.rotation_euler = (Vector((0, 0, 0.95)) - cam.location).to_track_quat("-Z", "Y").to_euler()
render("side")

rig.animation_data.action = move
scene.frame_set(6)
render("move_06")
rig.animation_data.action = hurt
scene.frame_set(3)
render("hurt_03")
rig.animation_data.action = die
scene.frame_set(12)
render("die_12")

rig.animation_data.action = idle
scene.frame_set(1)

mesh.calc_loop_triangles()
dims = mesh_obj.dimensions
with open(os.path.join(QA, "stats.txt"), "w", encoding="utf8") as f:
    f.write("triangles=%d\n" % len(mesh.loop_triangles))
    f.write("vertices=%d\n" % len(mesh.vertices))
    f.write("materials=%d\n" % len(mesh_obj.data.materials))
    f.write("dimensions=%.3f,%.3f,%.3f\n" % (dims.x, dims.y, dims.z))
    f.write("bones=%d\n" % len(arm.bones))
    f.write("actions=%s\n" % ",".join(a.name for a in bpy.data.actions))
    f.write("fps=%d\n" % scene.render.fps)
print("DONE", OUT, flush=True)
