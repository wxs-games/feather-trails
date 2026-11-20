import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent;out=root/'dismount_path_v01';out.mkdir(exist_ok=True);dest=out/'Pig_Dismount_Path_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_arms_v02/Pig_Dismount_Arms_v02.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];m=bpy.data.objects['Pig_TestMesh'];b=r.pose.bones['root']
def worldmesh(obj):
 o=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());d=o.to_mesh();v=[o.matrix_world@x.co for x in d.vertices];p=[list(x.vertices) for x in d.polygons];o.to_mesh_clear();return v,p
vehicles=[o for o in bpy.data.collections['Scooter_Fit_Test'].objects if o.type=='MESH' and not o.hide_render]
trees=[(o.name,BVHTree.FromPolygons(*worldmesh(o))) for o in vehicles];samples={}
for f in (22,25,30,35,40,45):
 s.frame_set(f);bpy.context.view_layer.update();samples[f]=worldmesh(m)
def envelope(f):
 t=max(0,min(1,(f-15)/35));return math.sin(math.pi*t)
scores=[]
for h in (.0,.4,.7,1.0):
 for lateral in (.0,.3,.6):
  total=0;details={}
  for f,(verts,polys) in samples.items():
   e=envelope(f);offset=Vector((0,lateral*e,h*e));tree=BVHTree.FromPolygons([v+offset for v in verts],polys)
   hits={n:len(tree.overlap(t)) for n,t in trees};details[f]=sum(hits.values());total+=details[f]
  scores.append({'height':h,'lateral':lateral,'crossings':total,'frames':details})
scores.sort(key=lambda x:(x['crossings'],x['height']+x['lateral']));best=scores[0]
r.animation_data.action=r.animation_data.action.copy();r.animation_data.action.name='Dismount_Path_Trial'
conversion=(r.matrix_world.to_3x3()@b.bone.matrix_local.to_3x3()).inverted()
for f in range(1,61):
 s.frame_set(f);e=envelope(f);b.location+=conversion@Vector((0,best['lateral']*e,best['height']*e));b.keyframe_insert(data_path='location',frame=f,group=b.name)
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'path_validation.json').write_text(json.dumps({'best':best,'baseline':next(x for x in scores if x['height']==0 and x['lateral']==0),'limitations':'Surface overlap counts sampled at six frames; includes intentional sitting contact; top-down appearance still requires visual verification.'},indent=2))
print('PATH',json.dumps({'best':best,'baseline':next(x for x in scores if x['height']==0 and x['lateral']==0)}),flush=True)
