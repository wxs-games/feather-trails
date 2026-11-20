import bpy, bmesh, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

base=os.path.dirname(os.path.abspath(__file__))
out=os.path.join(base,"DirectGameModel_v08");os.makedirs(out,exist_ok=True)
blend=os.path.join(out,"Buffalo_DirectGame_v08.blend")
fbx=os.path.join(out,"Buffalo_DirectGame_v08.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Output exists")
bpy.ops.wm.read_factory_settings(use_empty=True)

def material(name, rgb, rough=.65):
    m=bpy.data.materials.new(name);m.diffuse_color=(*rgb,1);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*rgb,1);p.inputs["Roughness"].default_value=rough
    return m
coat=material("Suit navy blue",(.035,.085,.23)); lapel=material("Suit lapel",(.048,.115,.31)); seam=material("Suit dark edge",(.018,.045,.12))
shirt=material("White shirt",(.88,.89,.87)); hide=material("Water buffalo hide",(.21,.145,.14)); muzzle=material("Muzzle charcoal",(.12,.105,.105))
horn=material("Horn ivory",(.74,.63,.48)); hair=material("Hair",(.075,.04,.028)); ear=material("Inner ears",(.35,.18,.18))
eye=material("Eyes cream",(.91,.89,.82)); iris=material("Iris brown",(.16,.075,.035)); dark=material("Nostrils and pupils",(.02,.014,.015)); mouth=material("Mouth",(.075,.017,.019)); tooth=material("Teeth",(.89,.87,.78)); tongue=material("Tongue",(.48,.12,.13)); shoe=material("Black leather",(.018,.020,.025),.28)

def sphere(name,location,scale,mat,segments=20,rings=12):
    factor=.85 if name in ("Head","Muzzle volume","Eye","Iris","Pupil","Nose front") else .65
    segments=max(10,int(segments*factor)//2*2);rings=max(6,int(rings*.75)//2*2)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments,ring_count=rings,location=location)
    o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o
def mesh_obj(name,verts,faces,mat,smooth=True):
    mesh=bpy.data.meshes.new(name+" mesh");mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=smooth
    return o
def loft(name,rings,mat,n=24):
    verts=[];faces=[]
    for z,cx,cy,rx,ry in rings:
        for i in range(n):
            a=2*math.pi*i/n;verts.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
    faces.append(tuple(reversed(range(n))));faces.append(tuple((len(rings)-1)*n+i for i in range(n)))
    return mesh_obj(name,verts,faces,mat)
def panel(name,points,mat):
    o=mesh_obj(name,points,[tuple(range(len(points)))],mat,False)
    mod=o.modifiers.new("Cloth thickness","SOLIDIFY");mod.thickness=.018
    bevel=o.modifiers.new("Soft seam edge","BEVEL");bevel.width=.012;bevel.segments=2
    o.modifiers.new("Normals","WEIGHTED_NORMAL")
    return o
def horn_mesh(side):
    verts=[];faces=[];steps=16;n=10
    pts=[Vector((side*(.57+1.48*t-.43*t*t),.08+.18*t,2.77-.10*math.sin(t*math.pi)+.56*t*t)) for t in [j/steps for j in range(steps+1)]]
    for j,p in enumerate(pts):
        tangent=(pts[min(j+1,steps)]-pts[max(j-1,0)]).normalized()
        normal=tangent.cross(Vector((0,1,0))).normalized();binormal=tangent.cross(normal).normalized()
        radius=.24*(1-j/steps)**.7+.004
        for k in range(n):
            a=2*math.pi*k/n;verts.append(p+radius*(math.cos(a)*normal+math.sin(a)*binormal))
    for j in range(steps):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;faces.append((a,b,b+n,a+n))
    faces.extend((tuple(reversed(range(n))),tuple(steps*n+i for i in range(n))))
    return mesh_obj(("R" if side>0 else "L")+" horn",verts,faces,horn)

# Ring-built jacket: shoulders, waist and hem are intentional low-poly loops.
loft("Jacket",[(.84,0,0,.65,.35),(.91,0,0,.71,.39),(1.18,0,0,.73,.42),(1.49,0,0,.70,.40),(1.77,0,.015,.66,.37),(1.94,0,.03,.48,.30),(2.02,0,.03,.28,.23)],coat,20)
# Separate trousers and shoes preserve clean color boundaries.
loft("Trousers",[(.30,0,.03,.55,.31),(.53,0,.03,.60,.36),(.78,0,.03,.64,.38),(.98,0,.03,.61,.36)],coat,20)
for s in (-1,1):
    loft(("R" if s>0 else "L")+" trouser leg",[(.20,s*.34,.015,.25,.26),(.32,s*.34,.015,.27,.28),(.61,s*.34,.03,.29,.31),(.78,s*.32,.03,.30,.32)],coat,16)
    sphere("Leather shoe",(s*.35,-.15,.14),(.285,.40,.145),shoe,18,10)
    sphere("Shoe sole",(s*.35,-.15,.065),(.29,.41,.055),shoe,18,10)
    arm=loft(("R" if s>0 else "L")+" suit sleeve",[(1.05,s*.90,-.04,.20,.22),(1.18,s*.87,-.03,.22,.24),(1.48,s*.78,.0,.25,.27),(1.72,s*.68,.02,.24,.26),(1.84,s*.58,.03,.19,.22)],coat,16)
    sphere("White cuff",(s*.91,-.055,1.045),(.20,.22,.105),shirt,16,10)
    sphere("Closed hand",(s*.92,-.08,.92),(.20,.20,.17),hide,16,10)
    for k in (-1,0,1):sphere("Knuckle",(s*(.92+k*.10),-.237,.94),(.065,.045,.065),hide,12,8)

# Fuse the head and muzzle into one continuous sculpted low-resolution surface.
head=sphere("Head",(0,0,2.47),(.76,.45,.58),hide,24,16)
snout=sphere("Muzzle volume",(0,-.36,2.36),(.51,.34,.255),hide,24,14)
bpy.ops.object.select_all(action="DESELECT");head.select_set(True);snout.select_set(True);bpy.context.view_layer.objects.active=head;bpy.ops.object.join()
rem=head.modifiers.new("Unify head","REMESH");rem.mode="VOXEL";rem.voxel_size=.055;rem.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=rem.name)
dec=head.modifiers.new("Head low topology","DECIMATE");dec.ratio=.42;bpy.ops.object.modifier_apply(modifier=dec.name)
for f in head.data.polygons:f.use_smooth=True
head.name="Unified buffalo head"

for s in (-1,1):
    e=sphere("Outer ear",(s*.76,.02,2.53),(.30,.15,.17),hide,16,10);e.rotation_euler[1]=s*-.20
    sphere("Inner ear",(s*.80,-.115,2.54),(.20,.03,.10),ear,16,10)
    horn_mesh(s)
    sphere("Eye",(s*.32,-.407,2.64),(.135,.075,.125),eye,18,10)
    sphere("Iris",(s*.32,-.472,2.63),(.075,.032,.079),iris,16,10)
    sphere("Pupil",(s*.32,-.499,2.63),(.038,.02,.052),dark,12,8)
    sphere("Eye glint",(s*.30,-.517,2.67),(.018,.01,.02),eye,10,6)
    brow=sphere("Angry brow",(s*.32,-.46,2.77),(.20,.065,.045),hair,16,8);brow.rotation_euler[1]=s*-.38
    nose=sphere("Nostril",(s*.20,-.678,2.43),(.075,.025,.078),dark,16,8);nose.rotation_euler[1]=s*.25
sphere("Nose front",(0,-.61,2.41),(.41,.13,.18),muzzle,24,12)
# Put nostrils in front of the nose pad.
for o in bpy.context.scene.objects:
    if o.name.startswith("Nostril"):o.location.y=-.737
panel("Curved smile",[(-.28,-.62,2.22),(-.15,-.635,2.17),(0,-.645,2.15),(.15,-.635,2.17),(.28,-.62,2.22),(.21,-.62,2.10),(0,-.64,2.055),(-.21,-.62,2.10)],mouth)
panel("Smile teeth",[(-.19,-.645,2.16),(0,-.66,2.135),(.19,-.645,2.16),(.15,-.645,2.12),(0,-.66,2.10),(-.15,-.645,2.12)],tooth)
panel("Tongue",[(-.12,-.648,2.095),(0,-.66,2.105),(.12,-.648,2.095),(0,-.66,2.075)],tongue)
for o in bpy.context.scene.objects:
    if o.name in ("Curved smile","Smile teeth","Tongue"):o.location.z+=.13
sphere("Hair cap",(0,.03,2.97),(.52,.34,.15),hair,20,10)
for s in (-1,1):
    lock=sphere("Swept hair",(s*.19,-.23,3.0),(.24,.15,.09),hair,16,8);lock.rotation_euler[1]=s*-.3

# Shirt and custom lapel surfaces sit on the jacket front.
panel("Shirt front",[(-.24,-.408,1.91),(.24,-.408,1.91),(.13,-.438,1.24),(-.13,-.438,1.24)],shirt)
for s in (-1,1):
    panel("Jacket front panel",[(s*.16,-.44,1.28),(s*.20,-.44,1.15),(s*.61,-.32,1.13),(s*.67,-.30,1.42),(s*.59,-.31,1.70),(s*.42,-.38,1.91),(s*.30,-.42,1.85)],coat)
    panel("Suit lapel",[(s*.09,-.455,1.94),(s*.36,-.405,1.91),(s*.51,-.385,1.72),(s*.39,-.435,1.67),(s*.46,-.405,1.59),(s*.13,-.46,1.30),(s*.20,-.47,1.68)],lapel)
    panel("Shirt collar",[(s*.035,-.47,1.93),(s*.20,-.46,1.95),(s*.29,-.46,1.80),(s*.16,-.48,1.72)],shirt)
    panel("Pocket flap",[(s*.32,-.397,1.26),(s*.58,-.36,1.27),(s*.58,-.36,1.19),(s*.32,-.40,1.18)],lapel)
    sphere("Coat button",(s*.11,-.455,1.20),(.025,.018,.025),dark,10,6)
for z in (1.38,1.58,1.78):sphere("Shirt button",(0,-.455,z),(.015,.012,.015),dark,10,6)

# Drape the separate clothing pieces over the jacket surface, preserving a small
# layered offset for the shirt, front panels, lapels, collars, and pockets.
body=bpy.data.objects["Jacket"]
bvh=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get())
offsets={"Jacket front panel":.007,"Shirt front":.014,"Suit lapel":.025,"Pocket flap":.027,"Shirt collar":.036}
fit_report=[]
for obj in list(bpy.context.scene.objects):
    base_name=obj.name.rsplit(".",1)[0] if obj.name.rsplit(".",1)[-1].isdigit() else obj.name
    if base_name not in offsets:continue
    bm=bmesh.new();bm.from_mesh(obj.data)
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    bmesh.ops.subdivide_edges(bm,edges=list(bm.edges),cuts=3,use_grid_fill=True)
    bm.to_mesh(obj.data);bm.free();obj.data.update()
    failed=0;max_error=0
    for v in obj.data.vertices:
        hit,normal,index,distance=bvh.ray_cast(Vector((v.co.x,-3,v.co.z)),Vector((0,1,0)),6)
        if hit is None:
            failed+=1
            hit,normal,index,distance=bvh.find_nearest(Vector((v.co.x,-.4,v.co.z)))
        if hit is None:raise RuntimeError("No jacket surface for "+obj.name)
        v.co.y=hit.y-offsets[base_name]
        max_error=max(max_error,abs((hit.y-v.co.y)-offsets[base_name]))
    for modifier in obj.modifiers:
        if modifier.type=="SOLIDIFY":modifier.thickness=.004
        if modifier.type=="BEVEL":modifier.width=.003
    for polygon in obj.data.polygons:polygon.use_smooth=True
    obj.data.update()
    fit_report.append("%s vertices=%d ray_misses=%d desired_offset=%.3f max_error=%.6f"%(obj.name,len(obj.data.vertices),failed,offsets[base_name],max_error))
for obj in bpy.context.scene.objects:
    if obj.name.startswith("Shirt button") or obj.name.startswith("Coat button"):
        hit,normal,index,distance=bvh.ray_cast(Vector((obj.location.x,-3,obj.location.z)),Vector((0,1,0)),6)
        if hit is None:raise RuntimeError("No jacket surface for "+obj.name)
        offset=.024 if obj.name.startswith("Shirt") else .021
        obj.location.y=hit.y-offset
        fit_report.append("%s center_offset=%.3f"%(obj.name,offset))
with open(os.path.join(out,"cloth_fit.txt"),"w",encoding="utf8") as f:f.write("\n".join(fit_report)+"\n")

asset=[o for o in bpy.context.scene.objects if o.type=="MESH"]
for o in asset:o.data.calc_loop_triangles()
tris=sum(len(o.data.loop_triangles) for o in asset)
bpy.ops.object.select_all(action="DESELECT")
for o in asset:o.select_set(True)
bpy.context.view_layer.objects.active=asset[0]
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH"},apply_scale_options="FBX_SCALE_ALL",axis_forward="-Z",axis_up="Y")

world=bpy.data.worlds.new("Preview World");bpy.context.scene.world=world;world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.data.energy=900;light.data.shape="DISK";light.data.size=7
bpy.ops.object.camera_add(location=(5,-8,5));cam=bpy.context.object;target=Vector((0,0,1.6));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=4.8
scene=bpy.context.scene;scene.camera=cam;scene.render.engine="CYCLES";scene.cycles.samples=24;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX"
scene.render.filepath=os.path.join(out,"three_quarter.png");bpy.ops.render.render(write_still=True)
cam.location=(0,-5.6,8);cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();scene.render.filepath=os.path.join(out,"top_down.png");bpy.ops.render.render(write_still=True)
with open(os.path.join(out,"stats.txt"),"w",encoding="utf8") as f:f.write("base_triangles=%d\nmesh_objects=%d\nmaterials=%d\nrig=none\n"%(tris,len(asset),len({m.name for o in asset for m in o.data.materials if m})))
print("DIRECT LOW MODEL",tris,len(asset))







