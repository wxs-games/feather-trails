import bpy, os
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Environment\Props'
s=open(os.path.join(root,'create_props_refined2_preview.py'),encoding='utf-8').read().replace('segments=16,rings=8','segments=10,rings=5')
exec(compile(s,'props_optimized','exec'))
objs=[flower,bpy.data.objects['Flower_Leaves_Improved_Preview']]
bpy.ops.object.select_all(action='DESELECT')
for ob in objs:
 for v in ob.data.vertices:v.co-=Vector((3,-6,0))
 ob.select_set(True)
bpy.context.view_layer.objects.active=flower
path=os.path.join(root,'env_ch01_flower_optimized.fbx');bpy.ops.export_scene.fbx(filepath=path,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True)
print('OPTIMIZED',[(o.name,len(o.data.polygons)) for o in objs],os.path.getsize(path))
