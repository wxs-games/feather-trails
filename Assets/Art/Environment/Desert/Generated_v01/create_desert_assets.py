import bpy, math, random, os
from mathutils import Vector

random.seed(22)
OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

def mat(name, color):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1); return m
sand=mat('Sand',(.80,.55,.25)); stone=mat('Sandstone',(.65,.34,.15)); cactus=mat('Cactus',(.19,.48,.16)); flower=mat('Flower',(.97,.34,.20)); cloth=mat('Cloth',(.78,.13,.06)); wood=mat('Wood',(.38,.20,.08)); leaf=mat('Leaf',(.18,.43,.12))

def uv(name, loc, scale, material, seg=12, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); return o
def cube(name, loc, scale, material):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material); return o
def cylinder(name, loc, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius, depth=depth, location=loc); o=bpy.context.object; o.name=name; o.data.materials.append(material); return o
def export(name, objects):
    bpy.context.view_layer.update()
    corners=[o.matrix_world @ Vector(c) for o in objects for c in o.bound_box]
    center=Vector(((min(v.x for v in corners)+max(v.x for v in corners))/2, (min(v.y for v in corners)+max(v.y for v in corners))/2, min(v.z for v in corners)))
    original=[o.location.copy() for o in objects]
    for o in objects: o.location-=center
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects: o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    bpy.ops.export_scene.fbx(filepath=os.path.join(OUT,name+'.fbx'),use_selection=True,object_types={'MESH'},apply_unit_scale=True,axis_forward='-Z',axis_up='Y',add_leaf_bones=False)
    for o,pos in zip(objects,original): o.location=pos

for i in range(3):
    x=i*12
    o=cube('SandTile_%02d'%i,(x,0,-.05),(10,10,.1),sand); export('SandTile_%02d'%i,[o])
for i,(h,w) in enumerate([(.6,1),(1.2,1.6),(2,2.5)]):
    x=i*4; bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=1,location=(x,15,h*.42)); o=bpy.context.object; o.name='Rock_%02d'%i; o.scale=(w*.5,w*.38,h*.58); o.data.materials.append(stone); export(o.name,[o])
for i,h in enumerate([.8,1.8,1.2]):
    x=i*4; objs=[uv('Cactus_%02d'%i,(x,22,h*.48),(.3*h,.28*h,.48*h),cactus)]
    if i>0:
        objs.append(uv('CactusBranchL',(x-.35*h,22,h*.62),(.12*h,.12*h,.25*h),cactus))
        objs.append(uv('CactusBranchR',(x+.34*h,22,h*.60),(.12*h,.12*h,.22*h),cactus))
    if i==2: objs.append(uv('CactusFlower',(x,22,h),(.12,.12,.08),flower))
    export('Cactus_%02d'%i,objs)
objs=[]
for side in [-1,1]:
    for j in range(4):objs.append(cube('GateBlock',(side*1.8,30,j*.75+.38),(.72,.8,.70),stone))
for j in range(9):
    a=math.pi*j/8; o=cube('GateArch',(2.15*math.cos(a),30,3+1.65*math.sin(a)),(.74,.8,.66),stone); o.rotation_euler.y=a-math.pi/2; objs.append(o)
objs.append(cube('GateBanner',(0,29.55,4.15),(1.4,.05,.65),cloth)); export('DesertGate',objs)
objs=[cylinder('PalmTrunk',(0,37,1.5),.18,3,wood)]
for i in range(7):
    a=2*math.pi*i/7; o=uv('PalmLeaf',(math.cos(a)*.7,37+math.sin(a)*.7,3.05),(.85,.22,.09),leaf); o.rotation_euler.z=a; objs.append(o)
export('PalmTree',objs)
objs=[cylinder('SignPost',(5,37,.75),.09,1.5,wood),cube('SignBoard',(5,37,1.3),(1.1,.12,.45),wood)]; export('Signpost',objs)
objs=[cube('BackpackBody',(9,37,.22),(.35,.2,.44),cloth),uv('BackpackFlap',(9,36.88,.25),(.12,.05,.11),wood)]; export('Backpack',objs)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'DesertProps_Source_v01.blend'))
print('DESERT_EXPORT_COMPLETE')
