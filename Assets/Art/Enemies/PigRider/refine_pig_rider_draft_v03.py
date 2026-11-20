import bpy, math, os
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider'
src=os.path.join(root,'PigRider_models_draft_v02.blend');dst=os.path.join(root,'PigRider_models_draft_v03.blend');img=os.path.join(root,'PigRider_models_draft_v03.png')
if os.path.exists(dst) or os.path.exists(img):raise RuntimeError('v03 output already exists')
bpy.ops.wm.open_mainfile(filepath=src)
scene=bpy.context.scene;pig=bpy.data.collections['Pig'];x=-2.9
# Preserve body and limb positioning; improve head silhouette and facial details.
head=bpy.data.objects.get('Pig_head'); head.scale.x*=1.07;head.scale.z*=1.035
snout=bpy.data.objects.get('Pig_snout');snout.scale.x*=1.08;snout.scale.z*=1.04
for side in (-1,1):
 eye=bpy.data.objects.get('Eye_'+str(side));
 if eye:eye.scale.z*=.84
 brow=bpy.data.objects.get('Expressive_brow_'+str(side));
 if brow:
  a=Vector((x+side*.12,-.435,2.155));b=Vector((x+side*.34,-.379,2.225));brow.location=(a+b)*.5;brow.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();brow.scale.z=(b-a).length/max(brow.dimensions.z,0.001)
# Reduce the raised flower geometry to appear more like fabric printing.
for o in pig.objects:
 if o.name.startswith(('Coat_flower_','Coat_flower_center_')):o.hide_render=True;o.hide_viewport=True
 if o.name.startswith(('v02_flower_','v02_leaf_')):
  o.scale.y*=.32
# More generously filled sleeves and soft body silhouette.
for side in (-1,1):
 sleeve=bpy.data.objects.get('Sleeve_'+str(side))
 if sleeve:sleeve.scale.x*=1.10;sleeve.scale.z*=1.07
# Curler ends distinguish curlers from a floral crown.
def mat(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.75;return m
dark=mat('Curler_inset_v03',(.42,.025,.07));highlight=mat('Curler_highlight_v03',(1,.36,.43))
def sphere(name,loc,scale,material):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,location=loc);o=bpy.context.object;o.name=name;o.scale=scale
 for c in list(o.users_collection):c.objects.unlink(o)
 pig.objects.link(o);o.data.materials.append(material)
 for p in o.data.polygons:p.use_smooth=True
 return o
for i in range(7):
 c=bpy.data.objects.get('Hair_curler_%02d'%i)
 if c:
  sphere('Curler_hole_%02d'%i,(c.location.x,c.location.y-.072,c.location.z),(.037,.011,.037),dark)
# Distinct nostril and cheek accents, constrained to the existing facial palette.
for side in (-1,1):
 cheek=bpy.data.objects.get('Cheek_'+str(side))
 if cheek:cheek.scale.x*=1.15;cheek.scale.z*=1.10
scene.render.filepath=img;scene.cycles.samples=48
bpy.ops.wm.save_as_mainfile(filepath=dst);bpy.ops.render.render(write_still=True)
print('SAVED',dst,img,'pig_objects',len(pig.objects))
