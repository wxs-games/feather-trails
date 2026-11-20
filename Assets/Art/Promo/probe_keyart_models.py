"""Probe the hero FBX assets before composing the P1-11 key art."""

from __future__ import annotations

import bpy
from mathutils import Vector

MODELS = {
    "duck": r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Player/Concept/Player_Goose_Animated_v03.fbx",
    "buffalo": r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v08/Buffalo_DirectGame_v08.fbx",
    "gorilla": r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyC/OptimizedGorilla_v06test/EnemyC_Gorilla_Dressed.fbx",
    "coconut": r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyC/EnemyC_Coconut_v01/EnemyC_Coconut_v01.fbx",
}

for label, path in MODELS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=path)
    scene = bpy.context.scene
    objs = list(scene.objects)
    meshes = [o for o in objs if o.type == "MESH"]
    lo = [1e9, 1e9, 1e9]
    hi = [-1e9, -1e9, -1e9]
    for obj in meshes:
        for corner in obj.bound_box:
            world = obj.matrix_world @ Vector(corner)
            for i in range(3):
                lo[i] = min(lo[i], world[i])
                hi[i] = max(hi[i], world[i])
    actions = [a.name for a in bpy.data.actions]
    mats = sorted({m.name for o in meshes for m in o.data.materials if m})
    images = [i.name for i in bpy.data.images if i.name != "Render Result"]
    print(
        "MODEL",
        label,
        "objects=", len(objs),
        "meshes=", len(meshes),
        "bbox_min=", [round(v, 3) for v in lo],
        "bbox_max=", [round(v, 3) for v in hi],
        "actions=", actions,
        "materials=", mats,
        "images=", images,
        flush=True,
    )
