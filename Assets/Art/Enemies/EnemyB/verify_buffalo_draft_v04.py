import bpy, os
folder=os.path.join(os.path.dirname(os.path.abspath(__file__)),"ModelDraft_v04")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=os.path.join(folder,"Buffalo_EnemyB_Draft_v04.fbx"))
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
for obj in meshes: obj.data.calc_loop_triangles()
tri=sum(len(o.data.loop_triangles) for o in meshes)
names=sorted({m.name for o in meshes for m in o.data.materials if m})
report="reimport_meshes=%d\nreimport_triangles=%d\nmaterials=%s\narmatures=%d\n"%(len(meshes),tri,", ".join(names),sum(o.type=="ARMATURE" for o in bpy.context.scene.objects))
with open(os.path.join(folder,"fbx_validation.txt"),"w",encoding="utf8") as f:f.write(report)
print(report)

