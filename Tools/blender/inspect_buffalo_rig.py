"""Inspect the buffalo rig and existing actions. Read-only: does not save the .blend."""
import bpy

print("=== OBJECTS ===")
for obj in bpy.data.objects:
    print("OBJ", obj.name, obj.type, "parent=", obj.parent.name if obj.parent else None)

print("=== ARMATURES ===")
for obj in bpy.data.objects:
    if obj.type != "ARMATURE":
        continue
    print("ARMATURE", obj.name)
    for bone in obj.data.bones:
        print(
            "BONE",
            bone.name,
            "parent=",
            bone.parent.name if bone.parent else None,
            "head=",
            tuple(round(v, 3) for v in bone.head_local),
            "tail=",
            tuple(round(v, 3) for v in bone.tail_local),
        )

print("=== ACTIONS ===")
for action in bpy.data.actions:
    print("ACTION", action.name, "range=", tuple(action.frame_range))

print("=== NLA / ANIM DATA ===")
for obj in bpy.data.objects:
    if obj.animation_data is not None:
        print(
            "ANIM",
            obj.name,
            "action=",
            obj.animation_data.action.name if obj.animation_data.action else None,
            "tracks=",
            len(obj.animation_data.nla_tracks),
        )
