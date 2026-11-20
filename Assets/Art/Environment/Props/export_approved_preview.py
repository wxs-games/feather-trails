import bpy, os
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props'
exec(compile(open(os.path.join(root,'create_props_refined2_preview.py'),encoding='utf-8').read(),'props','exec'))
for name,objs,base in [('grass',[grass],(2,-6,0)),('flower',[flower,bpy.data.objects['Flower_Leaves_Improved_Preview']],(3,-6,0)),('rock',[rock],(4,-6,0))]:
 bpy.ops.object.select_all(action='DESELECT')
 for ob in objs:
  for v in ob.data.vertices: v.co-=Vector(base)
  ob.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 path=os.path.join(root,'env_ch01_'+name+'_approved_preview.fbx')
 bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True)
 print('EXPORTED',name,os.path.getsize(path))
