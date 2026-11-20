import bpy
import os
from mathutils import Vector

folder = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.frame_set(1)
rig = bpy.data.objects.get('BuffaloJump_Trial_Rig')
if not rig:
    raise RuntimeError('Original rig missing')

# Retain the original pieces and rig, but give the cloth edges visible depth.
for obj in scene.objects:
    if obj.type != 'MESH':
        continue
    if any(obj.name.startswith(name) for name in ('Jacket front panel', 'Suit lapel', 'Shirt collar', 'Pocket flap', 'Shirt front')):
        for mod in obj.modifiers:
            if mod.type == 'SOLIDIFY':
                mod.thickness = .026 if 'lapel' in obj.name.lower() or 'collar' in obj.name.lower() else .018
                mod.offset = 0
            elif mod.type == 'BEVEL':
                mod.width = .014
                mod.segments = 3

tie_mat = bpy.data.materials.new('MAT_Tie_Blue')
tie_mat.diffuse_color = (.025, .095, .23, 1)
tie_mat.use_nodes = True
nodes = tie_mat.node_tree.nodes
principled = next((n for n in nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None) or nodes.new('ShaderNodeBsdfPrincipled')
output = next((n for n in nodes if n.bl_idname == 'ShaderNodeOutputMaterial' and n.is_active_output), None) or nodes.new('ShaderNodeOutputMaterial')
if not output.inputs['Surface'].is_linked:
    tie_mat.node_tree.links.new(principled.outputs['BSDF'], output.inputs['Surface'])
principled.inputs['Base Color'].default_value = tie_mat.diffuse_color
principled.inputs['Roughness'].default_value = .75

def cloth_piece(name, vertices):
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(vertices, [], [list(range(len(vertices)))])
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = rig
    obj.data.materials.append(tie_mat)
    group = obj.vertex_groups.new(name='torso')
    group.add(list(range(len(vertices))), 1.0, 'REPLACE')
    solid = obj.modifiers.new('Fabric thickness', 'SOLIDIFY')
    solid.thickness = .018
    solid.offset = 0
    bevel = obj.modifiers.new('Soft fabric edge', 'BEVEL')
    bevel.width = .012
    bevel.segments = 3
    armature = obj.modifiers.new('Follow existing torso rig', 'ARMATURE')
    armature.object = rig
    return obj

cloth_piece('SM_Tie_Knot', [(-.085, -.365, 1.86), (.085, -.365, 1.86), (.055, -.383, 1.75), (-.055, -.383, 1.75)])
cloth_piece('SM_Tie_Blade', [(-.05, -.393, 1.75), (.05, -.393, 1.75), (.09, -.46, 1.40), (0, -.47, 1.32), (-.09, -.46, 1.40)])

camera = scene.camera
camera.location = (4, -7.5, 4)
camera.rotation_euler = (Vector((0, 0, 1.55)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 4.5
scene.render.resolution_x = scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, 'Buffalo_Clothing_Trial_v02.blend'))
for frame, name in [(1, 'front_3quarter.png'), (19, 'jump_pose.png')]:
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(folder, name)
    bpy.ops.render.render(write_still=True)
print('CLOTHING_TRIAL_SAVED', len(bpy.data.actions), 'actions')
