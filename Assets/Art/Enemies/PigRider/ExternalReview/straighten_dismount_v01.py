import bpy,json
from pathlib import Path
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parent;out=root/'dismount_straight_v01';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Straight_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_path_v01/Pig_Dismount_Path_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Straight_Trial'
for frame in range(1,61):
 s.frame_set(frame);t=max(0,min(1,(frame-26)/25));t=t*t*(3-2*t)
 for name in ('spine','head'):
  b=r.pose.bones[name];b.rotation_mode='QUATERNION';b.rotation_quaternion=b.rotation_quaternion.slerp(Quaternion(),t);b.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=name)
def minheight():
 bpy.context.view_layer.update();o=m.evaluated_get(bpy.context.evaluated_depsgraph_get());d=o.to_mesh();value=min((o.matrix_world@v.co).z for v in d.vertices);o.to_mesh_clear();return value
s.frame_set(60);z=minheight();b=r.pose.bones['root'];delta=(r.matrix_world.to_3x3()@b.bone.matrix_local.to_3x3()).inverted()@Vector((0,0,-z))
for frame in range(1,61):
 s.frame_set(frame);t=max(0,min(1,(frame-35)/16));t=t*t*(3-2*t);b.location+=delta*t;b.keyframe_insert(data_path='location',frame=frame,group=b.name)
s.frame_set(60);landing=minheight();cam=s.camera;cam.location=(0,-7,2.5);target=Vector((.4,.95,1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=3;s.render.resolution_x=s.render.resolution_y=640;s.cycles.samples=16;s.render.filepath=str(out/'landing_side.png');bpy.ops.render.render(write_still=True)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));(out/'landing_check.json').write_text(json.dumps({'whole_mesh_min_z':landing,'limit':'Sampled whole-mesh minimum; individual foot contact and full animation require verification.'},indent=2));print('LANDING_MIN',landing,flush=True)
