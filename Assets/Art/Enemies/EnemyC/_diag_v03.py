import bpy, json, sys, bmesh, os

argv = sys.argv
out_path = argv[argv.index("--") + 1] if "--" in argv else None

res = {"file": bpy.data.filepath, "images": [], "materials": [], "objects": [], "actions": [],
       "armatures": [], "custom_props_scene": {}}

for img in bpy.data.images:
    res["images"].append({
        "name": img.name, "size": list(img.size), "filepath": img.filepath,
        "packed": img.packed_file is not None,
        "exists_on_disk": os.path.exists(bpy.path.abspath(img.filepath)) if img.filepath else False,
        "colorspace": img.colorspace_settings.name,
    })

for m in bpy.data.materials:
    rec = {"name": m.name, "use_nodes": m.use_nodes, "nodes": []}
    if m.use_nodes:
        for n in m.node_tree.nodes:
            info = {"type": n.type, "name": n.name}
            if n.type == 'TEX_IMAGE':
                info["image"] = n.image.name if n.image else None
                info["interp"] = n.interpolation
            if n.type == 'BSDF_PRINCIPLED':
                info["base_color"] = list(n.inputs['Base Color'].default_value)
                info["tex_inputs"] = [l.from_node.type for i in n.inputs for l in i.links]
            rec["nodes"].append(info)
    res["materials"].append(rec)

for o in bpy.data.objects:
    rec = {"name": o.name, "type": o.type, "mods": [(m.name, m.type) for m in o.modifiers],
           "vgroups": len(o.vertex_groups), "parent": o.parent.name if o.parent else None,
           "matrix_world_scale": [round(v, 4) for v in o.matrix_world.to_scale()],
           "location": [round(v, 4) for v in o.location],
           "rotation_euler": [round(v, 4) for v in o.rotation_euler],
           "scale": [round(v, 4) for v in o.scale]}
    if o.type == 'MESH':
        me = o.data
        rec["data"] = me.name
        rec["uv_layers"] = [u.name for u in me.uv_layers]
        rec["materials"] = [m.name if m else None for m in me.materials]
        rec["polys"] = len(me.polygons)
        rec["tris"] = sum(max(0, len(p.vertices) - 2) for p in me.polygons)
        rec["verts"] = len(me.vertices)
        tri = sum(1 for p in me.polygons if len(p.vertices) == 3)
        quad = sum(1 for p in me.polygons if len(p.vertices) == 4)
        ngon = sum(1 for p in me.polygons if len(p.vertices) > 4)
        rec["faces"] = {"tri": tri, "quad": quad, "ngon": ngon}
        rec["shape_keys"] = [k.name for k in me.shape_keys.key_blocks] if me.shape_keys else []
        rec["color_attrs"] = [a.name for a in me.color_attributes]
        # topology health
        bm = bmesh.new(); bm.from_mesh(me)
        nonman_e = sum(1 for e in bm.edges if not e.is_manifold)
        boundary_e = sum(1 for e in bm.edges if e.is_boundary)
        loose_v = sum(1 for v in bm.verts if not v.link_edges)
        loose_e = sum(1 for e in bm.edges if not e.link_faces)
        # shells
        seen = set(); shells = 0
        for f in bm.faces:
            if f.index in seen: continue
            shells += 1; stack = [f]; seen.add(f.index)
            while stack:
                cur = stack.pop()
                for e in cur.edges:
                    for nf in e.link_faces:
                        if nf.index not in seen:
                            seen.add(nf.index); stack.append(nf)
        # degenerate faces
        degen = sum(1 for f in bm.faces if f.calc_area() < 1e-9)
        # uv overlap-ish: count verts with uv out of 0..1
        rec["topology"] = {"nonmanifold_edges": nonman_e, "boundary_edges": boundary_e,
                           "loose_verts": loose_v, "loose_edges": loose_e, "shells": shells,
                           "degenerate_faces": degen}
        # tri area stats
        areas = sorted(f.calc_area() for f in bm.faces)
        if areas:
            rec["face_area"] = {"min": round(areas[0], 8), "median": round(areas[len(areas)//2], 8),
                                "max": round(areas[-1], 8)}
        bm.free()
    if o.type == 'ARMATURE':
        rec["bones"] = [b.name for b in o.data.bones]
        rec["bone_count"] = len(o.data.bones)
        rec["pose_position"] = o.data.pose_position
    res["objects"].append(rec)

def count_fcurves(a):
    n = 0
    try:
        n = len(a.fcurves)
        return n
    except Exception:
        pass
    try:
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    n += len(bag.fcurves)
    except Exception:
        pass
    return n

for a in bpy.data.actions:
    res["actions"].append({"name": a.name, "frame_range": [round(v, 2) for v in a.frame_range],
                           "fcurves": count_fcurves(a),
                           "users": a.users})

sc = bpy.context.scene
res["scene"] = {"render_engine": sc.render.engine, "fps": sc.render.fps,
                "frame_start": sc.frame_start, "frame_end": sc.frame_end,
                "resolution": [sc.render.resolution_x, sc.render.resolution_y],
                "world": sc.world.name if sc.world else None,
                "unit_scale": sc.unit_settings.scale_length}

text = json.dumps(res, ensure_ascii=False, indent=1)
if out_path:
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(text)
    print("WROTE " + out_path)
else:
    print(text)
