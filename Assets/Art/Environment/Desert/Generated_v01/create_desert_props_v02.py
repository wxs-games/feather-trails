"""Hand-shaped desert prop set for the duck game. Blender 5.1+.

Exports separate FBX files with metre-scale origins at ground level. The .blend
keeps every sculptural part editable; preview camera, lights and floor are not
included in FBX exports. No external textures or licensed assets are used.
"""
import bpy
import math
import os
import random
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
random.seed(1611)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
created = []
groups = {}


def srgb(hex_color):
    values = [int(hex_color[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
                 for v in values)


def material(name, color):
    m = bpy.data.materials.new(name)
    rgba = (*srgb(color), 1)
    m.diffuse_color = rgba
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = rgba
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .83
    return m


stone = [material("Sandstone pale", "EBC481"),
         material("Sandstone honey", "DCA765"),
         material("Sandstone ochre", "BF824D"),
         material("Sandstone highlight", "F3D293")]
stone_crack = material("Stone carved lines", "98623E")
bark = [material("Palm bark warm", "A76D3D"),
        material("Palm bark shadow", "815335"),
        material("Palm bark fresh", "BB8449")]
leaf = [material("Palm leaf deep", "378B4B"),
        material("Palm leaf sunlit", "70BB5B"),
        material("Palm leaf edge", "A0CD66")]
cloth = material("Backpack coral fabric", "D35737")
cloth_dark = material("Backpack seam", "8C392A")
leather = material("Leather warm", "8F5B37")
gold = material("Sun gold", "FFD35E")
green = material("Small oasis leaf", "5CA34E")


def mesh(name, vertices, faces, mat):
    data = bpy.data.meshes.new(name + " mesh")
    data.from_pydata(vertices, [], faces)
    data.update()
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    created.append(obj)
    return obj


def bevel(obj, width=.035, segments=2):
    mod = obj.modifiers.new("Soft carved edges", "BEVEL")
    mod.width = width
    mod.segments = segments
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.modifier_apply(modifier=mod.name)
    normal = obj.modifiers.new("Weighted normals", "WEIGHTED_NORMAL")
    bpy.ops.object.modifier_apply(modifier=normal.name)


def box(name, center, size, mat, edge=.035):
    bpy.ops.mesh.primitive_cube_add(size=1, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    created.append(obj)
    if edge:
        bevel(obj, edge)
    return obj


def sphere(name, center, scale, mat, segments=12, rings=7):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=center)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(mat)
    for poly in obj.data.polygons:
        poly.use_smooth = True
    created.append(obj)
    return obj


def curve_tube(name, points, radius, mat):
    curve = bpy.data.curves.new(name + " curve", "CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for point, co in zip(spline.bezier_points, points):
        point.co = co
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(obj)
    obj.data.materials.append(mat)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.convert(target="MESH")
    result = bpy.context.object
    created.append(result)
    return result


def cylinder_between(name, a, b, radius, mat, vertices=12):
    axis = Vector(b) - Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius,
                                        depth=axis.length, location=(Vector(a) + Vector(b)) / 2)
    obj = bpy.context.object
    obj.name = name
    obj.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
    obj.data.materials.append(mat)
    created.append(obj)
    return obj


def make_rock(name, origin, width, height, variant):
    start = len(created)
    # Large facets rather than noisy surface details survive a mobile camera.
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=origin)
    obj = bpy.context.object
    obj.name = name + " main boulder"
    for vertex in obj.data.vertices:
        p = vertex.co
        pulse = 1 + .14 * math.sin(p.x * 8 + variant * 1.8) + .06 * math.cos(p.y * 11)
        p.x *= width * .50 * pulse
        p.y *= width * .37 * (1 + .09 * math.sin(p.z * 9 + variant))
        p.z *= height * .55 * (1 + .06 * math.cos(p.x * 13))
        p.z += height * .49
        if p.z < 0:
            p.z = 0
    obj.data.materials.append(stone[variant % 3])
    created.append(obj)
    bevel(obj, .012, 1)
    # One slab/fracture creates a recognisable natural silhouette.
    if variant > 0:
        pebble = sphere(name + " attached fragment",
                        (origin[0] + width * .31, origin[1] - .04, height * .23),
                        (width * .26, width * .22, height * .23), stone[(variant + 1) % 4], 10, 5)
        pebble.rotation_euler.y = .19 * variant
        pebble.location.z += .08 * variant
    if variant == 2:
        curve_tube(name + " broad fissure",
                   [(origin[0] - .30, origin[1] - width * .35, height * .56),
                    (origin[0] - .13, origin[1] - width * .39, height * .43),
                    (origin[0] + .04, origin[1] - width * .37, height * .37)],
                   .009, stone_crack)
    groups[name] = (created[start:], origin[0])


make_rock("RockSmall_v02", (-7.0, 0, 0), .90, .55, 0)
make_rock("RockMedium_v02", (-5.4, 0, 0), 1.35, .82, 1)
make_rock("RockLarge_v02", (-3.2, 0, 0), 1.90, 1.18, 2)


def palm():
    start = len(created)
    ox = .1
    trunk_levels = 11
    rings = []
    sides = 12
    for level in range(trunk_levels + 1):
        t = level / trunk_levels
        z = 3.24 * t
        cx = ox + .32 * t * t
        cy = .04 * math.sin(t * math.pi)
        radius = .25 * (1 - .34 * t) + .018 * math.sin(level * 2.7)
        for side in range(sides):
            a = math.tau * side / sides + .08 * level
            rings.append((cx + radius * math.cos(a), cy + radius * math.sin(a), z))
    faces = []
    for level in range(trunk_levels):
        for side in range(sides):
            a = level * sides + side
            b = level * sides + (side + 1) % sides
            faces.append((a, b, b + sides, a + sides))
    faces.extend([tuple(reversed(range(sides))),
                  tuple(trunk_levels * sides + i for i in range(sides))])
    mesh("Palm curved tapered trunk", rings, faces, bark[0])
    # Shallow rings follow the trunk curvature, avoiding spiky surface clutter.
    for level in range(2, 10, 2):
        t = level / trunk_levels
        z = 3.24 * t
        cx = ox + .32 * t * t
        radius = .25 * (1 - .34 * t) + .012
        points = []
        for j in range(13):
            angle = j * math.tau / 12
            points.append((cx + radius * math.cos(angle),
                           radius * math.sin(angle), z + .025 * math.sin(angle * 3 + level)))
        curve_tube("Palm bark growth ring", points, .013, bark[1])
    crown = Vector((ox + .32, 0, 3.26))
    for i in range(11):
        angle = math.tau * i / 11
        direction = Vector((math.cos(angle), math.sin(angle), 0))
        perp = Vector((-direction.y, direction.x, 0))
        length = 1.55 + .15 * math.sin(i * 2.3)
        spine = []
        ribbon = []
        for step in range(10):
            t = step / 9
            p = crown + direction * (length * t) + Vector((0, 0, .30 * math.sin(math.pi * t) - .85 * t * t))
            spine.append(p)
            half_width = .38 * max(0, math.sin(math.pi * t)) ** .75 + .012
            ribbon.extend([tuple(p - perp * half_width + Vector((0, 0, -.10 * half_width))),
                           tuple(p),
                           tuple(p + perp * half_width + Vector((0, 0, -.10 * half_width)))])
        faces = []
        for step in range(9):
            j = step * 3
            faces.extend([(j, j + 3, j + 4, j + 1),
                          (j + 1, j + 4, j + 5, j + 2)])
        frond = mesh("Broad curved palm frond", ribbon, faces, leaf[1 if i % 3 else 0])
        for polygon in frond.data.polygons:
            polygon.use_smooth = True
        curve_tube("Palm frond central rib", spine, .022, leaf[2])
    for j in range(3):
        a = (j / 3) * math.tau
        sphere("Palm fruit", crown + Vector((.16 * math.cos(a), .16 * math.sin(a), -.12)),
               (.105, .105, .12), bark[2], 12, 6)
    groups["PalmTree_v02"] = (created[start:], 0)


palm()


def signpost():
    start = len(created)
    x = 3.95
    cylinder_between("Sign timber post", (x, 0, .08), (x + .07, 0, 1.75),
                     .105, bark[0], 10)
    cylinder_between("Sign post footing", (x, 0, 0), (x, 0, .17), .19, stone[2], 10)
    # Single arrow-shaped plank gives an obvious direction at gameplay scale.
    front = -.14
    outline = [(-.64, .0), (.34, .0), (.66, .22), (.34, .44), (-.64, .44)]
    verts = [(x + dx, front, 1.20 + dz) for dx, dz in outline]
    verts += [(x + dx, front + .14, 1.20 + dz) for dx, dz in outline]
    faces = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)]
    faces += [(i, (i + 1) % 5, (i + 1) % 5 + 5, i + 5) for i in range(5)]
    board = mesh("Carved wood direction arrow", verts, faces, bark[2])
    bevel(board, .026, 2)
    # Raised compass sun motif in place of unreadable tiny text.
    sphere("Sun symbol", (x - .15, front - .02, 1.42), (.11, .023, .11), gold, 16, 8)
    for i in range(8):
        a = math.tau * i / 8
        curve_tube("Sun direction ray",
                   [(x - .15 + .15 * math.cos(a), front - .025, 1.42 + .15 * math.sin(a)),
                    (x - .15 + .20 * math.cos(a), front - .025, 1.42 + .20 * math.sin(a))],
                   .009, gold)
    for dx in (-.45, .23):
        sphere("Wood peg", (x + dx, front - .025, 1.42), (.031, .015, .031),
               stone[1], 10, 5)
    groups["Signpost_v02"] = (created[start:], x)


signpost()


def backpack():
    start = len(created)
    x = 6.55
    body = box("Worn canvas backpack body", (x, 0, .49), (.82, .42, .90), cloth, .13)
    # Bulky flap is a draped layer over the front, with a clear clasp.
    verts = [(x - .42, -.23, .91), (x + .42, -.23, .91),
             (x + .39, -.27, .68), (x + .29, -.30, .61),
             (x, -.32, .59), (x - .29, -.30, .61), (x - .39, -.27, .68)]
    flap = mesh("Draped pack flap", verts, [(0, 1, 2, 3, 4, 5, 6)], cloth)
    solid = flap.modifiers.new("Flap thickness", "SOLIDIFY")
    solid.thickness = .045
    bpy.context.view_layer.objects.active = flap
    bpy.ops.object.modifier_apply(modifier=solid.name)
    box("Front pocket", (x, -.267, .35), (.51, .10, .28), cloth_dark, .05)
    box("Front pocket lid", (x, -.335, .48), (.55, .07, .085), cloth, .025)
    for side in (-1, 1):
        sx = x + side * .25
        curve_tube("Shoulder strap", [(sx, .23, .83), (sx + side * .05, .38, .60),
                                      (sx + side * .03, .41, .22), (sx, .22, .15)],
                   .055, leather)
        box("Side pocket", (x + side * .43, .0, .35), (.18, .31, .33), cloth, .045)
    box("Gold flap clasp", (x, -.35, .65), (.115, .05, .095), gold, .023)
    curve_tube("Carry handle", [(x - .16, .06, .93), (x, .09, 1.09), (x + .16, .06, .93)],
               .045, leather)
    # Rolled sleeping mat gives the pack a memorable side silhouette.
    cylinder_between("Rolled travel mat", (x - .52, .02, .75),
                     (x - .52, .02, 1.12), .145, stone[0], 12)
    for z in (.83, 1.03):
        cylinder_between("Mat leather tie", (x - .52, .02, z - .025),
                         (x - .52, .02, z + .025), .149, leather, 12)
    for obj in created[start:]:
        obj.location.z -= .04
    groups["Backpack_v02"] = (created[start:], x)


backpack()


def export_group(name, objects, xoffset):
    # Duplicate and combine only the FBX copy by material. The .blend source
    # keeps individual editable pieces, while Unity gets fewer mesh renderers.
    copies_by_material = {}
    for obj in objects:
        if obj.type != "MESH":
            continue
        copy = obj.copy()
        copy.data = obj.data.copy()
        bpy.context.collection.objects.link(copy)
        copy.location.x -= xoffset
        mat = copy.data.materials[0]
        copies_by_material.setdefault(mat.name, []).append(copy)
    export_objects = []
    for mat_name, copies in copies_by_material.items():
        bpy.ops.object.select_all(action="DESELECT")
        for obj in copies:
            obj.select_set(True)
        bpy.context.view_layer.objects.active = copies[0]
        if len(copies) > 1:
            bpy.ops.object.join()
        joined = bpy.context.object
        joined.name = name + " " + mat_name
        export_objects.append(joined)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in export_objects:
        obj.select_set(True)
    bpy.context.view_layer.objects.active = export_objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, name + ".fbx"),
                             use_selection=True, object_types={"MESH"},
                             axis_forward="-Z", axis_up="Y", add_leaf_bones=False)
    for obj in export_objects:
        bpy.data.objects.remove(obj, do_unlink=True)
    tris = 0
    for obj in objects:
        obj.data.calc_loop_triangles()
        tris += len(obj.data.loop_triangles)
    print("PROP_EXPORT", name, "parts", len(objects), "triangles", tris,
          "renderers", len(copies_by_material))


for prop_name, (prop_objects, base_x) in groups.items():
    export_group(prop_name, prop_objects, base_x)


# Scene overview: warm daylight like the illustrated desert/grass transition.
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.025))
preview_floor = bpy.context.object
preview_floor.name = "PREVIEW_ONLY sand floor"
preview_floor.data.materials.append(material("Preview sand", "F4D799"))
bpy.ops.object.light_add(type="AREA", location=(-5, -6, 10))
light_obj = bpy.context.object
light_obj.name = "PREVIEW_ONLY daylight"
light_obj.data.energy = 1400
light_obj.data.shape = "DISK"
light_obj.data.size = 8
bpy.ops.object.light_add(type="AREA", location=(5, 3, 8))
fill_light = bpy.context.object
fill_light.name = "PREVIEW_ONLY sky fill"
fill_light.data.energy = 700
fill_light.data.shape = "DISK"
fill_light.data.size = 9
bpy.ops.object.camera_add(location=(10, -18, 10))
camera = bpy.context.object
camera.name = "PREVIEW_ONLY isometric camera"
camera.rotation_euler = (Vector((0, 0, 1.55)) - camera.location).to_track_quat("-Z", "Y").to_euler()
camera.data.type = "ORTHO"
camera.data.ortho_scale = 17.8
scene = bpy.context.scene
scene.camera = camera
scene.world.use_nodes = True
world_bg = scene.world.node_tree.nodes.get("Background")
world_bg.inputs["Color"].default_value = (.55, .68, .85, 1)
world_bg.inputs["Strength"].default_value = .65
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.render.resolution_x = 1800
scene.render.resolution_y = 900
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.filepath = os.path.join(OUT, "DesertProps_Overview_v02.png")
scene.view_settings.view_transform = "AgX"
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "DesertProps_Source_v02.blend"))
bpy.ops.render.render(write_still=True)
scene.render.resolution_x = 900
scene.render.resolution_y = 900
for name, focus_x, focus_z, scale in (
        ("PalmTree_v02", .2, 1.75, 5.8),
        ("Signpost_v02", 3.95, .90, 2.8),
        ("Backpack_v02", 6.55, .54, 2.5),
        ("Rocks_v02", -5.0, .45, 5.7)):
    camera.location = (focus_x + scale * .55, -scale * .85, focus_z + scale * .42)
    camera.rotation_euler = (Vector((focus_x, 0, focus_z)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.ortho_scale = scale
    scene.render.filepath = os.path.join(OUT, name + "_Preview.png")
    bpy.ops.render.render(write_still=True)
print("DESERT_PROPS_V02_DONE")
