import bpy, os, math
from mathutils import Vector, Matrix, kdtree
folder=os.path.dirname(os.path.abspath(__file__))
source=os.path.join(os.path.dirname(folder),'TripoTextureReview_v01','Tripo_Material_Review_Packed.blend')
scene=bpy.context.scene; scene.frame_set(1)
rig=bpy.data.objects.get('BuffaloJump_Trial_Rig')
if not rig: raise RuntimeError('Existing animation rig missing')
old=[o for o in scene.objects if o.type=='MESH' and o.parent==rig]
if not old: raise RuntimeError('Reference rigged meshes missing')
for obj in old:
 for mod in obj.modifiers:
  if mod.type=='ARMATURE':mod.show_viewport=False
points=[]
for obj in old:
 for v in obj.data.vertices:
  weights=[(obj.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>0 and obj.vertex_groups[g.group].name in rig.data.bones]
  if weights:points.append((obj.matrix_world@v.co,weights))
kd=kdtree.KDTree(len(points))
for i,(p,_) in enumerate(points):kd.insert(p,i)
kd.balance()
with bpy.data.libraries.load(source,link=False) as (data_from,data_to):data_to.objects=[n for n in data_from.objects if n.startswith('tripo_node_')]
if len(data_to.objects)!=1 or data_to.objects[0] is None:raise RuntimeError('Expected one new mesh')
model=data_to.objects[0];scene.collection.objects.link(model);model.name='Tripo_Buffalo_RigTrial'
model.rotation_euler=(0,0,-math.pi/2)
bpy.context.view_layer.update()
bounds=[model.matrix_world@Vector(p) for p in model.bound_box];height=max(p.z for p in bounds)-min(p.z for p in bounds)
if height<=0:raise RuntimeError('Invalid dimensions')
model.scale*=3.34/height;bpy.context.view_layer.update()
bounds=[model.matrix_world@Vector(p) for p in model.bound_box];model.location.z-=min(p.z for p in bounds)
bpy.ops.object.select_all(action='DESELECT');model.select_set(True);bpy.context.view_layer.objects.active=model;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
groups={b.name:model.vertex_groups.new(name=b.name) for b in rig.data.bones}
for vertex in model.data.vertices:
 nearest=kd.find_n(model.matrix_world@vertex.co,4); totals={}; total=0
 for _,index,distance in nearest:
  influence=1/max(.015,distance)**2;total+=influence
  for name,weight in points[index][1]:totals[name]=totals.get(name,0)+influence*weight
 for name,value in totals.items():
  if value/total>.001:groups[name].add([vertex.index],value/total,'REPLACE')
model.parent=rig;mod=model.modifiers.new('Existing skeleton','ARMATURE');mod.object=rig
for obj in old:obj.hide_render=True;obj.hide_set(True)
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:
  try:im.pack()
  except RuntimeError:pass
cam=scene.camera;cam.location=(4,-7.5,4);cam.rotation_euler=(Vector((0,0,1.55))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=4.7
scene.render.resolution_x=scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_Buffalo_RigTrial_v01.blend'))
for frame in (1,19,30,41):
 scene.frame_set(frame);scene.render.filepath=os.path.join(folder,'frame_%02d.png'%frame);bpy.ops.render.render(write_still=True)
print('RIG_TRIAL',len(model.data.vertices),'vertices',len(points),'reference vertices','actions',len(bpy.data.actions))
