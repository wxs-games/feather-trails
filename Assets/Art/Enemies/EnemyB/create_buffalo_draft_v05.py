import bpy, math, os
from mathutils import Vector

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ModelDraft_v05")
os.makedirs(out, exist_ok=True)
blend = os.path.join(out, "Buffalo_EnemyB_Draft_v05.blend")
fbx = os.path.join(out, "Buffalo_EnemyB_Draft_v05.fbx")
if os.path.exists(blend) or os.path.exists(fbx):
    raise RuntimeError("Draft exists; refusing overwrite")
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=.65, metallic=0):
    m = bpy.data.materials.new(name); m.diffuse_color = (*color, 1)
    m.use_nodes = True; p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1); p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metallic
    return m
blue=mat("Suit Blue",(.035,.095,.32)); shirt=mat("White Shirt",(.9,.91,.86)); skin=mat("Buffalo Charcoal",(.19,.14,.14))
muzzle=mat("Muzzle",(.11,.10,.11)); horn=mat("Horn Ivory",(.77,.64,.45)); black=mat("Black Leather",(.025,.027,.034),.3)
white=mat("Eyes White",(.93,.9,.82)); iris=mat("Eyes Brown",(.19,.08,.025)); pupil=mat("Pupil",(.012,.009,.008),.2)
pink=mat("Ear Inner",(.37,.19,.19)); mouth=mat("Mouth",(.055,.012,.014)); buttons=mat("Buttons",(.04,.045,.06),.4)
hair=mat("Hair dark brown",(.075,.042,.025)); tongue=mat("Tongue",(.55,.12,.13)); horn_band=mat("Horn ridge",(.73,.60,.42))
lapel_mat=mat("Lapel blue",(.045,.12,.36)); seam_mat=mat("Seam blue",(.018,.047,.15))
cheek_mat=mat("Cheek",(.28,.16,.15)); tooth_mat=mat("Teeth",(.88,.85,.76))

def oval(name, loc, scale, material, seg=20, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    for poly in o.data.polygons: poly.use_smooth=True
    return o
def box(name, loc, scale, material, bevel=.08):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o=bpy.context.object; o.name=name
    o.dimensions=scale; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(material); mod=o.modifiers.new("Rounded corners","BEVEL"); mod.width=bevel; mod.segments=2
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL"); return o
def cylinder_between(name, a,b,r1,r2, material, verts=16):
    a,b=Vector(a),Vector(b); d=b-a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d.length, location=(a+b)*.5)
    o=bpy.context.object;o.name=name;o.rotation_euler=d.to_track_quat("Z","Y").to_euler();o.data.materials.append(material)
    for f in o.data.polygons:f.use_smooth=True
    return o
def panel(name, points, material, thickness=.025):
    mesh=bpy.data.meshes.new(name+"Mesh");mesh.from_pydata(points,[],[tuple(range(len(points)))]);mesh.update()
    o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);o.data.materials.append(material)
    solid=o.modifiers.new("Cloth thickness","SOLIDIFY");solid.thickness=thickness
    bevel=o.modifiers.new("Soft edge","BEVEL");bevel.width=.018;bevel.segments=2
    o.modifiers.new("Weighted normals","WEIGHTED_NORMAL");return o
def seam(name, points, material, radius=.008):
    curve=bpy.data.curves.new(name+"Curve","CURVE");curve.dimensions="3D";curve.resolution_u=16
    curve.bevel_depth=radius;curve.bevel_resolution=2
    spline=curve.splines.new("BEZIER");spline.bezier_points.add(len(points)-1)
    for p,co in zip(spline.bezier_points,points):p.co=co;p.handle_left_type="AUTO";p.handle_right_type="AUTO"
    obj=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(obj);obj.data.materials.append(material)
    bpy.ops.object.select_all(action="DESELECT");bpy.context.view_layer.objects.active=obj;obj.select_set(True);bpy.ops.object.convert(target="MESH");obj.select_set(False)
    return obj
def tapered_horn(side):
    verts=[]; faces=[]; n=12; steps=16
    points=[Vector((side*(.55+1.60*t-.56*t*t), .02+.05*math.sin(t*math.pi), 2.85-.18*math.sin(t*math.pi)+.54*t*t)) for t in [j/steps for j in range(steps+1)]]
    for j,p in enumerate(points):
        tangent=(points[min(j+1,steps)]-points[max(j-1,0)]).normalized()
        normal=tangent.cross(Vector((0,1,0))).normalized(); bitangent=tangent.cross(normal).normalized()
        radius=.22*(1-j/steps)**.65+.006
        for k in range(n):
            a=2*math.pi*k/n; v=p+radius*(math.cos(a)*normal+math.sin(a)*bitangent);verts.append(v)
    for j in range(steps):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;faces.append((a,b,b+n,a+n))
    faces.append(tuple(reversed(range(n))));faces.append(tuple(steps*n+k for k in range(n)))
    mesh=bpy.data.meshes.new("HornMesh");mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(("Right" if side>0 else "Left")+" Sweeping Horn",mesh);bpy.context.collection.objects.link(o);o.data.materials.append(horn);o.data.materials.append(horn_band)
    for poly in mesh.polygons:
        if poly.index<n*steps and (poly.index//n)%4==1: poly.material_index=1
    for f in mesh.polygons:f.use_smooth=True

oval("Jacket torso",(0,0,1.34),(.72,.43,.77),blue,28,16)
oval("Trousers hip",(0,.04,.82),(.64,.4,.42),blue)
for side in (-1,1):
    oval("Trouser leg",(side*.36,.03,.48),(.31,.32,.47),blue)
    oval("Leather shoe",(side*.36,-.18,.16),(.30,.43,.16),black)
    oval("Leather shoe sole",(side*.36,-.18,.075),(.31,.44,.065),black)
    upper=oval("Suit sleeve",(side*.78,-.02,1.48),(.25,.28,.52),blue);upper.rotation_euler[1]=side*-.35
    oval("White cuff",(side*.94,-.10,1.12),(.20,.23,.13),shirt)
    oval("Fist",(side*.96,-.13,.98),(.22,.22,.22),skin)
    ear=oval("Buffalo ear",(side*.76,0,2.57),(.36,.18,.19),skin);ear.rotation_euler[1]=side*-.26
    ear2=oval("Inner ear",(side*.79,-.16,2.58),(.24,.03,.12),pink);ear2.rotation_euler[1]=side*-.26
    tapered_horn(side)
oval("Head",(0,-.03,2.52),(.77,.46,.64),skin,28,16)
oval("Hair cap",(0,.03,3.02),(.55,.37,.18),hair,24,14)
for side in (-1,1):
    tuft=oval("Swept hair lock",(side*.22,-.23,3.04),(.28,.18,.12),hair,20,12);tuft.rotation_euler[1]=side*-.30
oval("Broad muzzle",(0,-.46,2.39),(.49,.27,.27),muzzle,28,16)
for side in (-1,1):
    nostril=oval("Nostril",(side*.22,-.704,2.45),(.075,.018,.09),mouth,16,10);nostril.rotation_euler[1]=side*.32
    cheek=oval("Cheek contour",(side*.53,-.36,2.38),(.22,.12,.16),cheek_mat);cheek.rotation_euler[1]=side*-.20
    oval("Eye white",(side*.36,-.435,2.69),(.16,.08,.15),white)
    oval("Iris",(side*.36,-.505,2.68),(.087,.04,.098),iris)
    oval("Pupil",(side*.36,-.539,2.68),(.047,.022,.062),pupil,16,10)
    brow=oval("Brow",(side*.36,-.50,2.84),(.21,.07,.055),hair);brow.rotation_euler[1]=side*-.22
    oval("Eye glint",(side*.33,-.563,2.72),(.021,.011,.024),white,12,8)
oval("Open smile",(0,-.665,2.16),(.34,.065,.145),mouth,24,12)
oval("Lower smile tongue",(0,-.724,2.105),(.19,.018,.045),tongue,20,10)
oval("Smile teeth",(0,-.722,2.19),(.23,.018,.04),tooth_mat,20,10)
seam("Smile lower lip",[(-.29,-.675,2.13),(0,-.74,2.02),(.29,-.675,2.13)],skin,.028)


box("White shirt front",(0,-.425,1.63),(.49,.06,.78),shirt,.04)
for side in (-1,1):
    panel("Tailored lapel",[(side*.13,-.475,1.98),(side*.41,-.435,1.96),(side*.54,-.43,1.74),(side*.40,-.46,1.71),(side*.43,-.43,1.60),(side*.10,-.47,1.34),(side*.22,-.48,1.72)],lapel_mat)
    panel("White shirt collar",[(side*.05,-.50,1.97),(side*.21,-.49,1.99),(side*.32,-.48,1.81),(side*.18,-.505,1.73)],shirt,.012)
for z in (1.44,1.64,1.84): oval("Shirt button",(0,-.45,z),(.018,.014,.018),buttons,12,8)
for side in (-1,1):
    pocket=box("Jacket pocket flap",(side*.45,-.39,1.22),(.26,.055,.085),lapel_mat,.025)
    seam("Pocket seam",[(side*.31,-.414,1.18),(side*.45,-.437,1.17),(side*.57,-.40,1.18)],seam_mat,.008)
    oval("Jacket button",(side*.09,-.48,1.29),(.035,.022,.035),buttons,12,8)

    for k in (-1,0,1):
        knuckle=oval("Knuckle",(side*(.96+k*.11),-.30,1.01),(.072,.065,.075),skin,12,8)
seam("Jacket hem",[(-.58,-.28,.97),(0,-.43,.91),(.58,-.28,.97)],seam_mat,.018)

asset_objects=list(bpy.context.scene.objects)
for o in asset_objects:o.select_set(True)
bpy.context.view_layer.objects.active=asset_objects[0]
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_ALL", axis_forward="-Z", axis_up="Y")

world=bpy.context.scene.world;world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA", location=(4,-6,8)); light=bpy.context.object;light.data.energy=900;light.data.shape="DISK";light.data.size=7
bpy.ops.object.camera_add(location=(5,-8,5));camera=bpy.context.object;target=Vector((0,0,1.65));camera.rotation_euler=(target-camera.location).to_track_quat("-Z","Y").to_euler();camera.data.type="ORTHO";camera.data.ortho_scale=4.6
scene=bpy.context.scene;scene.camera=camera;scene.render.engine="CYCLES";scene.cycles.samples=24
scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.render.film_transparent=False
scene.view_settings.view_transform="AgX";scene.render.filepath=os.path.join(out,"Buffalo_Draft_ThreeQuarter.png");bpy.ops.render.render(write_still=True)
tri=sum(len(o.data.loop_triangles) for o in asset_objects if o.type=="MESH")
for o in asset_objects:
    if o.type=="MESH":o.data.calc_loop_triangles()
tri=sum(len(o.data.loop_triangles) for o in asset_objects if o.type=="MESH")
with open(os.path.join(out,"model_stats.txt"),"w",encoding="utf-8") as f:f.write("mesh_objects=%d\nbase_triangles=%d\nrig=none\nanimation=none\n"%(len(asset_objects),tri))
print("OUTPUT",out,"TRIANGLES",tri)




