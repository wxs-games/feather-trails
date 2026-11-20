import bpy,os
base=os.path.dirname(os.path.abspath(__file__));out=os.path.join(base,"UserBlenderJumpPreview_v01")
src=os.path.join(out,"UserBlender_Snapshot_v01.blend");target=os.path.join(out,"UserBuffalo_StaticReference_v01.fbx")
if os.path.exists(target):raise RuntimeError("Reference exists")
bpy.ops.wm.open_mainfile(filepath=src,load_ui=False)
meshes=[o for o in bpy.context.scene.objects if o.type=="MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:o.select_set(True)
bpy.context.view_layer.objects.active=meshes[0]
bpy.ops.export_scene.fbx(filepath=target,use_selection=True,object_types={"MESH"},axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_ALL",bake_anim=False)
print("STATIC REFERENCE",target,"meshes",len(meshes))
