"""Create a 24-frame buffalo run cycle on the existing rig and export FBX.

Pipeline: open the Jump v09 .blend -> new action -> keyframe legs/arms/torso ->
save a separate .blend -> export FBX with the same settings used by jump trials.
Does not modify the source .blend.
"""
import math
import os

import bpy

SRC = r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v09/Buffalo_Jump_Trial_v09.blend"
OUT_DIR = r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/RunAnimation_v02"
BLEND = os.path.join(OUT_DIR, "Buffalo_Run_v02.blend")
FBX = os.path.join(OUT_DIR, "Buffalo_Run_v02.fbx")
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=SRC)
scene = bpy.context.scene
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 17

arm = bpy.data.objects["BuffaloJump_Trial_Rig"]
arm.animation_data_clear()
action = bpy.data.actions.new("Buffalo_Run_Trial")
arm.animation_data_create()
arm.animation_data.action = action

for pose_bone in arm.pose.bones:
    pose_bone.rotation_mode = "XYZ"


def key_frame(frame, thigh_l, shin_l, foot_l, thigh_r, shin_r, foot_r,
              arm_l, arm_r, root_z, torso_x):
    scene.frame_set(frame)
    rotations = {
        "thigh.L": thigh_l,
        "shin.L": shin_l,
        "foot.L": foot_l,
        "thigh.R": thigh_r,
        "shin.R": shin_r,
        "foot.R": foot_r,
        "arm.L": arm_l,
        "arm.R": arm_r,
    }
    for name, degrees in rotations.items():
        pose_bone = arm.pose.bones[name]
        pose_bone.rotation_euler = (math.radians(degrees), 0.0, 0.0)
        pose_bone.keyframe_insert("rotation_euler", frame=frame)

    torso = arm.pose.bones["torso"]
    torso.rotation_euler = (math.radians(torso_x), 0.0, 0.0)
    torso.keyframe_insert("rotation_euler", frame=frame)

    root = arm.pose.bones["root"]
    root.location = (0.0, 0.0, root_z)
    root.keyframe_insert("location", frame=frame)


# 24 fps, 16-frame loop (0.67 s, two steps): frame 1 and 17 are identical.
key_frame(1, 38, -10, 8, -38, -50, -12, -28, 28, 0.0, 8)
key_frame(5, 0, -24, 0, 0, -24, 0, 0, 0, 0.07, 8)
key_frame(9, -38, -50, -12, 38, -10, 8, 28, -28, 0.0, 8)
key_frame(13, 0, -24, 0, 0, -24, 0, 0, 0, 0.07, 8)
key_frame(17, 38, -10, 8, -38, -50, -12, -28, 28, 0.0, 8)

for layer in action.layers:
    for strip in layer.strips:
        for slot in action.slots:
            channelbag = strip.channelbag(slot)
            if channelbag is None:
                continue
            for curve in channelbag.fcurves:
                for point in curve.keyframe_points:
                    point.interpolation = "BEZIER"

# Keep only the run action in the exported FBX.
for old_action in list(bpy.data.actions):
    if old_action != action:
        bpy.data.actions.remove(old_action)

scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=BLEND)

bpy.ops.object.select_all(action="DESELECT")
for obj in bpy.data.objects:
    if obj.type in {"MESH", "ARMATURE"} and not obj.name.startswith("Preview"):
        obj.select_set(True)
arm.select_set(True)
bpy.context.view_layer.objects.active = arm

bpy.ops.export_scene.fbx(
    filepath=FBX,
    use_selection=True,
    object_types={"MESH", "ARMATURE"},
    axis_forward="-Z",
    axis_up="Y",
    apply_scale_options="FBX_SCALE_ALL",
    add_leaf_bones=False,
    bake_anim=True,
    bake_anim_use_all_actions=True,
    bake_anim_use_nla_strips=False,
    bake_anim_use_all_bones=True,
    bake_anim_simplify_factor=0,
    bake_anim_force_startend_keying=True,
)

print("RUN_EXPORT_OK", BLEND)
print("RUN_EXPORT_OK", FBX)
