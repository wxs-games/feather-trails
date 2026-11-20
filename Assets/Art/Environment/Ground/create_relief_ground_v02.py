import bpy, os, math
from mathutils import Vector

root=os.path.dirname(os.path.abspath(__file__))
blend=os.path.join(root,'env_ch01_ground_relief_v02.blend')
fbx=os.path.join(root,'env_ch01_ground_relief_v02.fbx')
preview=os.path.join(root,'env_ch01_ground_relief_v02_preview.png')
if any(os.path.exists(p) for p in (blend,fbx,preview)): raise RuntimeError('Output already exists')
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
grass=bpy.data.materials.new('Grass'); grass.diffuse_color=(.20,.43,.17,1); grass.use_nodes=True
nodes=grass.node_tree.nodes; tex=nodes.new('ShaderNodeTexImage'); tex.image=bpy.data.images.load(os.path.join(root,'env_ch01_grass_tile_v01_albedo.png')); grass.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
soil=bpy.data.materials.new('Soil'); soil.diffuse_color=(.24,.15,.07,1); soil.use_nodes=True;soil.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=soil.diffuse_color
N=24; verts=[]; faces=[]
for j in range(N+1):
    for i in range(N+1):
        x=i/N*10-5; y=j/N*10-5; u=i/N; v=j/N
        h=.12*math.sin(2*math.pi*u)*math.sin(2*math.pi*v)+.04*math.sin(4*math.pi*u)*math.sin(2*math.pi*v)
        verts.append((x,y,h))
for j in range(N):
    for i in range(N):
        a=j*(N+1)+i; faces.append((a,a+1,a+N+2,a+N+1))
top_count=len(faces)
perim=([i for i in range(N+1)] + [j*(N+1)+N for j in range(1,N+1)] + [N*(N+1)+i for i in range(N-1,-1,-1)] + [j*(N+1) for j in range(N-1,0,-1)])
bottom=[]
for a in perim:
    x,y,_=verts[a]; bottom.append(len(verts));verts.append((x,y,-.8))
for k,a in enumerate(perim):
    kn=(k+1)%len(perim);faces.append((a,bottom[k],bottom[kn],perim[kn]))
faces.append(tuple(reversed(bottom)))
mesh=bpy.data.meshes.new('GroundReliefMesh');mesh.from_pydata(verts,[],faces);mesh.update()
obj=bpy.data.objects.new('env_ch01_ground_relief_v02',mesh);bpy.context.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
mesh.materials.append(grass);mesh.materials.append(soil)
uv=mesh.uv_layers.new(name='UVMap')
for p in mesh.polygons:
    p.material_index=0 if p.index<top_count else 1
    for loop_index in p.loop_indices:
        co=mesh.vertices[mesh.loops[loop_index].vertex_index].co; uv.data[loop_index].uv=((co.x+5)/10,(co.y+5)/10)
tex.image.pack();bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True)
bpy.ops.object.light_add(type='AREA',location=(-4,-6,13));bpy.context.object.data.energy=2100;bpy.context.object.data.size=7
bpy.ops.object.camera_add(location=(15,-21,15));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,-.1))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=16
scene=bpy.context.scene;scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=32;scene.render.resolution_x=1200;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.world.color=(.35,.35,.35);scene.render.filepath=preview;scene.render.image_settings.file_format='PNG';bpy.ops.render.render(write_still=True)
print('GROUND_RELIEF_DONE vertices=',len(verts),'faces=',len(faces),'height_range=-0.8..0.16')
