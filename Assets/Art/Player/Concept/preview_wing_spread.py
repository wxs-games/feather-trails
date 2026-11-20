import bpy, os, json, math
from mathutils import Vector

folder = CONCEPT_OUTPUT_DIR
scene = bpy.data.scenes.get('Player_Animated_v03_Final')
if not scene:
    raise RuntimeError('请在 Blender 中打开 Player_Goose_Animated_v03.blend。')
rig = next((o for o in scene.objects if o.type == 'ARMATURE' and 'Wing.L' in o.pose.bones), None)
if not rig or not scene.camera:
    raise RuntimeError('测试场景缺少角色骨架或预览相机。')
for label in ['Front', 'Side']:
    if os.path.exists(os.path.join(folder, 'Wing_Spread_Test_' + label + '.png')):
        raise RuntimeError('测试图已存在，避免覆盖。')

old_scene = bpy.context.window.scene
old_frame = scene.frame_current
old_action = rig.animation_data.action if rig.animation_data else None
old_slot = rig.animation_data.action_slot if rig.animation_data and old_action else None
old_matrices = {p.name: p.matrix_basis.copy() for p in rig.pose.bones}
old_modes = {p.name: p.rotation_mode for p in rig.pose.bones}
old_camera = scene.camera
old_path = scene.render.filepath
old_x, old_y, old_percent = scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage
camera = old_camera.copy(); camera.data = old_camera.data.copy()
scene.collection.objects.link(camera)
try:
    bpy.context.window.scene = scene
    if rig.animation_data: rig.animation_data.action = None
    for p in rig.pose.bones: p.matrix_basis.identity()
    for name, direction in [('Wing.L', Vector((-1, 0, 0))), ('Wing.R', Vector((1, 0, 0)))]:
        pose = rig.pose.bones[name]
        rest = rig.data.bones[name]
        basis = rest.matrix_local.to_3x3()
        local_target = basis.inverted() @ direction
        pose.rotation_mode = 'QUATERNION'
        pose.rotation_quaternion = Vector((0, 1, 0)).rotation_difference(local_target.normalized())
    bpy.context.view_layer.update()
    scene.camera = camera
    scene.render.resolution_x = 900; scene.render.resolution_y = 900; scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    camera.data.type = 'ORTHO'; camera.data.ortho_scale = 4.4
    target = Vector((0, 0, 1.48))
    for label, location in [('Front', (0, -8, 1.8)), ('Side', (8, 0, 1.8))]:
        camera.location = location
        camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
        scene.render.filepath = os.path.join(folder, 'Wing_Spread_Test_' + label + '.png')
        bpy.ops.render.render(write_still=True, scene=scene.name)
    print(json.dumps({'rig': rig.name, 'views': ['Front','Side'], 'model_saved': False}))
finally:
    scene.camera = old_camera; scene.render.filepath = old_path
    scene.render.resolution_x = old_x; scene.render.resolution_y = old_y; scene.render.resolution_percentage = old_percent
    if rig.animation_data:
        rig.animation_data.action = old_action
        if old_action and old_slot: rig.animation_data.action_slot = old_slot
    scene.frame_set(old_frame)
    for p in rig.pose.bones:
        p.rotation_mode = old_modes[p.name]
        p.matrix_basis = old_matrices[p.name]
    camera.hide_render = True
    bpy.context.window.scene = old_scene
