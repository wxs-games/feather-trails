import bpy, math, random
from mathutils import Vector
random.seed(49)
col=bpy.data.collections.new('Props_Reference_Refined3_Preview'); bpy.context.scene.collection.children.link(col)
def material(name,color):
 m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True; next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value=(*color,1); next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Roughness'].default_value=.8; return m
greens=[material('Preview_Grass_Deep',(0.025,.22,.025)),material('Preview_Grass_Green',(.08,.48,.025)),material('Preview_Grass_Light',(.15,.48,.025))]
white=material('Preview_Petal_Ivory',(1,.92,.79)); yellow=material('Preview_Flower_Gold',(1,.55,.015)); leaf=material('Preview_Leaf_Green',(.14,.42,.025)); rocks=[material('Preview_Rock_'+str(i),c) for i,c in enumerate([(.27,.29,.23),(.39,.41,.32),(.49,.51,.39),(.57,.58,.45),(.38,.43,.27)])]
def mesh(name,verts,faces,mats,indices):
 me=bpy.data.meshes.new(name+'Mesh'); me.from_pydata(verts,[],faces); me.update(); ob=bpy.data.objects.new(name,me); col.objects.link(ob)
 for m in mats: me.materials.append(m)
 for p,i in zip(me.polygons,indices):p.material_index=i
 return ob
def leafmesh(name, specs, mats, origin):
 vs=[];fs=[];ids=[]
 for a,height,reach,width in specs:
  u=Vector((math.cos(a),math.sin(a),0)); side=Vector((-math.sin(a),math.cos(a),0)); base=Vector(origin); start=len(vs)
  # Leaves grow upward then curl outward, with a raised central ridge.
  for t in (0,.16,.32,.48,.64,.80,1):
   center=base+u*(reach*(t*t))+Vector((0,0,height*(1-(1-t)**1.65)-height*.30*t*t*t)); w=width*(math.sin(math.pi*(t*.985+.005))**.65)*(1-.20*t)
   for j in (-1,0,1): vs.append(tuple(center+side*(j*w)+Vector((0,0,(1-abs(j))*width*.18*math.sin(math.pi*t)))))
  for j in range(6):
   for k in range(2):
    n=start+j*3+k;fs.append((n,n+1,n+4,n+3));ids.append(min(len(mats)-1, int(j*len(mats)/6)))
 return mesh(name,vs,fs,mats,ids)
grass=leafmesh('Grass_Improved_Preview',[(2*math.pi*i/13+random.uniform(-.08,.08), (.70 if i%3==0 else .48)+random.uniform(-.035,.035), (.10 if i%3==0 else .32)+random.uniform(-.025,.025), .095+random.uniform(-.01,.01)) for i in range(13)],greens,(2,-7.5,0))
# flower: broad rounded petals and two leaves, upward facing for the top-down camera
origin=Vector((3,-7.5,0)); vs=[];fs=[];ids=[]
def add_uv_ellipsoid(center,scale,mat,angle=0,segments=16,rings=8):
 start=len(vs); ca,sa=math.cos(angle),math.sin(angle)
 for j in range(rings+1):
  t=math.pi*j/rings
  for k in range(segments):
   a=2*math.pi*k/segments; x=scale[0]*math.sin(t)*math.cos(a);y=scale[1]*math.sin(t)*math.sin(a);z=scale[2]*math.cos(t);vs.append((center[0]+x*ca-y*sa,center[1]+x*sa+y*ca,center[2]+z))
 for j in range(rings):
  for k in range(segments): n=start+j*segments+k;nn=start+j*segments+(k+1)%segments;fs.append((n,nn,nn+segments,n+segments));ids.append(mat)
# stem
for z in (0,.34):
 for i in range(8):a=i*math.tau/8;vs.append((origin.x+.022*math.cos(a),origin.y+.022*math.sin(a),z))
for i in range(8):fs.append((i,(i+1)%8,(i+1)%8+8,i+8));ids.append(2)
for i in range(5):
 a=math.tau*i/5; c=origin+Vector((.12*math.cos(a),.12*math.sin(a),.35));add_uv_ellipsoid(c,(.16,.115,.040),0,a)
add_uv_ellipsoid(origin+Vector((0,0,.385)),(.095,.095,.055),1)
flower=mesh('Flower_Improved_Preview',vs,fs,[white,yellow,leaf],ids)
leafmesh('Flower_Leaves_Improved_Preview',[(0,.095,.27,.095),(math.pi,.095,.27,.095)],[leaf],(3,-7.5,.10))
# irregular flat-shaded boulder, multiple rings and muted moss facets
vs=[];fs=[];ids=[];n=9
for ring,(rad,z) in enumerate(((.31,0),(.38,.08),(.34,.19),(.20,.255))):
 for i in range(n):
  a=math.tau*i/n + (ring%2)*.12;r=rad*random.uniform(.82,1.15);vs.append((4+math.cos(a)*r,-7.5+math.sin(a)*r*.79,z+random.uniform(-.018,.018)))
for j in range(3):
 for i in range(n):
  a=j*n+i;b=j*n+(i+1)%n;c=(j+1)*n+(i+1)%n;d=(j+1)*n+i;fs.extend([(a,b,c),(a,c,d)]);ids.extend([random.choice(range(1+j,5)),random.choice(range(1+j,5))])
vs.append((4.01,-7.49,.27));top=len(vs)-1
for i in range(n):fs.append((3*n+i,3*n+(i+1)%n,top));ids.append(random.choice((2,3,4)))
rock=mesh('Rock_Improved_Preview',vs,fs,rocks,ids)
for ob in col.objects: ob.select_set(False)
grass.select_set(True);bpy.context.view_layer.objects.active=grass
print('Created preview collection:',col.name,'objects:',[(o.name,len(o.data.polygons)) for o in col.objects])

