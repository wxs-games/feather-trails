import bpy, json, sys, os

argv = sys.argv
out_path = argv[argv.index("--") + 1] if "--" in argv else None
fbx = argv[argv.index("--fbx") + 1] if "--fbx" in argv else None

# clean scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for block in (bpy.data.meshes, bpy.data.armatures, bpy.data.actions):
    for b in list(block):
        if b.users == 0:
            block.remove(b)

bpy.ops.import_scene.fbx(filepath=fbx, automatic_bone_orientation=True, ignore_leaf_bones=False)

res = {"fbx": fbx, "objects": [], "actions": [], "images": []}
for o in bpy.context.scene.objects:
    rec = {"name": o.name, "type": o.type,
           "parent": o.parent.name if o.parent else None,
           "loc": [round(v, 4) for v in o.location],
           "rot": [round(v, 4) for v in o.rotation_euler],
           "scale": [round(v, 4) for v in o.scale],
           "dims": [round(v, 4) for v in o.dimensions],
           "mods": [(m.name, m.type) for m in o.modifiers]}
    if o.type == 'MESH':
        me = o.data
        me.calc_loop_triangles()
        rec["data"] = me.name
        rec["verts"] = len(me.vertices)
        rec["polys"] = len(me.polygons)
        rec["tris"] = len(me.loop_triangles)
        rec["uv_layers"] = [u.name for u in me.uv_layers]
        rec["materials"] = [m.name if m else None for m in me.materials]
        rec["shape_keys"] = [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else []
        rec["vgroups"] = len(o.vertex_groups)
    if o.type == 'ARMATURE':
        rec["bones"] = [b.name for b in o.data.bones]
        rec["bone_count"] = len(o.data.bones)
        rec["roots"] = [b.name for b in o.data.bones if b.parent is None]
    res["objects"].append(rec)

def count_fcurves(a):
    try:
        return len(a.fcurves)
    except Exception:
        pass
    n = 0
    try:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    n += len(bag.fcurves)
    except Exception:
        pass
    return n

for a in bpy.data.actions:
    res["actions"].append({"name": a.name, "range": [round(v, 2) for v in a.frame_range], "fcurves": count_fcurves(a)})

for img in bpy.data.images:
    res["images"].append({"name": img.name, "size": list(img.size), "packed": img.packed_file is not None,
                          "filepath": img.filepath})

text = json.dumps(res, ensure_ascii=False, indent=1)
if out_path:
    open(out_path, "w", encoding="utf-8").write(text)
    print("WROTE " + out_path)
else:
    print(text)
