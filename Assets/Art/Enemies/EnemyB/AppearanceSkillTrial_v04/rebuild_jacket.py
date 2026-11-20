import bpy
import math
import os
from mathutils import Vector

folder = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.frame_set(1)
rig = bpy.data.objects.get('BuffaloJump_Trial_Rig')
if not rig:
    raise RuntimeError('Missing original rig')

# Remove trial-only visual clutter from the render while keeping it editable.
for obj in scene.objects:
    if obj.name.startswith(('SM_SleeveFold_', 'SM_Jacket_RolledHem')):
        obj.hide_render = True
        obj.hide_viewport = True

# Shape the base into a tailored jacket: fuller shoulders, a subtly narrower waist.
# The separate front panels get the same transform so the layers stay aligned.
for obj in list(scene.objects):
    if obj.type != 'MESH':
        continue
    names = ('Jacket', 'Suit lapel', 'Shirt front', 'Shirt collar', 'Pocket flap', 'Coat button', 'Shirt button', 'SM_Tie_')
    if not any(obj.name.startswith(name) for name in names):
        continue
    inverse = obj.matrix_world.inverted_safe()
    for v in obj.data.vertices:
        p = obj.matrix_world @ v.co
        if p.z < .8 or p.z > 2.05:
            continue
        shoulder = max(0.0, min(1.0, (p.z - 1.45) / .48))
        waist = max(0.0, 1.0 - abs(p.z - 1.12) / .36)
        p.x *= 1.0 + .07 * shoulder - .035 * waist
        v.co = inverse @ p
    obj.data.update()

# Pull lapels forward and give their edge a rounded fabric roll.
for obj in scene.objects:
    if obj.type != 'MESH' or not obj.name.startswith('Suit lapel'):
        continue
    for vert in obj.data.vertices:
        vert.co.y -= .009
    for modifier in obj.modifiers:
        if modifier.type == 'SOLIDIFY':
            modifier.thickness = .026
        if modifier.type == 'BEVEL':
            modifier.width = .012
            modifier.segments = 3

# Add a subtle actual fabric micro-normal, rather than thick strips on the sleeve.
for name in ('Suit navy blue', 'Suit lapel'):
    mat = bpy.data.materials.get(name)
    if not mat or not mat.use_nodes:
        continue
    nodes = mat.node_tree.nodes
    shader = next((n for n in nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if not shader:
        continue
    shader.inputs['Roughness'].default_value = .82
    noise = nodes.new('ShaderNodeTexNoise')
    noise.name = 'Fine woven cloth'
    noise.inputs['Scale'].default_value = 160
    noise.inputs['Detail'].default_value = 2
    bump = nodes.new('ShaderNodeBump')
    bump.name = 'Subtle fabric weave'
    bump.inputs['Strength'].default_value = .12
    bump.inputs['Distance'].default_value = .003
    mat.node_tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    mat.node_tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])

camera = scene.camera
camera.location = (4, -7.5, 4)
camera.rotation_euler = (Vector((0, 0, 1.55)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 4.5
scene.render.resolution_x = scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, 'Buffalo_Clothing_Trial_v04.blend'))
for frame, filename in ((1, 'standing_3quarter.png'), (19, 'jump_pose.png'), (41, 'landing_pose.png')):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(folder, filename)
    bpy.ops.render.render(write_still=True)
camera.location = (0, -8, 3)
camera.rotation_euler = (Vector((0, 0, 1.6)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.frame_set(1)
scene.render.filepath = os.path.join(folder, 'standing_front.png')
bpy.ops.render.render(write_still=True)
print('SAVED clothing v04; original action count:', len(bpy.data.actions))
