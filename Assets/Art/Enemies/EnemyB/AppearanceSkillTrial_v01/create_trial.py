import bpy
import math
import os
from mathutils import Vector

folder = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.frame_set(1)
camera = bpy.data.objects.get('TopDown Preview Camera (not exported)')
rig = bpy.data.objects.get('BuffaloJump_Trial_Rig')
if not camera or not rig or not bpy.data.objects.get('Nose front'):
    raise RuntimeError('Original camera, rig or nose is missing')
scene.camera = camera
camera.location = (4.0, -7.5, 4.0)
camera.rotation_euler = (Vector((0, 0, 1.55)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 4.5
scene.render.resolution_x = 800
scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = os.path.join(folder, 'before_3quarter.png')
bpy.ops.render.render(write_still=True)

# A separate, fully head-weighted ring preserves the original animated meshes.
gold = bpy.data.materials.new('MAT_NoseRing_Gold')
gold.diffuse_color = (0.85, 0.49, 0.045, 1.0)
gold.use_nodes = True
shader = gold.node_tree.nodes.get('Principled BSDF')
if shader is None:
    shader = gold.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
    output = gold.node_tree.nodes.get('Material Output') or gold.node_tree.nodes.new('ShaderNodeOutputMaterial')
    gold.node_tree.links.new(shader.outputs['BSDF'], output.inputs['Surface'])
shader.inputs['Base Color'].default_value = gold.diffuse_color
shader.inputs['Metallic'].default_value = 0.65
shader.inputs['Roughness'].default_value = 0.3
bpy.ops.mesh.primitive_torus_add(major_segments=32, minor_segments=8, location=(0, -0.755, 2.23), rotation=(math.pi / 2, 0, 0), major_radius=0.18, minor_radius=0.035)
ring = bpy.context.object
ring.name = 'SM_NoseRing_Head'
bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
ring.parent = rig
ring.data.materials.append(gold)
group = ring.vertex_groups.new(name='head')
group.add(list(range(len(ring.data.vertices))), 1.0, 'REPLACE')
modifier = ring.modifiers.new('Follow existing head rig', 'ARMATURE')
modifier.object = rig
for polygon in ring.data.polygons:
    polygon.use_smooth = True

# The original materials are retained and tuned only in this separate blend.
for name, color in [('Suit navy blue', (0.045, 0.14, 0.34, 1)), ('Suit lapel', (0.075, 0.18, 0.39, 1))]:
    material = bpy.data.materials.get(name)
    if material:
        material.diffuse_color = color
        if material.use_nodes:
            node = material.node_tree.nodes.get('Principled BSDF')
            if node: node.inputs['Base Color'].default_value = color

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, 'Buffalo_AppearanceSkill_Trial_v01.blend'))
scene.render.filepath = os.path.join(folder, 'after_3quarter.png')
bpy.ops.render.render(write_still=True)
camera.location = (0.0, -8.0, 3.0)
camera.rotation_euler = (Vector((0, 0, 1.6)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
scene.render.filepath = os.path.join(folder, 'after_front.png')
bpy.ops.render.render(write_still=True)
print('TRIAL_SAVED', ring.name, 'vertices', len(ring.data.vertices), 'actions', len(bpy.data.actions))
