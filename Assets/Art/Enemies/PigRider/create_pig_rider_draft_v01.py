import bpy, math, os, random
from mathutils import Vector
random.seed(28)
out=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider'
os.makedirs(out,exist_ok=True)
blend=os.path.join(out,'PigRider_models_draft_v01.blend'); image=os.path.join(out,'PigRider_models_draft_v01.png')
if os.path.exists(blend) or os.path.exists(image): raise RuntimeError('Draft output already exists')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for c in list(bpy.data.collections):
 if c.name != 'Collection' and c.users==0:bpy.data.collections.remove(c)
scene=bpy.context.scene
collections={}
for name in ('Pig','Scooter','RollingPin'):
 c=bpy.data.collections.new(name);scene.collection.children.link(c);collections[name]=c
def mat(name,color,rough=.8):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
 return m
pink=mat('Pig_skin',(.83,.32,.31));lightpink=mat('Snout_light',(.96,.47,.43));red=mat('Coat_red',(.62,.018,.025));cream=mat('Coat_trim',(.94,.83,.69));black=mat('Dark_shoes_and_eyes',(.045,.025,.025));pants=mat('Trousers',(.18,.035,.035));hair=mat('Hair',(.10,.035,.025));curl=mat('Curlers',(.95,.13,.26));petal=mat('Flower_pink',(.95,.23,.34));petal2=mat('Flower_light',(1,.55,.5));yellow=mat('Flower_center',(1,.68,.08));leaf=mat('Pattern_leaf',(.16,.38,.09));ivory=mat('Scooter_cream',(.85,.72,.52));bikepink=mat('Scooter_pink',(.8,.16,.22));seat=mat('Scooter_seat',(.13,.075,.065));metal=mat('Scooter_metal',(.30,.28,.26));wheel=mat('Scooter_wheel',(.035,.035,.04));lamp=mat('Scooter_lamp',(1,.84,.38));wood=mat('Rolling_pin_wood',(.64,.34,.11));woodend=mat('Rolling_pin_handles',(.43,.19,.05))
def move_to(obj,group):
 for c in list(obj.users_collection):c.objects.unlink(obj)
 collections[group].objects.link(obj);return obj
def uv(name,loc,scale,material,group,seg=24,rings=12):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=rings,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;move_to(o,group);o.data.materials.append(material)
 for p in o.data.polygons:p.use_smooth=True
 return o
def cube(name,loc,scale,material,group,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);move_to(o,group);o.data.materials.append(material)
 if bevel>0: m=o.modifiers.new('Soft edges','BEVEL');m.width=bevel;m.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def cylinder(name,loc,radius,depth,material,group,rot=(0,0,0),verts=20):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc,rotation=rot);o=bpy.context.object;o.name=name;move_to(o,group);o.data.materials.append(material)
 for p in o.data.polygons:p.use_smooth=True
 m=o.modifiers.new('Rounded rim','BEVEL');m.width=.025;m.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL');return o
def capsule_between(name,a,b,r,material,group):
 a,b=Vector(a),Vector(b);d=b-a;o=uv(name,(a+b)*.5,(r,r,d.length*.5+r),material,group,16,8);o.rotation_euler=d.to_track_quat('Z','Y').to_euler();return o
# Pig: modular rigid parts for a later rig, centered at x=-2.8, facing camera (-Y).
x=-2.9
a=uv('Pig_body_coat',(x,0,1.00),(.64,.43,.69),red,'Pig')
uv('Pig_head',(x,-.02,1.92),(.55,.43,.49),pink,'Pig')
uv('Pig_snout',(x,-.44,1.83),(.245,.125,.155),lightpink,'Pig')
for s in (-1,1):
 uv('Nostril_'+str(s),(x+s*.09,-.552,1.84),(.039,.021,.055),pants,'Pig',16,8)
 uv('Eye_'+str(s),(x+s*.24,-.399,2.03),(.065,.045,.083),black,'Pig',16,8)
 uv('Eye_glint_'+str(s),(x+s*.226,-.438,2.055),(.018,.012,.021),cream,'Pig',12,6)
 ear=uv('Ear_'+str(s),(x+s*.45,-.01,2.23),(.17,.12,.23),pink,'Pig',16,8);ear.rotation_euler[1]=s*.42
 uv('Cheek_'+str(s),(x+s*.36,-.395,1.83),(.10,.025,.06),lightpink,'Pig',16,8)
 uv('Trouser_'+str(s),(x+s*.25,.02,.39),(.26,.30,.34),pants,'Pig')
 uv('Shoe_'+str(s),(x+s*.25,-.10,.16),(.26,.38,.15),black,'Pig')
 arm=uv('Sleeve_'+str(s),(x+s*.62,-.02,1.18),(.24,.26,.40),red,'Pig');arm.rotation_euler[1]=s*-.40
 uv('Cuff_'+str(s),(x+s*.75,-.08,.90),(.18,.21,.12),cream,'Pig',16,8)
 uv('Hand_'+str(s),(x+s*.77,-.10,.82),(.15,.17,.14),pink,'Pig',16,8)
uv('Coat_collar',(x,-.04,1.46),(.55,.42,.12),cream,'Pig')
uv('Coat_hem',(x,0,.52),(.60,.40,.105),cream,'Pig')
for z in (1.04,1.24):
 cylinder('Frog_button',(x,-.435,z),.039,.21,pants,'Pig',(0,math.pi/2,0),12)
uv('Hair_cap',(x,.0,2.29),(.49,.36,.20),hair,'Pig')
for i in range(7):
 a=math.pi*(.10+.8*i/6);cylinder('Hair_curler_%02d'%i,(x+math.cos(a)*.45,-.22,2.28+math.sin(a)*.16),.095,.13,curl,'Pig',(math.pi/2,0,0),14)
# Raised stylized floral motifs on coat front, avoiding heavy texture assets.
for j,(dx,z,r) in enumerate([(-.33,.80,.11),(-.04,.83,.12),(.32,.79,.10),(-.27,1.17,.085),(.23,1.16,.085),(.04,.62,.075)]):
 yy=-.41*math.sqrt(max(.12,1-(dx/.70)**2-((z-1.0)/.8)**2))-.025
 for k in range(5):
  ang=k*math.tau/5;uv('Coat_flower_%d_%d'%(j,k),(x+dx+math.cos(ang)*r*.45,yy,z+math.sin(ang)*r*.45),(r*.48,.015,r*.31),petal2 if j%2 else petal,'Pig',10,6)
 uv('Coat_flower_center_%d'%j,(x+dx,yy-.016,z),(r*.26,.015,r*.26),yellow,'Pig',10,6)
# Scooter is separate; side-on silhouette with chassis, wheels, handlebar, basket and saddle.
sx=.0
for wx in (-.63,.63):
 cylinder('Scooter_tire',(sx+wx,0,.28),.28,.18,wheel,'Scooter',(math.pi/2,0,0),24)
 for side in (-1,1):cylinder('Scooter_hub',(sx+wx,side*.103,.28),.12,.025,metal,'Scooter',(math.pi/2,0,0),20)
cube('Scooter_deck',(sx,0,.46),(1.36,.40,.16),ivory,'Scooter',.06)
cube('Scooter_floor',(sx+.01,-.01,.56),(.70,.39,.08),seat,'Scooter',.035)
uv('Rear_body',(sx+.52,0,.67),(.39,.25,.27),bikepink,'Scooter')
uv('Front_fender',(sx-.63,0,.48),(.34,.22,.14),bikepink,'Scooter')
capsule_between('Front_fork',(sx-.63,0,.30),(sx-.54,0,1.27),.065,ivory,'Scooter')
cube('Seat',(sx+.38,0,1.00),(.62,.42,.16),seat,'Scooter',.075)
capsule_between('Seat_post',(sx+.37,0,.70),(sx+.37,0,.95),.055,metal,'Scooter')
capsule_between('Handlebar',(sx-.56,-.36,1.32),(sx-.56,.36,1.32),.045,seat,'Scooter')
for side in (-1,1):
 capsule_between('Mirror_stem',(sx-.56,side*.26,1.32),(sx-.54,side*.40,1.53),.024,metal,'Scooter');uv('Mirror',(sx-.54,side*.41,1.57),(.075,.045,.09),black,'Scooter',16,8)
uv('Headlamp',(sx-.66,-.01,1.12),(.09,.15,.15),lamp,'Scooter')
cube('Basket',(sx-.81,0,.86),(.40,.48,.31),ivory,'Scooter',.025)
for y in (-.17,-.085,0,.085,.17):cube('Basket_slats',(sx-1.018,y,.86),(.018,.018,.23),cream,'Scooter',.004)
# Rolling pin, separate mesh assembly.
rx=2.95
cylinder('RollingPin_barrel',(rx,0,.36),.18,1.04,wood,'RollingPin',(0,math.pi/2,0),24)
for s in (-1,1):
 cylinder('RollingPin_handle_'+str(s),(rx+s*.66,0,.36),.085,.31,woodend,'RollingPin',(0,math.pi/2,0),20)
 uv('RollingPin_handle_tip_'+str(s),(rx+s*.82,0,.36),(.085,.085,.085),woodend,'RollingPin',16,8)
# Display-only scene objects live outside the three modular collections.
bpy.ops.object.camera_add(location=(5,-11,6));cam=bpy.context.object;cam.name='PreviewCamera';target=Vector((-.05,0,1.10));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=8.6;scene.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-3,-5,7));bpy.context.object.data.energy=850;bpy.context.object.data.size=7
bpy.ops.object.light_add(type='AREA',location=(4,1,5));bpy.context.object.data.energy=450;bpy.context.object.data.size=5
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.render.resolution_x=1500;scene.render.resolution_y=850;scene.render.resolution_percentage=100;scene.world.color=(.45,.45,.45);scene.render.image_settings.file_format='PNG';scene.render.filepath=image
bpy.ops.wm.save_as_mainfile(filepath=blend);bpy.ops.render.render(write_still=True)
for name,c in collections.items():print('COLLECTION',name,'meshes',sum(1 for o in c.objects if o.type=='MESH'),'triangles',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in c.objects if o.type=='MESH'))
print('BLEND',blend,'IMAGE',image)
