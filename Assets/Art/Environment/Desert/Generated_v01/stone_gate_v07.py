"""Build a sculpted, game-sized desert gateway. Run with Blender --background --python.

The export contains only the gateway and its attached plants. Render lighting/ground
are preview-only. Unit scale: 1 Blender unit = 1 Unity metre.
"""
import bpy
import math
import os
import random
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
random.seed(73)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)


def mat(name, hex_color, roughness=0.83):
    rgb = tuple(int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4))
    linear = tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
                   for v in rgb)
    material = bpy.data.materials.new(name)
    material.diffuse_color = (*linear, 1)
    material.use_nodes = True
    bsdf = material.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*linear, 1)
    bsdf.inputs["Roughness"].default_value = roughness
    return material


sandstones = [mat("Sandstone cream", "E8B76D"), mat("Sandstone apricot", "DEA15D"),
              mat("Sandstone warm", "CD8B4C"), mat("Sandstone pale", "F2CB86")]
recess = mat("Recessed stone", "915C36")
gold = mat("Sun gold", "FFD35E", 0.65)
dark_gold = mat("Gold shadow", "B87926")
red = mat("Banner coral", "C94425")
red_shadow = mat("Banner underside", "8B2B1A")
green = mat("Cactus green", "4B9B54")
green_light = mat("Cactus rib", "75BA68")
thorn = mat("Cactus thorns", "E4D595")
pink = mat("Cactus bloom", "F77B61")
asset = []


def mesh_obj(name, verts, faces, material):
    mesh = bpy.data.meshes.new(name + " mesh")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    asset.append(obj)
    return obj


def bevel(obj, width, segments=2):
    modifier = obj.modifiers.new("Hand worn corners", "BEVEL")
    modifier.width = width
    modifier.segments = segments
    modifier.affect = "EDGES"
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=modifier.name)
    normal = obj.modifiers.new("Soft weighted normals", "WEIGHTED_NORMAL")
    bpy.ops.object.modifier_apply(modifier=normal.name)


def stone_block(name, x, z, width, depth, height, material, skew=0):
    # Cut bevelled stone: broad central face plus an uneven, chamfered rim.
    # This catches light like masonry instead of a stack of rounded UI buttons.
    x0, x1 = x - width / 2, x + width / 2
    z0, z1 = z - height / 2, z + height / 2
    front, back = -.5 - depth / 2, -.5 + depth / 2
    clip = min(width, height) * .12
    outline = [(x0 + clip + skew, z0), (x1 - clip, z0 + .015),
               (x1 + skew, z0 + clip), (x1 - .015, z1 - clip),
               (x1 - clip, z1), (x0 + clip + skew, z1 - .01),
               (x0, z1 - clip), (x0 + .02, z0 + clip)]
    center_x = (x0 + x1) / 2
    center_z = (z0 + z1) / 2
    inner = [(center_x + (px - center_x) * .84,
              center_z + (pz - center_z) * .76) for px, pz in outline]
    verts = ([(px, front, pz) for px, pz in outline] +
             [(px, front - .035, pz) for px, pz in inner] +
             [(px, back, pz) for px, pz in outline])
    faces = [tuple(range(8, 16)), tuple(range(23, 15, -1))]
    for i in range(8):
        j = (i + 1) % 8
        faces.append((i, j, 8 + j, 8 + i))
        faces.append((i, 16 + i, 16 + j, j))
    obj = mesh_obj(name, verts, faces, material)
    bevel(obj, min(.018, height * .055), 1)
    tri = obj.modifiers.new("Safe source triangles", "TRIANGULATE")
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=tri.name)
    return obj


def sphere(name, loc, scale, material, seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    asset.append(obj)
    return obj


def tube(name, points, radius, material, resolution=2):
    curve = bpy.data.curves.new(name + " curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 3
    curve.bevel_depth = radius
    curve.bevel_resolution = resolution
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(material)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    obj = bpy.context.object
    asset.append(obj)
    return obj


# Broad stepped feet, five masonry courses, shallow carved side panels.
for side in (-1, 1):
    x = side * 1.9
    stone_block("Wide foundation", x, .16, 1.20, 1.05, .30, sandstones[2])
    stone_block("Lower footing", x, .43, 1.06, .95, .25, sandstones[0])
    for course in range(5):
        stone_block("Pillar hand-cut course", x + random.uniform(-.035, .035),
                    .78 + course * .47, .79 + (course % 2) * .055, .82,
                    .425, sandstones[(course + (side + 1)) % 4],
                    random.uniform(-.025, .025))
    stone_block("Flared carved capital", x, 3.08, 1.15, 1.02, .27, sandstones[0])
    # Recessed relief is legible from the isometric gameplay camera.
    for course in (1, 3):
        z = .78 + course * .47
        stone_block("Inset relief panel", x, z, .42, .025, .19, recess)
        stone_block("Relief highlight", x, z + .018, .34, .030, .12, sandstones[3])


# Separate wedge-shaped voussoirs. Their thickness and depth vary by a few cm.
# The gaps are real dark joints rather than decorative lines on a smooth ring.
count = 13
inner_radius, outer_radius = 1.53, 2.38
arch_center_z = 2.83
for index in range(count):
    theta0 = math.pi * index / count + .009
    theta1 = math.pi * (index + 1) / count - .009
    # Arch spans left-to-right, opening downwards.
    r0 = inner_radius + random.uniform(-.012, .012)
    r1 = outer_radius + random.uniform(-.022, .022)
    coords = []
    for y in (-.95, -.05):
        for r, angle in ((r0, theta0), (r0, theta1),
                         (r1, theta1), (r1, theta0)):
            coords.append((r * math.cos(angle), y, arch_center_z + r * math.sin(angle)))
    faces = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1),
             (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    stone = mesh_obj("Arch voussoir %02d" % index, coords, faces,
                     sandstones[(index * 3 + 1) % 4])
    bevel(stone, .028, 2)


# Hanging cloth has folds in depth, scalloped hem, and a visible rolled edge.
cols, rows = 24, 8
cloth_verts = []
cloth_faces = []
for row in range(rows + 1):
    t = row / rows
    for col in range(cols + 1):
        u = col / cols
        x = (u - .5) * 2.44
        hem = .10 * math.cos(u * math.pi * 6) + .045 * math.sin(u * math.pi * 2)
        z = 3.50 - t * (.55 + hem * t)
        y = -1.06 - .052 * math.sin(u * math.pi * 6) * t
        cloth_verts.append((x, y, z))
for row in range(rows):
    for col in range(cols):
        a = row * (cols + 1) + col
        cloth_faces.append((a, a + 1, a + cols + 2, a + cols + 1))
banner = mesh_obj("Woven banner with folds", cloth_verts, cloth_faces, red)
solid = banner.modifiers.new("Fabric thickness", "SOLIDIFY")
solid.thickness = .025
solid.material_offset = 0
bpy.context.view_layer.objects.active = banner
bpy.ops.object.modifier_apply(modifier=solid.name)
tube("Fabric top binding", [(-1.22, -1.055, 3.51), (0, -1.055, 3.52),
                            (1.22, -1.055, 3.51)], .038, red_shadow)
for x in (-1.10, -.72, -.34, .04, .42, .8, 1.10):
    tube("Gold hanging stitch", [(x, -1.095, 3.52), (x, -1.09, 3.44)], .010, gold)
hem_points = []
for col in range(cols + 1):
    u = col / cols
    x = (u - .5) * 2.44
    hem = .10 * math.cos(u * math.pi * 6) + .045 * math.sin(u * math.pi * 2)
    hem_points.append((x, -1.12 - .052 * math.sin(u * math.pi * 6), 2.95 - hem))
tube("Gold stitched cloth hem", hem_points, .012, gold, 2)
for side in (-1, 1):
    x = side * 1.19
    tube("Banner end tassel", [(x, -1.12, 2.95), (x, -1.12, 2.79)], .028, dark_gold)
    sphere("Banner end bead", (x, -1.12, 2.77), (.048, .048, .06), gold, 12, 6)

# Stylised embossed sun with a substantial silhouette and radial rays.
sphere("Sun medallion", (0, -1.14, 3.20), (.155, .027, .155), gold, 16, 8)
for i in range(10):
    a = i * math.tau / 10
    tube("Sun ray", [(.205 * math.cos(a), -1.14, 3.20 + .205 * math.sin(a)),
                     (.255 * math.cos(a), -1.14, 3.20 + .255 * math.sin(a))], .012, gold, 2)


def cactus(x, size, flip):
    y = -.15
    sphere("Cactus main stem", (x, y, .57 * size),
           (.25 * size, .23 * size, .61 * size), green, 14, 8)
    # Saguaro arms bend up from the main body and end in rounded tips.
    for direction, height in ((flip, .60), (-flip, .43)):
        points = [(x + direction * .17 * size, y, height * size),
                  (x + direction * .42 * size, y, height * size),
                  (x + direction * .50 * size, y, (height + .25) * size)]
        tube("Upturned cactus arm", points, .105 * size, green)
        sphere("Arm tip", points[-1], (.105 * size, .105 * size, .105 * size), green)
    # A few broad ribs read well at small on-screen size.
    for shift in (-.13, 0, .13):
        tube("Cactus vertical rib", [(x + shift * size, y - .225 * size, .19 * size),
                                     (x + shift * size, y - .255 * size, .65 * size),
                                     (x + shift * .5 * size, y - .21 * size, 1.02 * size)],
             .010 * size, green_light, 2)
    center = (x, y, 1.18 * size)
    sphere("Flower centre", center, (.073 * size,) * 3, gold, 12, 6)
    for i in range(5):
        a = i * math.tau / 5
        sphere("Coral flower petal", (x + .094 * math.cos(a) * size,
                                     y + .094 * math.sin(a) * size, center[2]),
               (.070 * size, .060 * size, .035 * size), pink, 12, 6)


cactus(-2.88, .82, -1)
cactus(2.92, .98, 1)


# Save editable asset and make an FBX whose origin is between the two feet.
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.render.resolution_x = 1200
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.world.color = (.62, .78, 1.0)
# Keep the source meshes separate for editing, but group export geometry by
# material so Unity receives a small number of renderers/draw calls.
export_objects = []
for material in bpy.data.materials:
    members = [obj for obj in asset if obj.type == "MESH" and
               obj.data.materials and obj.data.materials[0] == material]
    if not members:
        continue
    bpy.ops.object.select_all(action="DESELECT")
    copies = []
    for obj in members:
        copy = obj.copy()
        copy.data = obj.data.copy()
        bpy.context.collection.objects.link(copy)
        copy.select_set(True)
        copies.append(copy)
    bpy.context.view_layer.objects.active = copies[0]
    if len(copies) > 1:
        bpy.ops.object.join()
    joined = bpy.context.object
    joined.name = "EXPORT " + material.name
    triangulate = joined.modifiers.new("Unity-safe triangles", "TRIANGULATE")
    triangulate.keep_custom_normals = True
    bpy.context.view_layer.objects.active = joined
    bpy.ops.object.modifier_apply(modifier=triangulate.name)
    export_objects.append(joined)
bpy.ops.object.select_all(action="DESELECT")
for obj in export_objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = export_objects[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, "DesertGate_v07.fbx"),
                         use_selection=True, object_types={"MESH"},
                         axis_forward="-Z", axis_up="Y", add_leaf_bones=False)
for obj in export_objects:
    bpy.data.objects.remove(obj, do_unlink=True)

# Camera and preview environment belong to the .blend, not the FBX.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.02))
plane = bpy.context.object
plane.name = "PREVIEW_ONLY warm sand floor"
plane.data.materials.append(mat("Preview sand", "F4D799"))
bpy.ops.object.light_add(type="AREA", location=(-4, -6, 9))
sun = bpy.context.object
sun.name = "PREVIEW_ONLY soft key light"
sun.data.energy = 1100
sun.data.shape = "DISK"
sun.data.size = 7
bpy.ops.object.camera_add(location=(7, -11, 6.2))
camera = bpy.context.object
camera.name = "PREVIEW_ONLY isometric camera"
camera.rotation_euler = (Vector((0, -.3, 2.3)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 7.7
scene.camera = camera
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "DesertGate_v07.png")
scene.view_settings.view_transform = "AgX"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "DesertGate_v07.blend"))
bpy.ops.render.render(write_still=True)

triangles = 0
for obj in asset:
    if obj.type == "MESH":
        obj.data.calc_loop_triangles()
        triangles += len(obj.data.loop_triangles)
print("DESERT_GATE_V07_DONE", "objects", len(asset), "triangles", triangles)


