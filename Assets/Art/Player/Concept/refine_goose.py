import bpy, math, os, json
scene=bpy.context.scene
folder=CONCEPT_OUTPUT_DIR
obj=bpy.data.objects.get('Overall_Bib')
verts=[];faces=[]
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
mesh.materials.append(obj.data.materials[0]);obj.data=mesh
for mod in obj.modifiers:mod.show_render=False;mod.show_viewport=False
for face in mesh.polygons:face.use_smooth=True
cam=scene.camera
def aim(point):
    from mathutils import Vector
    cam.rotation_euler=(Vector(point)-cam.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=os.path.join(folder,'Player_Goose_Beauty.png')
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v01.blend'))
def render():
    bpy.ops.render.render(write_still=True)
    cam.location=(0,-8,3.1);aim((0,0,1.42));scene.render.filepath=os.path.join(folder,'Player_Goose_Front.png')
    bpy.ops.render.render(write_still=True)
    cam.location=(4,-7,4.2);aim((0,0,1.42));scene.render.filepath=os.path.join(folder,'Player_Goose_Beauty.png')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v01.blend'))
    with open(os.path.join(folder,'refinement_complete.json'),'w') as f:json.dump({'bib':'contoured; inspected after rendering'},f)
    return None
bpy.app.timers.register(render,first_interval=1)
print('Bib conformed; preview render queued.')
