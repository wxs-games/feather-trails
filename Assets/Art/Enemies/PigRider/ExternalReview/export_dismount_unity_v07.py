import bpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent;out=root.parent/'UnityDismountPreview_v07';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_early_arms_v01/Pig_Dismount_Early_Arms_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];r.animation_data.action=bpy.data.actions['Dismount_Early_Arms_Trial']
def worldmesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());data=ev.to_mesh();v=[ev.matrix_world@x.co for x in data.vertices];p=[list(x.vertices) for x in data.polygons];ev.to_mesh_clear();return v,p
bikes=[o for o in bpy.data.collections['Scooter_Fit_Test'].objects if o.type=='MESH' and not o.hide_render]
trees=[(o.name,BVHTree.FromPolygons(*worldmesh(o))) for o in bikes];samples={}
for frame in (1,15,25,35,45,50,59):
 s.frame_set(frame);bpy.context.view_layer.update();v,p=worldmesh(m);body=BVHTree.FromPolygons(v,p);cross=[(n,len(body.overlap(t))) for n,t in trees];samples[frame]={n:c for n,c in cross if c}
for a in list(bpy.data.actions):
 if a.name not in {'Ride_Grip_Hold','Dismount_Early_Arms_Trial'}:bpy.data.actions.remove(a)
bpy.ops.object.select_all(action='DESELECT');r.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=r
s.frame_set(1);bpy.ops.export_scene.fbx(filepath=str(out/'Pig_Dismount_Trial.fbx'),use_selection=True,object_types={'ARMATURE','MESH'},add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,axis_forward='-Z',axis_up='Y',path_mode='STRIP')
(out/'vehicle_collision_samples.json').write_text(json.dumps(samples,indent=2))
print('COLLISIONS',json.dumps(samples),flush=True)






