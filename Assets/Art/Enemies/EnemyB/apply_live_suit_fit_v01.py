import bpy,bmesh,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
expected=os.path.normcase(os.path.normpath(r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v05/Buffalo_DirectGame_v05.blend"))
if os.path.normcase(os.path.normpath(bpy.data.filepath))!=expected:raise RuntimeError("Blender currently has a different file; no changes made")
if bpy.context.mode!="OBJECT":raise RuntimeError("Blender is not in object mode; no changes made")
body=bpy.data.objects.get("Jacket")
if body is None or body.type!="MESH":raise RuntimeError("Jacket not found; no changes made")
offsets={"Jacket front panel":.007,"Shirt front":.014,"Suit lapel":.025,"Pocket flap":.027,"Shirt collar":.036}
parts=[]
for obj in bpy.context.scene.objects:
    base_name=obj.name.rsplit(".",1)[0] if obj.name.rsplit(".",1)[-1].isdigit() else obj.name
    if base_name in offsets:
        if obj.type!="MESH" or len(obj.data.vertices)>12:raise RuntimeError("Unexpected or edited clothing geometry: "+obj.name)
        parts.append((obj,base_name))
if len(parts)!=9:raise RuntimeError("Expected 9 garment panels, got "+str(len(parts)))
backup=r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v08/BlenderSessionBeforeSuitFit.blend"
if os.path.exists(backup):raise RuntimeError("Backup path already exists; no changes made")
bpy.ops.wm.save_as_mainfile(filepath=backup,copy=True)
bvh=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
for obj,base_name in parts:
    bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True);bm.to_mesh(obj.data);bm.free();obj.data.update()
    for v in obj.data.vertices:
        hit,normal,index,distance=bvh.ray_cast(Vector((v.co.x,-3,v.co.z)),Vector((0,1,0)),6)
        if hit is None:hit,normal,index,distance=bvh.find_nearest(Vector((v.co.x,-.4,v.co.z)))
        if hit is None:raise RuntimeError("No jacket surface for "+obj.name)
        v.co.y=hit.y-offsets[base_name]
    for modifier in obj.modifiers:
        if modifier.type=="SOLIDIFY":modifier.thickness=.004
        if modifier.type=="BEVEL":modifier.width=.003
    for polygon in obj.data.polygons:polygon.use_smooth=True
    obj.data.update()
for obj in bpy.context.scene.objects:
    if obj.name.startswith("Shirt button") or obj.name.startswith("Coat button"):
        hit,normal,index,distance=bvh.ray_cast(Vector((obj.location.x,-3,obj.location.z)),Vector((0,1,0)),6)
        if hit is None:raise RuntimeError("No jacket surface for "+obj.name)
        obj.location.y=hit.y-(.024 if obj.name.startswith("Shirt") else .021)
for window in bpy.context.window_manager.windows:
    for area in window.screen.areas:
        if area.type=="VIEW_3D":area.tag_redraw()
print("Applied suit fitting to",len(parts),"panels; recovery copy:",backup,"current file:",bpy.data.filepath,"dirty:",bpy.data.is_dirty)
