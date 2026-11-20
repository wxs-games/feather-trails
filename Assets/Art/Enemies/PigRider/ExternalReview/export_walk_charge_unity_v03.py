import bpy,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root.parent/'UnityWalkChargePreview_v01';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'walk_charge_trial_v02/Pig_Walk_Charge_Trial_v02.blend'))
r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];s=bpy.context.scene
with bpy.data.libraries.load(str(root/'dismount_early_arms_v01/Pig_Dismount_Early_Arms_v01.blend'),link=False) as (source,target):
 target.actions=['Dismount_Early_Arms_Trial']
with bpy.data.libraries.load(str(root/'equip_pin_trial_v02/Pig_Equip_Pin_Trial_v02.blend'),link=False) as (source,target):
 target.actions=['Equip_RollingPin_Trial']
allowed={'Ride_Grip_Hold','Dismount_Early_Arms_Trial','Equip_RollingPin_Trial','Walk_InPlace_Trial','Charge_Attack_Trial'}
for a in list(bpy.data.actions):
 if a.name not in allowed:bpy.data.actions.remove(a)
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=r;r.animation_data.action=bpy.data.actions['Ride_Grip_Hold'];s.frame_set(1)
bpy.ops.export_scene.fbx(filepath=str(out/'Pig_Walk_Charge.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,axis_forward='-Z',axis_up='Y',path_mode='STRIP')
library=str(root.parent/'PigRider_models_draft_v02.blend')
with bpy.data.libraries.load(library,link=False) as (source,target):target.collections=['RollingPin']
col=target.collections[0];s.collection.children.link(col);bpy.ops.object.select_all(action='DESELECT')
items=[o for o in col.objects if o.type=='MESH']
for o in items:
 o.location=(o.location-Vector((2.29,0,.36)))*.55;o.scale*=.55;o.select_set(True)
bpy.context.view_layer.objects.active=items[0];bpy.context.view_layer.update()
bpy.ops.export_scene.fbx(filepath=str(out/'RollingPin_Separate.fbx'),use_selection=True,object_types={'MESH'},bake_anim=False,axis_forward='-Z',axis_up='Y',path_mode='STRIP')
(out/'export_info.json').write_text(json.dumps({'clips':sorted(allowed),'weapon_mesh_parts':len(items),'weapon_scale':.55,'pig_triangles':sum(len(p.vertices)-2 for p in m.data.polygons),'limitations':['Trial animations and preview only; gameplay AI, player tracking and damage not yet implemented.']},indent=2))
print('EXPORTED',out,flush=True)


