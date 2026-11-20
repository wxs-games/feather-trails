import bpy,os
expected=os.path.normcase(os.path.normpath(r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/DirectGameModel_v05/Buffalo_DirectGame_v05.blend"))
if os.path.normcase(os.path.normpath(bpy.data.filepath))!=expected:raise RuntimeError("Blender file changed; snapshot cancelled")
if bpy.context.mode!="OBJECT":raise RuntimeError("Blender is currently being edited in a non-object mode; snapshot cancelled")
out=r"E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/UserBlenderJumpPreview_v01"
os.makedirs(out,exist_ok=True)
path=os.path.join(out,"UserBlender_Snapshot_v01.blend")
if os.path.exists(path):raise RuntimeError("Snapshot exists")
before=bpy.data.filepath;dirty=bpy.data.is_dirty
bpy.ops.wm.save_as_mainfile(filepath=path,copy=True)
print("snapshot=",path,"current_file_unchanged=",bpy.data.filepath==before,"was_dirty=",dirty,"dirty_now=",bpy.data.is_dirty,"mesh_count=",sum(o.type=="MESH" for o in bpy.context.scene.objects))
