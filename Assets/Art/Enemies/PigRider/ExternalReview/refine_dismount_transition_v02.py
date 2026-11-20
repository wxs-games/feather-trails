import bpy,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent;out=root/'dismount_transition_v02';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Transition_v02.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_lean_v01/Pig_Dismount_Lean_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];b=r.pose.bones['root'];r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Transition_Trial'
conversion=(r.matrix_world.to_3x3()@b.bone.matrix_local.to_3x3()).inverted()
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
for f in range(1,61):
 s.frame_set(f);amount=.11*smooth((f-19)/4)*smooth((29-f)/5);b.location+=conversion@Vector((0,0,amount));b.keyframe_insert(data_path='location',frame=f,group=b.name)
def worldmesh(obj):
 o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());d=o.to_mesh();v=[o.matrix_world@x.co for x in d.vertices];p=[list(x.vertices) for x in d.polygons];o.to_mesh_clear();return v,p
vehicles=[o for o in bpy.data.collections['Scooter_Fit_Test'].objects if o.type=='MESH' and not o.hide_render];trees=[BVHTree.FromPolygons(*worldmesh(o)) for o in vehicles];counts={}
for f in range(21,51):
 s.frame_set(f);bpy.context.view_layer.update();v,p=worldmesh(m);tree=BVHTree.FromPolygons(v,p);counts[f]=sum(len(tree.overlap(t)) for t in trees)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest));(out/'vehicle_overlap_check.json').write_text(json.dumps({'frames':counts,'scope':'Surface intersections, sampled every integer frame 21–50; initial seated/takeoff contact excluded.'},indent=2));print('OVERLAPS',json.dumps(counts),flush=True)

