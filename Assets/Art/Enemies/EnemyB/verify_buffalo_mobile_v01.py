import bpy,bmesh,os
base=os.path.dirname(os.path.abspath(__file__))
paths=[("source",os.path.join(base,"ModelDraft_v04","Buffalo_EnemyB_Draft_v04.fbx")),("mobile",os.path.join(base,"MobileLowPoly_v01","Buffalo_EnemyB_Mobile_v01.fbx"))]
lines=[]
for label,path in paths:
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=path)
    meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"];tri=0;boundary=0;nonmanifold=0
    for o in meshes:
        o.data.calc_loop_triangles();tri+=len(o.data.loop_triangles)
        bm=bmesh.new();bm.from_mesh(o.data)
        boundary+=sum(1 for e in bm.edges if e.is_boundary)
        nonmanifold+=sum(1 for e in bm.edges if not e.is_manifold and not e.is_boundary)
        bm.free()
    mats=sorted({m.name for o in meshes for m in o.data.materials if m})
    lines.append("%s meshes=%d triangles=%d boundary_edges=%d other_nonmanifold_edges=%d materials=%d armatures=%d"%(label,len(meshes),tri,boundary,nonmanifold,len(mats),sum(o.type=="ARMATURE" for o in bpy.context.scene.objects)))
report="\n".join(lines)+"\n";print(report)
with open(os.path.join(base,"MobileLowPoly_v01","fbx_validation.txt"),"w",encoding="utf8") as f:f.write(report)
