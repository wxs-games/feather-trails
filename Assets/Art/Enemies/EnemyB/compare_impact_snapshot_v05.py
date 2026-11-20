import bpy,os,hashlib,json
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));out=os.path.join(base,"UserBlenderJumpPreview_v01")
snapshot=os.path.join(out,"UserBlender_Snapshot_v01.blend")
rigged=os.path.join(base,"UserBuffaloImpact_v05","UserBuffalo_Impact_v05.blend")
def inspect(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    result={}
    for o in bpy.context.scene.objects:
        if o.type!="MESH" or o.name.startswith("Preview Ground"):continue
        topology=hashlib.sha256()
        for p in o.data.polygons:topology.update((",".join(str(i) for i in p.vertices)+";").encode())
        position=hashlib.sha256()
        for v in o.data.vertices:position.update(("%.6f,%.6f,%.6f;"%tuple(v.co)).encode())
        result[o.name]={"vertices":len(o.data.vertices),"topology":topology.hexdigest(),"coords":position.hexdigest(),"matrix":[round(x,6) for row in o.matrix_world for x in row],"materials":[m.name if m else "" for m in o.data.materials]}
    return result
a=inspect(snapshot);b=inspect(rigged)
missing=sorted(set(b)-set(a));added=sorted(set(a)-set(b));common=set(a)&set(b)
topology=[n for n in sorted(common) if a[n]["vertices"]!=b[n]["vertices"] or a[n]["topology"]!=b[n]["topology"]]
geometry=[n for n in sorted(common) if a[n]["coords"]!=b[n]["coords"]]
transform=[n for n in sorted(common) if a[n]["matrix"]!=b[n]["matrix"]]
mats=[n for n in sorted(common) if a[n]["materials"]!=b[n]["materials"]]
report={"snapshot_meshes":len(a),"rigged_meshes":len(b),"missing":missing,"added":added,"topology_changed":topology,"coordinates_changed":geometry,"transforms_changed":transform,"materials_changed":mats}
with open(os.path.join(out,"impact_v05_snapshot_comparison.json"),"w",encoding="utf8") as f:json.dump(report,f,ensure_ascii=False,indent=2)
print(json.dumps(report,ensure_ascii=False))


