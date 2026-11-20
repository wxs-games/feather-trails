import bpy, math, os, json
from mathutils import Vector

folder = globals().get('CONCEPT_OUTPUT_DIR') or os.path.dirname(bpy.data.filepath)
if not folder:
    raise RuntimeError('Run through bridge_client.py or save the .blend in the output folder first.')
os.makedirs(folder, exist_ok=True)
if bpy.data.scenes.get('Goose_Concept_v02'):
    raise RuntimeError('Concept scene already exists; refusing to overwrite.')
scene = bpy.data.scenes.new('Goose_Concept_v02')
bpy.context.window.scene = scene
collection = bpy.data.collections.new('Player_Model'); scene.collection.children.link(collection)
def mat(name, color, rough=.55, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    s=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); s.inputs['Base Color'].default_value=(*color,1); s.inputs['Roughness'].default_value=rough; s.inputs['Metallic'].default_value=metallic
    return m
ivory=mat('Feather_Ivory',(0.91,.94,.78)); lime=mat('Overalls_Lime',(.39,.64,.075)); dark=mat('Seam_DeepOlive',(.11,.22,.045)); gold=mat('Beak_Tangerine',(1,.39,.045)); sole=mat('Feet_WarmOrange',(.81,.23,.025)); black=mat('Eye_Ink',(.012,.024,.021),.22); white=mat('Eye_Glint',(1,1,.96),.22); button=mat('Button_Brass',(.91,.66,.15),.3,.55); blush=mat('Cheek_Peach',(1,.57,.3)); stage=mat('Stage_Sage',(.15,.22,.19))
def own(obj, material):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    collection.objects.link(obj); obj.data.materials.append(material)
    if obj.type=='MESH':
        for f in obj.data.polygons:f.use_smooth=True
    return obj
def ell(name, loc, scale, material, rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    if rot:o.rotation_euler=rot
    return own(o,material)
def path(name, points, radius, material):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=radius; c.bevel_resolution=3
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for p,co in zip(s.bezier_points,points):p.co=co; p.handle_left_type='AUTO'; p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); collection.objects.link(o); c.materials.append(material); return o
def patch(name, coords, material, thickness=.035):
    mesh=bpy.data.meshes.new(name); mesh.from_pydata(coords,[],[tuple(range(len(coords)))]); mesh.update()
    o=bpy.data.objects.new(name,mesh); collection.objects.link(o); o.data.materials.append(material)
    mod=o.modifiers.new('Soft cloth thickness','SOLIDIFY');mod.thickness=thickness
    mod=o.modifiers.new('Rounded sewn edge','BEVEL');mod.width=.035;mod.segments=3
    return o
# Face points toward -Y; feet rest on Z=0.
ell('Body_Feathers',(0,0,1.20),(.62,.47,.72),ivory)
ell('Overalls_RoundedShorts',(0,.015,.86),(.635,.48,.47),lime)
ell('Tail_Feather',(0,.44,1.02),(.25,.40,.20),ivory,(-.3,0,0))
ell('Neck',(0,-.16,1.88),(.235,.24,.65),ivory,(.14,0,0))
ell('Head',(0,-.30,2.48),(.47,.40,.45),ivory)
ell('Crown_Tuft_A',(-.075,-.20,2.88),(.075,.065,.18),ivory,(0,-.3,0))
ell('Crown_Tuft_B',(.065,-.19,2.87),(.06,.055,.13),ivory,(0,.3,0))
ell('Beak_Upper',(0,-.735,2.39),(.29,.30,.105),gold)
ell('Beak_Lower',(0,-.73,2.315),(.255,.265,.045),sole)
path('Beak_Smile',[(-.22,-.84,2.335),(0,-.998,2.33),(.22,-.84,2.335)],.008,dark)
for side in [-1,1]:
    x=side*.29
    ell('Eye_'+str(side),(x,-.626,2.55),(.071,.039,.094),black)
    ell('Eye_Glint_'+str(side),(x-.018,-.662,2.582),(.023,.012,.027),white)
    ell('Cheek_'+str(side),(side*.365,-.572,2.40),(.064,.018,.034),blush)
    path('Brow_'+str(side),[(side*.22,-.60,2.71),(side*.29,-.60,2.73),(side*.35,-.56,2.70)],.018,dark)
    ell('Wing_'+str(side),(side*.585,.015,1.27),(.19,.29,.48),ivory,(0,side*-.21,side*.10))
    for k in range(2):
        path('Wing_FeatherSeam',[(side*.70,-.16+k*.10,1.18),(side*.73,-.11+k*.10,1.03),(side*.67,-.04+k*.10,.94)],.009,ivory)
    ell('Trouser_Cuff_'+str(side),(side*.265,-.015,.56),(.245,.30,.16),dark)
    ell('Leg_'+str(side),(side*.265,-.01,.35),(.082,.09,.24),gold)
    ell('WebbedFoot_'+str(side),(side*.265,-.19,.12),(.24,.36,.105),gold)
    for toe in [-1,0,1]:
        ell('Toe_'+str(side)+'_'+str(toe),(side*.265+toe*.135,-.43+abs(toe)*.035,.095),(.094,.17,.065),gold)
    # Wide straps follow the breast, with dark edge piping.
    x=side*.27
    path('Overall_Strap_'+str(side),[(x,.24,1.50),(x,.06,1.68),(x,-.25,1.66),(x,-.445,1.30)],.064,lime)
    ell('Brass_Button_'+str(side),(x,-.476,1.29),(.065,.027,.065),button,(math.pi/2,0,0))
    for hole in [-1,1]:ell('Button_Hole',(x+hole*.015,-.502,1.29),(.007,.005,.009),dark)
def bib_mesh():
    verts=[]; faces=[]
    for j in range(9):
        z=.90+j*.065
        for i in range(13):
            x=-.38+i*.76/12
            y=-.47*math.sqrt(max(.05,1-(x/.62)**2-((z-1.2)/.72)**2))-.032
            verts.append((x,y,z))
    for j in range(8):
        for i in range(12):
            a=j*13+i;faces.append((a,a+1,a+14,a+13))
    mesh=bpy.data.meshes.new('Bib_Contoured');mesh.from_pydata(verts,[],faces);mesh.update()
    return mesh
bib=bpy.data.objects.new('Overall_Bib',bib_mesh());collection.objects.link(bib);bib.data.materials.append(lime)
for face in bib.data.polygons:face.use_smooth=True
patch('Chest_Pocket',[(-.18,-.487,1.21),(.18,-.487,1.21),(.16,-.50,1.01),(0,-.505,.95),(-.16,-.50,1.01)],dark,.018)
patch('Pocket_Face',[(-.15,-.509,1.19),(.15,-.509,1.19),(.13,-.522,1.035),(0,-.527,.985),(-.13,-.522,1.035)],lime,.012)
path('Pocket_Stitch',[(-.13,-.54,1.17),(-.115,-.545,1.045),(0,-.55,1.005),(.115,-.545,1.045),(.13,-.54,1.17)],.006,button)
ell('Pocket_LeafBadge',(0,-.55,1.105),(.032,.012,.051),button,(0,-.5,0))
path('Waist_Seam',[(-.56,-.23,.93),(-.38,-.43,.91),(0,-.484,.90),(.38,-.43,.91),(.56,-.23,.93)],.012,dark)
# Studio is separated from the character collection for future export.
studio=bpy.data.collections.new('Preview_Studio');scene.collection.children.link(studio)
def to_studio(o):
    for c in list(o.users_collection):c.objects.unlink(o)
    studio.objects.link(o)
bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=1.65, depth=.12, location=(0,0,-.09));o=bpy.context.object;o.name='Display_Plinth';o.data.materials.append(stage);to_studio(o)
b=o.modifiers.new('Soft rim','BEVEL');b.width=.06;b.segments=3
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.16));o=bpy.context.object;o.name='Studio_Floor';o.data.materials.append(stage);to_studio(o)
def aim(o,point):o.rotation_euler=(Vector(point)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(-3,-4,6),650,4),('Fill',(4,-2,4),430,3),('Rim',(1,4,5),850,3)]:
    d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=loc;aim(o,(0,0,1.4))
cam=bpy.data.objects.new('Portrait_Camera',bpy.data.cameras.new('Portrait_Camera'));studio.objects.link(cam);scene.camera=cam
cam.location=(4,-7,4.2);aim(cam,(0,0,1.42));cam.data.type='ORTHO';cam.data.ortho_scale=3.95;cam.data.lens=55
scene.world=bpy.data.worlds.new('Sage_StudioWorld');scene.world.use_nodes=True;next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.27,.34,.30,1);next(n for n in scene.world.node_tree.nodes if n.type=='BACKGROUND').inputs[1].default_value=.45
scene.render.engine='CYCLES';scene.cycles.samples=32;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.view_settings.view_transform='AgX'
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(folder,'Player_Goose_Beauty.png')
# Save source before rendering. Original scene and objects are preserved.
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v01.blend'))
stats={'scene':scene.name,'character_objects':len(collection.objects),'mesh_vertices':sum(len(o.data.vertices) for o in collection.objects if o.type=='MESH'),'scope':'appearance concept only; no rig or game import'}
with open(os.path.join(folder,'validation.json'),'w',encoding='utf-8') as f:json.dump(stats,f,indent=2)
def render_previews():
    bpy.ops.render.render(write_still=True)
    cam.location=(0,-8,3.1);aim(cam,(0,0,1.42));scene.render.filepath=os.path.join(folder,'Player_Goose_Front.png')
    bpy.ops.render.render(write_still=True)
    cam.location=(4,-7,4.2);aim(cam,(0,0,1.42));scene.render.filepath=os.path.join(folder,'Player_Goose_Beauty.png')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v01.blend'))
    with open(os.path.join(folder,'render_complete.json'),'w') as f:json.dump({'rendered':['Player_Goose_Beauty.png','Player_Goose_Front.png']},f)
    return None
bpy.app.timers.register(render_previews,first_interval=1)
print(json.dumps(stats))

