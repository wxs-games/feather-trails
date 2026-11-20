"""Compose the P1-11 key art and store icon from the game's own 3D assets."""

from __future__ import annotations

import math
import os

import bpy
from mathutils import Vector

ROOT = r"E:/desktop/UnityXiangMu/Weixin"
OUT = os.path.join(ROOT, "Assets/Art/Promo")
DUCK = os.path.join(ROOT, "Assets/Art/Player/Concept/Player_Goose_Animated_v03.fbx")
BUFFALO = os.path.join(ROOT, "Assets/Art/Enemies/EnemyB/DirectGameModel_v08/Buffalo_DirectGame_v08.fbx")
GORILLA = os.path.join(ROOT, "Assets/Art/Enemies/EnemyC/OptimizedGorilla_v06test/EnemyC_Gorilla_Dressed.fbx")
COCONUT = os.path.join(ROOT, "Assets/Art/Enemies/EnemyC/EnemyC_Coconut_v01/EnemyC_Coconut_v01.fbx")
GRASS = os.path.join(ROOT, "Assets/Art/Environment/Ground/env_ch01_grass_tile_v02_albedo.png")
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 30
scene.frame_set(1)


def import_fbx(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def root_empty(name):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    return root


def parent_unparented(objs, root):
    for obj in objs:
        if obj.parent is None:
            obj.parent = root


def track_to(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def set_idle_action(objs, keyword):
    rig = next((o for o in objs if o.type == "ARMATURE"), None)
    if rig is None:
        return None
    action = next((a for a in bpy.data.actions if keyword in a.name), None)
    if action is None:
        return None
    if rig.animation_data is None:
        rig.animation_data_create()
    rig.animation_data.action = action
    return action.name


# --- Ground -----------------------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, 0))
ground = bpy.context.object
ground.name = "KeyArt_Ground"
ground_mat = bpy.data.materials.new("KeyArt Grass")
ground_mat.use_nodes = True
gn = ground_mat.node_tree.nodes
gn.clear()
gout = gn.new("ShaderNodeOutputMaterial")
gbsdf = gn.new("ShaderNodeBsdfPrincipled")
gbsdf.inputs["Roughness"].default_value = 0.92
gtex = gn.new("ShaderNodeTexImage")
gtex.image = bpy.data.images.load(GRASS, check_existing=True)
gmap = gn.new("ShaderNodeMapping")
gmap.inputs["Scale"].default_value = (12, 12, 1)
gcoord = gn.new("ShaderNodeTexCoord")
ground_mat.node_tree.links.new(gcoord.outputs["Generated"], gmap.inputs["Vector"])
ground_mat.node_tree.links.new(gmap.outputs["Vector"], gtex.inputs["Vector"])
ground_mat.node_tree.links.new(gtex.outputs["Color"], gbsdf.inputs["Base Color"])
ground_mat.node_tree.links.new(gbsdf.outputs["BSDF"], gout.inputs["Surface"])
ground.data.materials.append(ground_mat)

# --- Duck -------------------------------------------------------------------
duck_objs = import_fbx(DUCK)
duck_root = root_empty("Duck_Root")
parent_unparented(duck_objs, duck_root)
duck_action = set_idle_action(duck_objs, "Idle")
duck_root.location = (0, 0, 0)

# --- Buffalo ----------------------------------------------------------------
buffalo_objs = import_fbx(BUFFALO)
buffalo_root = root_empty("Buffalo_Root")
parent_unparented(buffalo_objs, buffalo_root)
buffalo_root.location = (2.6, 3.1, 0)
buffalo_root.rotation_euler = (0, 0, math.radians(-18))

# --- Gorilla ----------------------------------------------------------------
gorilla_objs = import_fbx(GORILLA)
gorilla_root = root_empty("Gorilla_Root")
parent_unparented(gorilla_objs, gorilla_root)
set_idle_action(gorilla_objs, "Idle")
gorilla_root.scale = (320, 320, 320)
gorilla_root.location = (-2.4, 3.2, 0)
gorilla_root.rotation_euler = (0, 0, math.radians(18))

# --- Coconuts ---------------------------------------------------------------
coconut_objs = import_fbx(COCONUT)
base_coconut = next(o for o in coconut_objs if o.type == "MESH")
coconut_objs[0].location = (0, 0, 0)
coco_mat = bpy.data.materials.new("KeyArt Coconut")
coco_mat.use_nodes = True
coco_bsdf = coco_mat.node_tree.nodes.get("Principled BSDF")
coco_bsdf.inputs["Base Color"].default_value = (0.33, 0.17, 0.07, 1)
coco_bsdf.inputs["Roughness"].default_value = 0.72
for obj in coconut_objs:
    if obj.type == "MESH":
        obj.data.materials.clear()
        obj.data.materials.append(coco_mat)
coconut_positions = [
    (-2.2, -1.4, 2.5, 2.2, 25),
    (2.4, -0.6, 2.9, 2.0, -40),
    (0.7, 1.0, 3.5, 1.8, 70),
]
for i, (x, y, z, s, yaw) in enumerate(coconut_positions):
    if i == 0:
        obj = base_coconut
    else:
        obj = base_coconut.copy()
        obj.data = base_coconut.data.copy()
        bpy.context.collection.objects.link(obj)
    obj.name = "KeyArt_Coconut_%d" % i
    obj.location = (x, y, z)
    obj.rotation_euler = (math.radians(35 + i * 20), math.radians(yaw), math.radians(15))
    obj.scale = (s, s, s)

# Remove FBX-imported cameras/lights, if any.
for obj in list(scene.objects):
    if obj.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(obj, do_unlink=True)

# --- Backdrop gradient ------------------------------------------------------
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 11, 9))
backdrop = bpy.context.object
backdrop.name = "KeyArt_Backdrop"
backdrop.scale = (36, 24, 1)
backdrop.rotation_euler = (math.radians(90), 0, 0)
bmat = bpy.data.materials.new("KeyArt Backdrop")
bmat.use_nodes = True
bn = bmat.node_tree.nodes
bn.clear()
bout = bn.new("ShaderNodeOutputMaterial")
bemit = bn.new("ShaderNodeEmission")
bemit.inputs["Strength"].default_value = 1.0
bramp = bn.new("ShaderNodeValToRGB")
bramp.color_ramp.elements[0].position = 0.0
bramp.color_ramp.elements[0].color = (0.40, 0.60, 0.28, 1)
bramp.color_ramp.elements[1].position = 1.0
bramp.color_ramp.elements[1].color = (1.0, 0.96, 0.86, 1)
mid = bramp.color_ramp.elements.new(0.55)
mid.color = (0.72, 0.83, 0.58, 1)
bcoord = bn.new("ShaderNodeTexCoord")
bsep = bn.new("ShaderNodeSeparateXYZ")
bmat.node_tree.links.new(bcoord.outputs["Generated"], bsep.inputs["Vector"])
bmat.node_tree.links.new(bsep.outputs["Y"], bramp.inputs["Fac"])
bmat.node_tree.links.new(bramp.outputs["Color"], bemit.inputs["Color"])
bmat.node_tree.links.new(bemit.outputs["Emission"], bout.inputs["Surface"])
backdrop.data.materials.append(bmat)

# --- Lights -----------------------------------------------------------------
def area_light(name, loc, energy, size, target=(0, 0, 1.6), color=(1, 1, 1)):
    data = bpy.data.lights.new(name, "AREA")
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    data.color = color
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = loc
    track_to(obj, target)
    return obj


area_light("Key", (-5, -6, 8), 1500, 7, color=(1.0, 0.96, 0.88))
area_light("Fill", (6, -4, 4), 450, 6, color=(0.86, 0.92, 1.0))
area_light("Rim", (0, 7, 7), 900, 5, color=(1.0, 0.90, 0.80))

world = bpy.data.worlds.new("KeyArt World")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.55
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.75, 0.82, 0.70, 1)
scene.world = world

# --- Camera -----------------------------------------------------------------
focus = root_empty("FocusTarget")
focus.location = (0, 0, 1.55)

cam_data = bpy.data.cameras.new("KeyArt Camera")
cam_data.lens = 35
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = 24
cam_data.dof.use_dof = True
cam_data.dof.focus_object = focus
cam_data.dof.aperture_fstop = 2.8
cam = bpy.data.objects.new("KeyArt Camera", cam_data)
bpy.context.collection.objects.link(cam)
cam.location = (0, -10.0, 2.2)
track_to(cam, (0, 0, 1.5))
scene.camera = cam

# --- Render settings --------------------------------------------------------
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.cycles.use_denoising = True
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0

scene.render.filepath = os.path.join(OUT, "keyart_portrait_1080x1920.png")
bpy.ops.render.render(write_still=True)
print("KEYART", scene.render.filepath, flush=True)

# --- Store icon -------------------------------------------------------------
for root in (gorilla_root, buffalo_root):
    for obj in [root] + list(root.children_recursive):
        obj.hide_render = True
for obj in scene.objects:
    if obj.name.startswith("KeyArt_Coconut"):
        obj.hide_render = True
focus.location = (0, 0, 2.5)
cam_data.lens = 60
cam_data.dof.aperture_fstop = 3.2
cam.location = (0, -3.6, 2.55)
track_to(cam, (0, 0, 2.45))
scene.render.resolution_x = 512
scene.render.resolution_y = 512
scene.render.filepath = os.path.join(OUT, "icon_store_512x512.png")
bpy.ops.render.render(write_still=True)
print("ICON", scene.render.filepath, flush=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "keyart_compose.blend"))
print("ACTIONS duck=", duck_action, flush=True)
