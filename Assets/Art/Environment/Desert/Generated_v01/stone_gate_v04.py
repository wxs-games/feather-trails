import bpy, math, os, random
from mathutils import Vector
out=os.path.dirname(os.path.abspath(__file__))
random.seed(42)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
def material(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
stone=material('Sandstone',(.76,.48,.23)); light=material('SandstoneLight',(.9,.64,.34)); dark=material('SandstoneShadow',(.55,.29,.12)); red=material('RedFabric',(.76,.15,.07)); rope=material('Rope',(.42,.24,.10)); green=material('Cactus',(.22,.48,.15)); flower=material('Flower',(.96,.42,.17))
def block(n,pos,size,ma,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=n;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(ma)
 m=o.modifiers.new('Soft edges','BEVEL');m.width=bevel;m.segments=3;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
 m=o.modifiers.new('Normals','WEIGHTED_NORMAL');bpy.ops.object.modifier_apply(modifier=m.name);return o
def ball(n,pos,scale,ma):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=10,location=pos);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(ma)
 for p in o.data.polygons:p.use_smooth=True
 return o
def beam(n,a,b,r,ma):
 d=Vector(b)-Vector(a);bpy.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=d.length,location=(Vector(a)+Vector(b))/2);o=bpy.context.object;o.name=n;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();o.data.materials.append(ma);return o
objs=[]
for side in (-1,1):
 x=side*2.05
 objs.append(block('Base',(x,0,.18),(1.12,1,.36),dark,.12))
 objs.append(block('PillarCore',(x,0,1.63),(.79,.78,2.55),stone,.10))
 for j in range(4):objs.append(block('PillarCourse',(x,-.025,.67+j*.62),(.84,.83,.57),[stone,light,stone,dark][j],.08))
 objs.append(block('Capital',(x,0,3.02),(1.08,1,.30),light,.1))
# Continuous curved arch avoids disconnected radial cubes.
verts=[]; faces=[]; count=32
for y in (-.40,.40):
 for r in (1.65,2.45):
  for j in range(count+1):
   a=math.pi*j/count;verts.append((r*math.cos(a),y,3.14+r*.68*math.sin(a)))
N=count+1
for j in range(count):
 faces.extend([(j,j+1,N+j+1,N+j),(2*N+j,3*N+j,3*N+j+1,2*N+j+1),(j,2*N+j,2*N+j+1,j+1),(N+j,N+j+1,3*N+j+1,3*N+j)])
faces.extend([(0,N,3*N,2*N),(count,2*N-1,4*N-1,3*N-1)])
mesh=bpy.data.meshes.new('ArchMesh');mesh.from_pydata(verts,[],faces);mesh.update();arch=bpy.data.objects.new('ContinuousArch',mesh);bpy.context.collection.objects.link(arch);arch.data.materials.append(stone);objs.append(arch)
# Fine seam lines on the front of the arch suggest individual masonry without visible gaps.
for j in range(1,10):
 a=math.pi*j/10;objs.append(beam('MasonrySeam',(1.67*math.cos(a),-.414,3.14+1.67*.68*math.sin(a)),(2.43*math.cos(a),-.414,3.14+2.43*.68*math.sin(a)),.008,dark))
objs.append(block('Keystone',(0,-.03,4.53),(.55,.91,.60),light,.10))
# Cloth is suspended by a visibly connected rope.
objs.append(beam('BannerRope',(-1.72,-.49,3.50),(1.72,-.49,3.50),.035,rope))
verts=[(-1.26,-.51,3.50),(1.26,-.51,3.50),(1.15,-.51,2.93),(.62,-.51,3.00),(0,-.51,2.90),(-.62,-.51,3.00),(-1.15,-.51,2.93)]
mesh=bpy.data.meshes.new('FabricMesh');mesh.from_pydata(verts,[],[(0,1,2,3,4,5,6)]);mesh.update();banner=bpy.data.objects.new('Banner',mesh);bpy.context.collection.objects.link(banner);banner.data.materials.append(red);objs.append(banner)
for side in (-1,1):
 x=side*2.8;objs.append(ball('SmallCactus',(x,.08,.36),(.26,.25,.38),green));objs.append(ball('CactusFlower',(x,-.02,.73),(.11,.11,.07),flower))
# Shallow carved chips and raised decorative stone patches break the overly regular blocks.
for side in (-1,1):
 x=side*2.05
 for row in range(4):
  for k in range(3):
   px=x+random.uniform(-.30,.30);pz=.48+row*.62+random.uniform(-.12,.17)
   objs.append(ball('StoneSpeck',(px,-.45,pz),(random.uniform(.025,.055),.008,random.uniform(.025,.05)),light if k%2 else dark))
 for j in range(4):
  a=j*math.pi/2;cx=x+math.cos(a)*.46;cy=.18+math.sin(a)*.38
  objs.append(ball('FootPebble',(cx,cy,.12),(.21,.16,.12),stone if j%2 else light))
# Stitch trim and a simple sun motif give the banner its own identity.
for j in range(8):
 x=-.98+j*.28;objs.append(beam('BannerStitch',(x,-.53,3.43),(x+.11,-.53,3.43),.012,light))
objs.append(ball('SunEmblem',(0,-.535,3.19),(.12,.018,.12),light))
for j in range(8):
 a=2*math.pi*j/8;objs.append(beam('SunRay',(.16*math.cos(a),-.54,3.19+.16*math.sin(a)),(.23*math.cos(a),-.54,3.19+.23*math.sin(a)),.015,light))
bpy.ops.object.select_all(action='DESELECT')
for o in objs:o.select_set(True)
bpy.context.view_layer.objects.active=objs[0]
bpy.ops.export_scene.fbx(filepath=os.path.join(out,'DesertGate_v04.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'DesertGate_v04.blend'))
bpy.ops.object.camera_add(location=(7,-13,7));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,2.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=7.4;bpy.context.scene.camera=cam
sc=bpy.context.scene;sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_shadows=True;sc.render.resolution_x=1000;sc.render.resolution_y=1000;sc.render.resolution_percentage=100;sc.render.filepath=os.path.join(out,'DesertGate_v04.png');bpy.ops.render.render(write_still=True)
