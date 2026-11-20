import bpy,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root/'dismount_landing_v01';out.mkdir(exist_ok=True)
dest=out/'Pig_Dismount_Landing_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_trial_v01/Pig_Dismount_Trial_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];b=r.pose.bones['root']
original=r.animation_data.action;r.animation_data.action=original.copy();r.animation_data.action.name='Dismount_Landing_Trial'
s.frame_set(59);bpy.context.view_layer.update();o=m.evaluated_get(bpy.context.evaluated_depsgraph_get());data=o.to_mesh();minimum=min((o.matrix_world@v.co).z for v in data.vertices);o.to_mesh_clear()
delta=(r.matrix_world.to_3x3()@b.bone.matrix_local.to_3x3()).inverted()@Vector((0,0,-minimum))
for f in range(1,60):
 s.frame_set(f);t=max(0,min(1,(f-25)/25));t=t*t*(3-2*t);b.location+=delta*t;b.keyframe_insert(data_path='location',frame=f,group=b.name)
report={}
for f in (1,20,35,50,59):
 s.frame_set(f);bpy.context.view_layer.update();o=m.evaluated_get(bpy.context.evaluated_depsgraph_get());data=o.to_mesh();report[f]=min((o.matrix_world@v.co).z for v in data.vertices);o.to_mesh_clear()
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'landing_check.json').write_text(json.dumps({'ground_z':0,'sampled_mesh_min_z':report,'warning':'Whole-mesh minimum, not per-foot contact or collision test.'},indent=2))
print('LANDING',json.dumps(report),flush=True)
