import bpy
import math
import os
from mathutils import Vector

folder = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
scene.frame_set(1)
rig = bpy.data.objects.get('BuffaloJump_Trial_Rig')
if rig is None:
    raise RuntimeError('Original buffalo rig missing')

# Add gentle cloth surface variation before the existing armature deformation.
texture = bpy.data.textures.new('TEX_JacketFabric_Soft', type='CLOUDS')
texture.noise_scale = .23
texture.noise_depth = 1
for name in ('Jacket', 'L suit sleeve', 'R suit sleeve'):
    obj = bpy.data.objects.get(name)
    if obj is None:
        raise RuntimeError('Missing garment mesh: ' + name)
    subdiv = obj.modifiers.new('Cloth detail mesh', 'SUBSURF')
    subdiv.subdivision_type = 'SIMPLE'
    subdiv.levels = 1
    subdiv.render_levels = 1
    displace = obj.modifiers.new('Soft cloth surface', 'DISPLACE')
    displace.texture = texture
    displace.texture_coords = 'GLOBAL'
    displace.strength = .022
    displace.mid_level = .5
    # Keep the established bone skinning last in the deformation stack.
    armature_index = next(i for i, m in enumerate(obj.modifiers) if m.type == 'ARMATURE')
    obj.modifiers.move(len(obj.modifiers) - 2, armature_index)
    obj.modifiers.move(len(obj.modifiers) - 1, armature_index + 1)

base = bpy.data.materials.get('Suit navy blue')
if base is None:
    raise RuntimeError('Original suit material missing')
fold_mat = base.copy()
fold_mat.name = 'MAT_ClothFold_Blue'
fold_mat.diffuse_color = (.042, .125, .295, 1)
if fold_mat.use_nodes:
    shader = next((n for n in fold_mat.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled'), None)
    if shader:
        shader.inputs['Base Color'].default_value = fold_mat.diffuse_color
        shader.inputs['Roughness'].default_value = .82

def garment_mesh(name, verts, faces, group_name, material):
    mesh = bpy.data.meshes.new(name + '_Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(obj)
    obj.parent = rig
    obj.data.materials.append(material)
    group = obj.vertex_groups.new(name=group_name)
    group.add(list(range(len(verts))), 1.0, 'REPLACE')
    for poly in mesh.polygons:
        poly.use_smooth = True
    arm = obj.modifiers.new('Follow existing garment rig', 'ARMATURE')
    arm.object = rig
    return obj

# A rounded hem is a separate thin band with actual side thickness.
segments = 32
verts = []
for z, rx, ry in ((.90, .655, .375), (.925, .67, .390), (.96, .682, .397)):
    for i in range(segments):
        a = math.tau * i / segments
        verts.append((rx * math.cos(a), ry * math.sin(a), z))
faces = []
for row in range(2):
    for i in range(segments):
        j = (i + 1) % segments
        faces.append((row * segments + i, row * segments + j, (row + 1) * segments + j, (row + 1) * segments + i))
hem = garment_mesh('SM_Jacket_RolledHem', verts, faces, 'torso', base)
solid = hem.modifiers.new('Hem fabric thickness', 'SOLIDIFY')
solid.thickness = .014
hem.modifiers.move(len(hem.modifiers) - 1, 0)

def fold_strip(name, x0, x1, z0, z1, side):
    vertices = []
    count = 8
    for i in range(count + 1):
        t = i / count
        x = x0 + (x1 - x0) * t
        z = z0 + (z1 - z0) * t + .012 * math.sin(math.pi * t)
        width = .014 * math.sin(math.pi * t)
        # Both sleeves are nearly ellipsoids; put a low, rounded fold on the front surface.
        rel = (x - side * .78) / .36
        y = -.28 * math.sqrt(max(.1, 1 - rel * rel)) - .005
        vertices.extend([(x, y, z - width), (x, y - .004 * math.sin(math.pi*t), z), (x, y, z + width)])
    polygons = []
    for i in range(count):
        for j in range(2):
            a = i * 3 + j
            polygons.append((a, a + 3, a + 4, a + 1))
    return garment_mesh(name, vertices, polygons, 'arm.L' if side < 0 else 'arm.R', fold_mat)

for sign in (-1, 1):
    for idx, height in enumerate((1.27, 1.38)):
        fold_strip('SM_SleeveFold_%s_%d' % ('L' if sign < 0 else 'R', idx + 1), sign*.65, sign*.98, height, height-.045, sign)

camera = scene.camera
camera.location = (4, -7.5, 4)
camera.rotation_euler = (Vector((0, 0, 1.55)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.type = 'ORTHO'
camera.data.ortho_scale = 4.5
scene.render.resolution_x = scene.render.resolution_y = 800
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder, 'Buffalo_Clothing_Trial_v03.blend'))
for frame, name in ((1, 'standing_3quarter.png'), (19, 'jump_pose.png'), (41, 'landing_pose.png')):
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(folder, name)
    bpy.ops.render.render(write_still=True)
print('FABRIC_TRIAL_SAVED', len(bpy.data.actions), 'actions')
