import bpy,os
base=os.path.dirname(os.path.abspath(__file__));root=os.path.join(base,"JumpAnimationTrial_v03")
path=os.path.join(root,"Buffalo_Jump_Trial_Export_v02.fbx")
if os.path.exists(path):raise RuntimeError("FBX already exists")
bpy.ops.wm.open_mainfile(filepath=os.path.join(root,"Buffalo_Jump_Trial_v03.blend"))
rig=bpy.data.objects["BuffaloJump_Trial_Rig"];rig.animation_data.action=bpy.data.actions["Buffalo_Jump_Attack_Trial"]
objects=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.parent==rig]
bpy.ops.object.select_all(action="DESELECT")
for o in objects:o.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.context.scene.frame_set(1)
bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={"ARMATURE","MESH"},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,axis_forward="-Z",axis_up="Y",path_mode="STRIP")
print("EXPORTED",path)
