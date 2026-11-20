"""Create a seamless 10 m desert-ground module and four-tile Blender preview.

The game keeps its existing 200 m Relief_Ground collider and uses the albedo
from this module on that mesh. The FBX is an optional modular terrain piece.
"""
import bpy
import math
import os
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

texture = bpy.data.images.load(os.path.join(OUT, "desert_sand_tile_v02_albedo.png"))
texture.pack()
material = bpy.data.materials.new("Desert sand 10m seamless")
material.use_nodes = True
nodes = material.node_tree.nodes
bsdf = nodes.get("Principled BSDF")
bsdf.inputs["Roughness"].default_value = .94
image_node = nodes.new("ShaderNodeTexImage")
image_node.image = texture
image_node.interpolation = "Linear"
image_node.extension = "REPEAT"
material.node_tree.links.new(image_node.outputs["Color"], bsdf.inputs["Base Color"])

segments = 32
vertices = []
uvs = []
faces = []
for iy in range(segments + 1):
    v = iy / segments
    for ix in range(segments + 1):
        u = ix / segments
        # Periodic height field. Every edge is exactly z=0 for seamless joins.
        height = (.065 * math.sin(2 * math.pi * u) * math.sin(2 * math.pi * v)
                  + .023 * math.sin(4 * math.pi * u) * math.sin(2 * math.pi * v))
        vertices.append(((u - .5) * 10, (v - .5) * 10, height))
        uvs.append((u, v))
for iy in range(segments):
    for ix in range(segments):
        a = iy * (segments + 1) + ix
        faces.append((a, a + 1, a + segments + 2, a + segments + 1))

mesh = bpy.data.meshes.new("Seamless 10m sand mesh")
mesh.from_pydata(vertices, [], faces)
mesh.update()
layer = mesh.uv_layers.new(name="UVMap")
for polygon in mesh.polygons:
    polygon.use_smooth = True
    for loop_index in polygon.loop_indices:
        layer.data[loop_index].uv = uvs[mesh.loops[loop_index].vertex_index]
tile = bpy.data.objects.new("DesertGround_Tile_v02", mesh)
bpy.context.collection.objects.link(tile)
tile.data.materials.append(material)

bpy.ops.object.select_all(action="DESELECT")
tile.select_set(True)
bpy.context.view_layer.objects.active = tile
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "DesertGround_Tile_v02.fbx"),
                         use_selection=True, object_types={"MESH"},
                         axis_forward="-Z", axis_up="Y", add_leaf_bones=False)

# Four-tile preview makes any UV or height seam immediately visible.
for x, y in ((10, 0), (0, 10), (10, 10)):
    duplicate = tile.copy()
    duplicate.data = tile.data
    duplicate.location = (x, y, 0)
    duplicate.name = "PREVIEW_ONLY adjacent tile"
    bpy.context.collection.objects.link(duplicate)

scene = bpy.context.scene
scene.world.color = (.70, .79, .92)
bpy.ops.object.light_add(type="AREA", location=(-5, -7, 14))
light = bpy.context.object
light.name = "PREVIEW_ONLY daylight"
light.data.energy = 1700
light.data.shape = "DISK"
light.data.size = 12
bpy.ops.object.camera_add(location=(15, -18, 18))
camera = bpy.context.object
camera.name = "PREVIEW_ONLY terrain camera"
camera.rotation_euler = (Vector((5, 5, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 26
scene.camera = camera
scene.render.engine = "CYCLES"
scene.cycles.samples = 24
scene.render.resolution_x = 1400
scene.render.resolution_y = 1100
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "DesertGround_SeamPreview_v02.png")
scene.view_settings.view_transform = "AgX"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "DesertGround_Tile_v02.blend"))
bpy.ops.render.render(write_still=True)
print("DESERT_GROUND_DONE", "tris", len(faces) * 2, "edge_height", 0.0)
