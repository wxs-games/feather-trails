import bpy, math, os
root=os.path.dirname(os.path.abspath(__file__))
blend=os.path.join(root,'env_ch01_ground_field_v03.blend'); fbx=os.path.join(root,'env_ch01_ground_field_v03.fbx')
if os.path.exists(blend) or os.path.exists(fbx): raise RuntimeError('Output already exists')
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
grass=bpy.data.materials.new('Grass');grass.use_nodes=True
image=bpy.data.images.load(os.path.join(root,'env_ch01_grass_tile_v01_albedo.png'));image.pack();tex=grass.node_tree.nodes.new('ShaderNodeTexImage');tex.image=image;grass.node_tree.links.new(tex.outputs['Color'],grass.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
soil=bpy.data.materials.new('Soil');soil.diffuse_color=(.24,.15,.07,1);soil.use_nodes=True;soil.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=soil.diffuse_color
n=160;vertices=[];faces=[]
for j in range(n+1):
    for i in range(n+1):
        x=i*200/n-100;y=j*200/n-100;u=i/8;v=j/8
        h=.12*math.sin(2*math.pi*u)*math.sin(2*math.pi*v)+.04*math.sin(4*math.pi*u)*math.sin(2*math.pi*v)
        vertices.append((x,y,h))
for j in range(n):
    for i in range(n):
        a=j*(n+1)+i;faces.append((a,a+1,a+n+2,a+n+1))
top=len(faces)
perimeter=([i for i in range(n+1)]+[j*(n+1)+n for j in range(1,n+1)]+[n*(n+1)+i for i in range(n-1,-1,-1)]+[j*(n+1) for j in range(n-1,0,-1)])
bottom=[]
for a in perimeter:
    x,y,_=vertices[a];bottom.append(len(vertices));vertices.append((x,y,-.8))
for k,a in enumerate(perimeter):
    kn=(k+1)%len(perimeter);faces.append((a,bottom[k],bottom[kn],perimeter[kn]))
mesh=bpy.data.meshes.new('GroundFieldMesh');mesh.from_pydata(vertices,[],faces);mesh.update();mesh.materials.append(grass);mesh.materials.append(soil)
uv=mesh.uv_layers.new(name='UVMap')
for poly in mesh.polygons:
    poly.material_index=0 if poly.index<top else 1
    for li in poly.loop_indices:
        co=mesh.vertices[mesh.loops[li].vertex_index].co;uv.data[li].uv=((co.x+100)/10,(co.y+100)/10)
obj=bpy.data.objects.new('env_ch01_ground_field_v03',mesh);bpy.context.collection.objects.link(obj);bpy.context.view_layer.objects.active=obj;obj.select_set(True)
bpy.ops.wm.save_as_mainfile(filepath=blend);bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True)
print('GROUND_FIELD_DONE vertices=',len(vertices),'quads=',len(faces))
