import bpy, math, os, json
from mathutils import Vector
folder=CONCEPT_OUTPUT_DIR
output=os.path.join(folder,'Player_Goose_Concept_v02.blend')
if os.path.exists(output): raise RuntimeError('Version 02 already exists; preserve it.')
source=bpy.context.scene
scene=bpy.data.scenes.new('Goose_Polished_v02')
character=bpy.data.collections.new('Player_v02');studio=bpy.data.collections.new('Studio_v02')
scene.collection.children.link(character);scene.collection.children.link(studio)
objects={}
for old in source.objects:
    obj=old.copy()
    if old.data:obj.data=old.data.copy()
    key=old.name.split('.')[0]
    objects[key]=obj
    (studio if old.type in {'CAMERA','LIGHT'} or key in {'Display_Plinth','Studio_Floor'} else character).objects.link(obj)
scene.world=source.world.copy();bpy.context.window.scene=scene
scene.camera=objects['Portrait_Camera']
def material(name,color,rough=.6,metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*color,1)
    s=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    s.inputs['Base Color'].default_value=(*color,1);s.inputs['Roughness'].default_value=rough;s.inputs['Metallic'].default_value=metal
    return m
cloth=material('V02_Chartreuse_Canvas',(.32,.53,.055),.78)
thread=material('V02_GoldenThread',(.73,.75,.26),.8)
seam=material('V02_DeepOlive',(.105,.19,.035),.8)
ink=material('V02_BrowInk',(.065,.105,.06),.7)
orange=material('V02_WebFeet',(.93,.30,.025),.5)
crease=material('V02_FeatherCrease',(.69,.75,.55),.8)
brass=material('V02_AntiqueBrass',(.75,.45,.085),.32,.65)
# Fine procedural canvas grain, deliberately subtle at gameplay scale.
nodes=cloth.node_tree.nodes;links=cloth.node_tree.links
noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=145;noise.inputs['Detail'].default_value=2
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.12;bump.inputs['Distance'].default_value=.012
links.new(noise.outputs['Fac'],bump.inputs['Height']);links.new(bump.outputs['Normal'],next(n for n in nodes if n.type=='BSDF_PRINCIPLED').inputs['Normal'])
def assign(o,m):o.data.materials.clear();o.data.materials.append(m)
def mesh_object(name,verts,faces,mat):
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);character.objects.link(o);assign(o,mat)
    for f in mesh.polygons:f.use_smooth=True
    return o
def line(name,points,radius,mat):
    c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=3
    sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
    for p,v in zip(sp.bezier_points,points):p.co=v;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c);character.objects.link(o);c.materials.append(mat);return o
def sphere(name,loc,scale,mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,location=loc)
    o=bpy.context.object;o.name=name;o.scale=scale
    for c in list(o.users_collection):c.objects.unlink(o)
    character.objects.link(o);assign(o,mat)
    for f in o.data.polygons:f.use_smooth=True
    return o
def hide(o):o.hide_render=True;o.hide_set(True)
for key,o in objects.items():
    if key.startswith(('Overall_Strap','WebbedFoot','Toe_','Trouser_Cuff','Button_Hole','Brow_','Waist_Seam')):hide(o)
    if key in {'Overall_Bib','Overalls_RoundedShorts','Pocket_Face'}:assign(o,cloth)
    if key=='Chest_Pocket':assign(o,seam)
    if key.startswith('Brass_Button'):
        o.rotation_euler=(0,0,0);o.scale=(.052,.022,.052);o.location.y=-.52;assign(o,brass)
    if key.startswith('Cheek_'):o.scale*=.82
# Bib has a closed soft edge; the original unthickened boundary is replaced.
bib=objects['Overall_Bib'];mod=bib.modifiers.new('Canvas thickness','SOLIDIFY');mod.thickness=.014
mod=bib.modifiers.new('Soft cloth edge','BEVEL');mod.width=.012;mod.segments=3
for mod in bib.modifiers:mod.show_render=True;mod.show_viewport=True
# Replace round tubes with flat, shaped cloth ribbons hugging the shoulders.
for side in [-1,1]:
    x=side*.27
    centers=[(x,-.505,1.27),(x,-.495,1.43),(x,-.39,1.60),(x,-.26,1.77),(x,-.02,1.86),(x,.26,1.77),(x,.39,1.60),(x,.44,1.28)]
    verts=[]
    for cx,cy,cz in centers:verts.extend([(cx-.048,cy,cz),(cx+.048,cy,cz)])
    ribbon=mesh_object('Flat_CanvasStrap_'+str(side),verts,[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(centers)-1)],cloth)
    mod=ribbon.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=.025
    mod=ribbon.modifiers.new('Soft strap corners','BEVEL');mod.width=.014;mod.segments=3
    mod=ribbon.modifiers.new('Smooth shoulder','SUBSURF');mod.levels=2
    for edge in [-1,1]:
        line('Strap_EdgeStitch',[(cx+edge*.034,cy-.017,cz) for cx,cy,cz in centers[:4]],.0038,thread)
    for dx in [-.013,.013]:sphere('Button_Thread',(x+dx,-.546,1.29),(.005,.003,.005),seam)
    line('Eyebrow',[ (side*.22,-.607,2.705),(side*.285,-.616,2.724),(side*.345,-.576,2.70)],.014,ink)
    # One continuous webbed silhouette; scalloped front replaces individual toes.
    outline=[(-.08,.22),(.08,.22),(.15,.10),(.22,-.14),(.235,-.26),(.19,-.31),(.12,-.29),(.075,-.34),(0,-.36),(-.075,-.34),(-.12,-.29),(-.19,-.31),(-.235,-.26),(-.22,-.14),(-.15,.10)]
    verts=[]
    for z in [.035,.1295]:
        verts.extend([(side*.265+px,py-.15,z) for px,py in outline])
    n=len(outline);faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    faces.extend((i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n))
    foot=mesh_object('Continuous_WebbedFoot_'+str(side),verts,faces,orange)
    mod=foot.modifiers.new('Rounded webbing','BEVEL');mod.width=.055;mod.segments=6
    mod=foot.modifiers.new('Weighted foot normals','WEIGHTED_NORMAL')
    mod=foot.modifiers.new('Soft organic feet','SUBSURF');mod.levels=2
    for dx in [-.09,.09]:
        line('Webbing_Ridge',[(side*.265+dx*.4,-.19,.136),(side*.265+dx,-.32,.134),(side*.265+dx*1.4,-.42,.1204)],.006,orange)
    # Short trouser hems read as clothing instead of dark spheres.
    cuff=objects['Trouser_Cuff_'+str(side)].copy();cuff.data=cuff.data.copy();character.objects.link(cuff);cuff.hide_render=False;cuff.hide_set(False);cuff.scale=(.22,.27,.095);cuff.location.z=.575;assign(cuff,cloth)
    sphere('Nostril_'+str(side),(side*.108,-.891,2.463),(.025,.021,.009),brass)
    # Feather scallops on the outer wing, kept broad enough for a small screen.
    for k in range(3):
        line('Wing_FeatherDetail',[(side*(.667+k*.01),-.23+k*.065,1.10),(side*(.725+k*.003),-.16+k*.055,.99),(side*.66,-.08+k*.04,.91)],.006,crease)
# Waist stitch wraps the garment; small-scale tailoring improves the silhouette.
line('Waist_DoubleStitch',[(-.54,-.25,.94),(-.36,-.43,.94),(0,-.488,.935),(.36,-.43,.94),(.54,-.25,.94)],.005,thread)
line('Bib_TopHem',[(-.38,-.414,1.42),(-.24,-.468,1.42),(0,-.480,1.42),(.24,-.468,1.42),(.38,-.414,1.42)],.008,cloth)
cam=scene.camera
def aim():cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.location=(4,-7,4.2);aim();cam.data.type='ORTHO';cam.data.ortho_scale=3.95
scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=True
scene.render.resolution_x=1100;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png')
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=-.25
# Set saved viewport to the presentation camera, not a cropped modelling view.
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=output)
def render():
    bpy.ops.render.render(write_still=True)
    cam.location=(0,-8,3.1);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Front.png');bpy.ops.render.render(write_still=True)
    cam.location=(4,-7,4.2);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png')
    bpy.ops.wm.save_as_mainfile(filepath=output)
    with open(os.path.join(folder,'v02_complete.json'),'w') as f:json.dump({'scene':scene.name,'objects':len(character.objects),'changes':['flat sewn straps','continuous webbed feet','canvas grain','tailoring and buttons','beak nostrils','wing feather lines'],'scope':'appearance concept, no animation or Unity integration'},f,indent=2)
    return None
bpy.app.timers.register(render,first_interval=1)
print('V02 saved, beauty and front rendering queued; V01 file preserved.')
