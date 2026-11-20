import bpy, math, os, random
from mathutils import Vector
random.seed(41)
out=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(name,color):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); return m
stones=[material('SandstoneHoney',(0.68,.36,.15)),material('SandstoneGold',(.81,.49,.22)),material('SandstoneLight',(.91,.65,.34))]
red=material('BannerCoral',(.77,.17,.09)); gold=material('StitchGold',(.98,.69,.24)); green=material('CactusGreen',(.23,.48,.17))
def block(name,location,dimensions,mat,bevel=.12):
 bpy.ops.mesh.primitive_cube_add(size=1,location=location);o=bpy.context.object;o.name=name;o.dimensions=dimensions;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 mod=o.modifiers.new('Rounded edges','BEVEL');mod.width=bevel;mod.segments=2;mod.affect='EDGES';bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name)
 mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL');mod.keep_sharp=True;bpy.ops.object.modifier_apply(modifier=mod.name);return o
objs=[]
for side in (-1,1):
 x=side*2.05
 objs.append(block('Foot',(x,0,.18),(1.10,1.05,.36),stones[0],.15))
 for j in range(4):
  o=block('PillarStone',(x+random.uniform(-.04,.04),0,.55+j*.62),(.76+random.uniform(-.04,.06),.84,.58),stones[j%3],.12);o.rotation_euler.y=math.radians(random.uniform(-2,2));objs.append(o)
 objs.append(block('Capital',(x,0,3.04),(1.02,1.02,.35),stones[2],.12))
for j in range(11):
 a=math.pi*(j+.5)/11; x=2.05*math.cos(a); z=3.12+1.48*math.sin(a)
 o=block('ArchStone',(x,0,z),(.69,.86,.60),stones[j%3],.1);o.rotation_euler.y=a-math.pi/2;objs.append(o)
objs.append(block('Keystone',(0,-.02,4.65),(.62,1,.78),stones[2],.12))
banner=block('Banner',(0,-.48,3.48),(1.65,.08,.55),red,.08);objs.append(banner)
for x in (-.64,0,.64):objs.append(block('BannerDetail',(x,-.53,3.45),(.08,.03,.32),gold,.02))
for side in (-1,1):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=(side*2.8,0,.3));o=bpy.context.object;o.name='Plant';o.scale=(.25,.25,.35);o.data.materials.append(green);objs.append(o)
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(out,'DesertGate_Detail_v02.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'DesertGate_Detail_v02.blend'))
bpy.ops.object.camera_add(location=(8,-13,8));camera=bpy.context.object;camera.rotation_euler=(Vector((0,0,2.1))-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.type='ORTHO';camera.data.ortho_scale=7.7;bpy.context.scene.camera=camera
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.render.resolution_x=1000;sc.render.resolution_y=1000;sc.render.resolution_percentage=100;sc.render.filepath=os.path.join(out,'DesertGate_Detail_v02.png');bpy.ops.render.render(write_still=True)
