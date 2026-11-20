import bpy, os
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props'
s=open(os.path.join(root,'create_props_refined2_preview.py'),encoding='utf-8').read()
s=s.replace('for t in (0,.16,.32,.48,.64,.80,1):','for t in (0,.25,.50,.75,1):').replace('for j in range(6):\n   for k in range(2):','for j in range(4):\n   for k in range(2):').replace('int(j*len(mats)/6)','int(j*len(mats)/4)').replace('segments=16,rings=8','segments=8,rings=4')
exec(compile(s,'props_lowpoly','exec'))
for name,objs,base in [('grass',[grass],(2,-6,0)),('flower',[flower,bpy.data.objects['Flower_Leaves_Improved_Preview']],(3,-6,0))]:
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objs:
  for v in ob.data.vertices:v.co-=Vector(base)
  ob.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 path=os.path.join(root,'env_ch01_'+name+'_lowpoly_v2.fbx');bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True)
 print('EXPORTED',name,[(o.name,len(o.data.polygons)) for o in objs],os.path.getsize(path))
