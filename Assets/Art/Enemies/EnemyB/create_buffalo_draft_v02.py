import bpy, math, os
from mathutils import Vector

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ModelDraft_v02")
os.makedirs(out, exist_ok=True)
blend = os.path.join(out, "Buffalo_EnemyB_Draft_v02.blend")
fbx = os.path.join(out, "Buffalo_EnemyB_Draft_v02.fbx")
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
def tapered_horn(side):
    verts=[]; faces=[]; n=12; steps=16
    points=[Vector((side*(.52+1.40*t-.55*t*t), -.01+.06*math.sin(t*math.pi), 2.84-.28*math.sin(t*math.pi)+.65*t*t)) for t in [j/steps for j in range(steps+1)]]
    for j,p in enumerate(points):
        tangent=(points[min(j+1,steps)]-points[max(j-1,0)]).normalized()
        normal=tangent.cross(Vector((0,1,0))).normalized(); bitangent=tangent.cross(normal).normalized()
        radius=.24*(1-j/steps)**.72+.006
        for k in range(n):
            a=2*math.pi*k/n; v=p+radius*(math.cos(a)*normal+math.sin(a)*bitangent);verts.append(v)
    for j in range(steps):
        for k in range(n):
            a=j*n+k;b=j*n+(k+1)%n;faces.append((a,b,b+n,a+n))
    faces.append(tuple(reversed(range(n))));faces.append(tuple(steps*n+k for k in range(n)))
    mesh=bpy.data.meshes.new("HornMesh");mesh.from_pydata(verts,[],faces);mesh.update()
    o=bpy.data.objects.new(("Right" if side>0 else "Left")+" Sweeping Horn",mesh);bpy.context.collection.objects.link(o);o.data.materials.append(horn)
    for f in mesh.polygons:f.use_smooth=True

oval("Jacket torso",(0,0,1.34),(.72,.43,.77),blue,28,16)
oval("Trousers hip",(0,.04,.82),(.64,.4,.42),blue)
for side in (-1,1):
    oval("Trouser leg",(side*.36,.03,.48),(.31,.32,.47),blue)
    oval("Leather shoe",(side*.36,-.18,.16),(.30,.43,.16),black)
    upper=oval("Suit sleeve",(side*.78,-.02,1.48),(.25,.28,.52),blue);upper.rotation_euler[1]=side*-.35
    oval("White cuff",(side*.94,-.10,1.12),(.20,.23,.13),shirt)
    oval("Fist",(side*.96,-.13,.98),(.22,.22,.22),skin)
    ear=oval("Buffalo ear",(side*.76,0,2.57),(.36,.18,.19),skin);ear.rotation_euler[1]=side*-.26
    ear2=oval("Inner ear",(side*.79,-.16,2.58),(.24,.03,.12),pink);ear2.rotation_euler[1]=side*-.26
    tapered_horn(side)
oval("Head",(0,-.03,2.52),(.77,.46,.64),skin,28,16)
oval("Broad muzzle",(0,-.46,2.37),(.51,.27,.31),muzzle,28,16)
for side in (-1,1):
    oval("Nostril",(side*.22,-.707,2.46),(.083,.023,.067),mouth,16,10)
    oval("Eye white",(side*.36,-.435,2.69),(.16,.08,.15),white)
    oval("Iris",(side*.36,-.505,2.68),(.087,.04,.098),iris)
    oval("Pupil",(side*.36,-.539,2.68),(.047,.022,.062),pupil,16,10)
    brow=oval("Brow",(side*.36,-.43,2.86),(.20,.09,.055),muzzle);brow.rotation_euler[1]=side*-.25
oval("Mouth",(0,-.695,2.19),(.28,.025,.085),mouth)
box("White shirt front",(0,-.401,1.62),(.48,.07,.75),shirt,.06)
for side in (-1,1):
    lapel=box("Blue lapel",(side*.25,-.46,1.66),(.17,.10,.65),blue,.04);lapel.rotation_euler[1]=side*-.40
for z in (1.44,1.64,1.84): oval("Shirt button",(0,-.45,z),(.018,.014,.018),buttons,12,8)
for side in (-1,1):
    pocket=box("Jacket pocket",(side*.44,-.376,1.21),(.26,.05,.07),blue,.02)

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

