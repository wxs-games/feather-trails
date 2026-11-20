"""Build a separate, non-destructive cartoon desert-gate study in Blender.

Inspired by the project's Blender skills: real scale, named collections, retained
blockout, bevel modifiers, isolated preview rig, and measurable mesh statistics.
"""
import bpy, math, os, json
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for collection in list(bpy.data.collections):
    if collection.users == 0:
        bpy.data.collections.remove(collection)
scene = bpy.context.scene
scene.unit_settings.system = 'METRIC'
scene.unit_settings.scale_length = 1.0

def collection(name):
    c = bpy.data.collections.new(name)
    scene.collection.children.link(c)
    return c

geo = collection('COL_Geo')
blockout = collection('COL_Blockout')
blockout.hide_render = True
blockout.hide_viewport = True
reference = collection('COL_Reference')
reference.hide_render = True
collision = collection('COL_Collision')
collision.hide_render = True
collision.hide_viewport = True
lighting = collection('COL_Lights_Preview')

def move(obj, target):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    target.objects.link(obj)
    return obj

def material(name, color, rough=.72, metallic=0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = rough
    shader.inputs['Metallic'].default_value = metallic
    return mat

sand = material('MAT_Sandstone_Honey', (.62,.32,.12))
light = material('MAT_Sandstone_Light', (.86,.59,.28))
cream = material('MAT_Sandstone_Cream', (.95,.76,.43))
shadow = material('MAT_Sandstone_Recess', (.32,.15,.06))
turquoise = material('MAT_Turquoise_Inlay', (.025,.39,.36), .54)
gold = material('MAT_Warm_Gold', (.95,.58,.12), .48, .16)
red = material('MAT_Terracotta_Cloth', (.65,.10,.035))
darkred = material('MAT_Cloth_Shadow', (.29,.045,.02))
green = material('MAT_Cactus', (.12,.36,.085))
pink = material('MAT_Cactus_Flower', (.94,.29,.20))

def box(name, location, scale, mat, bevel=.04, target=geo):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    o = move(bpy.context.object, target)
    o.name = 'SM_' + name
    o.dimensions = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if mat: o.data.materials.append(mat)
    if bevel:
        mod = o.modifiers.new('Soft stone edges', 'BEVEL')
        mod.width = bevel
        mod.segments = 1
        mod.affect = 'EDGES'
    return o

def sphere(name, position, scale, mat, segments=10, rings=6):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, location=position)
    o = move(bpy.context.object, geo); o.name='SM_'+name
    o.scale=scale; o.data.materials.append(mat)
    for poly in o.data.polygons: poly.use_smooth=True
    return o

def cylinder(name, position, radius, depth, mat, vertices=12, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=radius, depth=depth, location=position, rotation=rotation)
    o=move(bpy.context.object,geo);o.name='SM_'+name;o.data.materials.append(mat)
    bevel=o.modifiers.new('Rounded edge','BEVEL');bevel.width=.025;bevel.segments=1
    for poly in o.data.polygons: poly.use_smooth = len(poly.vertices) == 4
    return o

def arc_stone(i, a0, a1, r0, r1, center_z, material):
    y0,y1=-.52+(i%3-1)*.025,.52
    r0 += [0.0,.025,-.015,.018,-.025][i%5]
    r1 += [.0,.035,-.025,.015,-.015][i%5]
    points=[(r0*math.cos(a0),r0*math.sin(a0)+center_z),(r1*math.cos(a0),r1*math.sin(a0)+center_z),
            (r1*math.cos(a1),r1*math.sin(a1)+center_z),(r0*math.cos(a1),r0*math.sin(a1)+center_z)]
    vertices=[(x,y,z) for y in (y0,y1) for x,z in points]
    faces=[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    mesh=bpy.data.meshes.new('ArcStoneMesh');mesh.from_pydata(vertices,[],faces);mesh.update()
    obj=bpy.data.objects.new('SM_ArchStone_%02d'%i,mesh);geo.objects.link(obj);obj.data.materials.append(material)
    mod=obj.modifiers.new('Worn edges','BEVEL');mod.width=.045 if i%3==0 else .03;mod.segments=1
    return obj

# A broad plinth and layered column faces give the gate a deliberate silhouette.
for side in (-1,1):
    x=side*2.42
    box('Foundation',(x,0,.17),(1.22,1.42,.34),sand,.07)
    box('Footing',(x,0,.42),(1.05,1.20,.22),cream,.045)
    box('ColumnCore',(x,0,1.49),(.84,.94,1.97),sand,.07)
    for j in range(4):
        z=.77+j*.43
        shift=[-.025,.025,-.012,.018][j]*side
        width=[.75,.80,.76,.79][j]
        box('ColumnCourse',(x+shift,-.51,z),(width,.12,.38),[light,sand,cream,light][j],.045 if j%2==0 else .025)
    box('ColumnCap_Lower',(x,0,2.48),(1.04,1.14,.16),shadow,.035)
    box('ColumnCap_Upper',(x,0,2.62),(1.16,1.24,.16),cream,.05)
    # Recessed vertical turquoise marks read clearly from a distant camera.
    box('InlayBacking',(x,-.591,1.49),(.18,.04,1.22),shadow,.02)
    for j in range(3):
        diamond=box('InlayDiamond',(x,-.625,1.08+j*.41),(.15,.035,.15),turquoise,.012)
        diamond.rotation_euler[1]=math.radians(45)
    # Sparse shallow wear marks on the exposed outer edge, away from the motif.
    for j in (0,2):
        mark=box('StoneWeatherMark',(x+side*.26,-.586,.78+j*.43),(.10,.016,.025),shadow,.004)
        mark.rotation_euler[1]=math.radians(side*(14+j*3))

# Segmented arch with enlarged keystone and inset sun medallion.
for i in range(11):
    start=i*math.pi/11+.008; end=(i+1)*math.pi/11-.008
    arc_stone(i,start,end,1.91,2.82,2.55,[light,cream,sand,light][i%4])
box('Keystone',(0,-.58,5.13),(.71,.28,.68),cream,.075)
box('KeystoneInset',(0,-.745,5.14),(.47,.045,.42),turquoise,.04)
sphere('SunMedallion',(0,-.80,5.14),(.145,.04,.145),gold)
for i in range(8):
    a=i*math.tau/8
    ray=box('SunRay',(math.cos(a)*.22,-.80,5.14+math.sin(a)*.19),(.10,.025,.035),gold,.01)
    ray.rotation_euler[1]=-a

# Framed, slightly wavy fabric; its span leaves a generous playable opening.
box('BannerRail',(0,-.63,3.35),(3.30,.13,.13),shadow,.04)
verts=[]; n=16
for i in range(n+1):
    x=-1.6+3.2*i/n
    lower=2.85+.08*math.cos(x*math.pi*1.5)
    y=-.67+.05*math.sin(x*math.pi)
    verts.extend([(x,y,3.31),(x,y,lower)])
faces=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]
mesh=bpy.data.meshes.new('BannerMesh');mesh.from_pydata(verts,[],faces);mesh.update()
banner=bpy.data.objects.new('SM_Banner',mesh);geo.objects.link(banner);banner.data.materials.append(red)
solid=banner.modifiers.new('Fabric thickness','SOLIDIFY');solid.thickness=.035
bevel=banner.modifiers.new('Soft fabric edge','BEVEL');bevel.width=.025;bevel.segments=2
for x in (-1.42,-.75,0,.75,1.42):
    box('BannerLoop',(x,-.73,3.32),(.08,.07,.15),gold,.018)
for x in (-1.59,1.59):
    sphere('BannerTassel',(x,-.69,2.78),(.07,.07,.10),gold)

# Rounded cactus bodies and curved arms; separate pieces remain editable.
for side in (-1,1):
    x=side*3.13
    sphere('CactusBody',(x,.16,.48),(.20,.18,.48),green,12,8)
    for j in (-1,1):
        sphere('CactusArmJoint',(x+j*.17,.16,.35),(.13,.12,.13),green)
        sphere('CactusArmCurve',(x+j*.25,.16,.40),(.12,.11,.17),green)
        sphere('CactusArmTip',(x+j*.28,.16,.53),(.10,.10,.17),green)
    ribmat=material('MAT_CactusRib_'+str(side),(.19,.47,.12))
    for j in (-1,0,1):
        sphere('CactusRib',(x+j*.075,-.015,.47),(.018,.012,.32-abs(j)*.04),ribmat,8,5)
    sphere('CactusBloom',(x,.16,.94),(.13,.13,.065),pink)
    for i in range(5): sphere('CactusBloomPetal',(x+math.cos(i*math.tau/5)*.09,.16+math.sin(i*math.tau/5)*.09,.96),(.065,.065,.045),pink,8,5)
    sphere('CactusBloomCenter',(x,.16,1.01),(.045,.045,.03),gold,8,5)

# Hidden blockout and two independent collision proxies; model origin stays at ground centre.
for side in (-1,1):
    box('Blockout_Pillar',(side*2.42,0,1.35),(1.0,1.2,2.7),None,0,blockout)
    box('Collision_Post',(side*2.42,0,1.35),(1.10,1.2,2.7),None,0,collision)
    marker=box('ScaleReference_2m',(side*3.8,0,1.0),(.4,.4,2.0),None,0,reference)
    marker.display_type='WIRE'

# Preview-only floor, lights and camera.
floor=box('PreviewFloor',(0,0,-.14),(14,12,.25),material('MAT_PreviewSand',(.48,.32,.16)),.03,lighting)
def point_at(obj, target): obj.rotation_euler=(Vector(target)-obj.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(8,-13,9));cam=move(bpy.context.object,lighting);cam.name='CAM_Gate_ThreeQuarter';point_at(cam,(0,0,2.45));cam.data.type='ORTHO';cam.data.ortho_scale=8.9;scene.camera=cam
def area(name,loc,power,size):
    bpy.ops.object.light_add(type='AREA',location=loc);o=move(bpy.context.object,lighting);o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;point_at(o,(0,0,2))
area('LIGHT_Key',(-5,-7,10),1400,7);area('LIGHT_Fill',(6,-4,7),850,6);area('LIGHT_Rim',(0,5,8),1250,5)
scene.world.color=(.24,.24,.24)
scene.render.engine='CYCLES';scene.cycles.samples=24
scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(OUT,'DesertGate_Skills_v02_3q.png')
scene.view_settings.view_transform='AgX'
for obj in bpy.context.selected_objects: obj.select_set(False)
scene.camera.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,'DesertGate_Skills_v02.blend'))
bpy.ops.render.render(write_still=True)
deps=bpy.context.evaluated_depsgraph_get();triangles=0
for obj in geo.objects:
    if obj.type!='MESH':continue
    ev=obj.evaluated_get(deps);m=ev.to_mesh();m.calc_loop_triangles();triangles+=len(m.loop_triangles);ev.to_mesh_clear()
with open(os.path.join(OUT,'DesertGate_Skills_v02_stats.json'),'w',encoding='utf-8') as f:
    json.dump({'geometry_objects':len(geo.objects),'evaluated_triangles':triangles,'materials':len([m for m in bpy.data.materials if m.users]),'units':'metres','intended_use':'comparison study; not exported to Unity'},f,indent=2)
print('SKILLS_GATE_TRIANGLES',triangles)
