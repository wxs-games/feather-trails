import bpy, math, os
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider'
source=os.path.join(root,'PigRider_models_draft_v01.blend');dest=os.path.join(root,'PigRider_models_draft_v02.blend');img=os.path.join(root,'PigRider_models_draft_v02.png')
if os.path.exists(dest) or os.path.exists(img):raise RuntimeError('v02 output already exists')
bpy.ops.wm.open_mainfile(filepath=source)
scene=bpy.context.scene; pig=bpy.data.collections['Pig'];scooter=bpy.data.collections['Scooter'];wood=bpy.data.collections['RollingPin']
def material(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=.75;return m
rose=material('Coat_rose_saturated',(.94,.11,.19));rose_light=material('Coat_rose_pink',(1,.41,.39));cream=material('Coat_pattern_cream',(1,.78,.53));green=material('Coat_pattern_leaf',(.10,.30,.035));brown=material('Face_brow',(.07,.025,.025));mouth=material('Mouth_open',(.14,.012,.02));tongue=material('Mouth_tongue',(1,.25,.28));basket=material('Basket_wicker',(.73,.55,.32));metal=material('Scooter_trim',(.25,.25,.24));white=material('Headlight_cream',(1,.83,.42))
def move(o,c):
 for a in list(o.users_collection):a.objects.unlink(o)
 c.objects.link(o);return o
def uv(name,loc,scale,mat,c,seg=16,rings=8):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;move(o,c);o.data.materials.append(mat)
 for poly in o.data.polygons:poly.use_smooth=True
 return o
def cyl(name,loc,radius,depth,mat,c,rotation=(0,0,0),vertices=16):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc,rotation=rotation);o=bpy.context.object;o.name=name;move(o,c);o.data.materials.append(mat)
 for p in o.data.polygons:p.use_smooth=True
 return o
def between(name,a,b,r,mat,c):
 a,b=Vector(a),Vector(b);vec=b-a;o=cyl(name,(a+b)*.5,r,vec.length,mat,c,vertices=12);o.rotation_euler=vec.to_track_quat('Z','Y').to_euler();return o
x=-2.9
# Expressive arched brows and a smiling mouth on the front-facing muzzle.
for side in (-1,1):
 start=(x+side*.16,-.411,2.16);end=(x+side*.33,-.37,2.20);between('Expressive_brow_'+str(side),start,end,.032,brown,pig)
uv('Smile_mouth',(x,-.416,1.69),(.19,.033,.08),mouth,pig,20,10)
uv('Smile_tongue',(x,-.447,1.67),(.095,.01,.025),tongue,pig)
# Large blossoms are arranged on the visible side of the coat.
for j,(dx,z,scale) in enumerate([(-.31,.81,.15),(.02,.79,.19),(.31,.88,.15),(-.28,1.14,.13),(.28,1.17,.13),(.02,.60,.12),(-.44,.99,.105),(.43,1.02,.105)]):
 yy=-.43*math.sqrt(max(.17,1-(dx/.73)**2-((z-1.0)/.86)**2))-.05
 for k in range(7):
  a=2*math.pi*k/7
  o=uv('v02_flower_%02d_petal_%d'%(j,k),(x+dx+math.cos(a)*scale*.48,yy,z+math.sin(a)*scale*.48),(scale*.45,.014,scale*.23),rose_light if k%2 else rose,pig,12,6);o.rotation_euler[1]=-a
 for k in range(5):
  a=2*math.pi*(k+.5)/5;uv('v02_flower_%02d_inner_%d'%(j,k),(x+dx+math.cos(a)*scale*.22,yy-.018,z+math.sin(a)*scale*.22),(scale*.22,.012,scale*.15),cream,pig,10,6)
 uv('v02_flower_center_%02d'%j,(x+dx,yy-.03,z),(scale*.17,.012,scale*.17),basket,pig,10,6)
 for sign in (-1,1):
  o=uv('v02_leaf_%02d_%d'%(j,sign),(x+dx+sign*scale*.86,yy+.012,z-scale*.37),(scale*.37,.012,scale*.13),green,pig,10,6);o.rotation_euler[1]=sign*.5
# Replace the solid basket only in this newly loaded draft with a visibly open basket.
old=bpy.data.objects.get('Basket')
if old:old.hide_render=True;old.hide_viewport=True
for o in list(scooter.objects):
 if o.name.startswith('Basket_slats'):o.hide_render=True;o.hide_viewport=True
for xx in (-1.0,-.62):
 for yy in (-.23,.23):between('Basket_corner',(xx,yy,.72),(xx,yy,1.00),.018,basket,scooter)
for z in (.72,.84,.98):
 for yy in (-.23,.23):between('Basket_rail_x',(-1.0,yy,z),(-.62,yy,z),.014,basket,scooter)
 for xx in (-1.0,-.62):between('Basket_rail_y',(xx,-.23,z),(xx,.23,z),.014,basket,scooter)
for xx in (-.94,-.86,-.78,-.70):
 for yy in (-.23,.23):between('Basket_vertical',(xx,yy,.72),(xx,yy,.98),.012,basket,scooter)
# Readable guard details and side trim.
between('Scooter_front_fork_detail',(-.67,-.13,.32),(-.56,-.13,1.12),.036,metal,scooter)
between('Scooter_side_rail',(-.42,-.21,.51),(.45,-.21,.51),.022,metal,scooter)
uv('Rear_tail_lamp',(.82,0,.72),(.05,.10,.09),rose,scooter)
# Render and save a new version; source is kept intact.
scene.render.filepath=img;scene.cycles.samples=48
bpy.ops.wm.save_as_mainfile(filepath=dest)
bpy.ops.render.render(write_still=True)
for c in (pig,scooter,wood):print('COLLECTION',c.name,'meshes',len([o for o in c.objects if o.type=='MESH' and not o.hide_render]))
print('SAVED',dest,img)
