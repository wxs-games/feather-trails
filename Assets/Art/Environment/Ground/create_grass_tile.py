import bpy, math, os, random
from mathutils import Vector

root = os.path.dirname(os.path.abspath(__file__))
blend = os.path.join(root, 'env_ch01_grass_tile_v01.blend')
fbx = os.path.join(root, 'env_ch01_grass_tile_v01.fbx')
texture = os.path.join(root, 'env_ch01_grass_tile_v01_albedo.png')
preview = os.path.join(root, 'env_ch01_grass_tile_v01_preview.png')
if any(os.path.exists(p) for p in (blend, fbx, texture, preview)):
    raise RuntimeError('Output already exists; refusing overwrite')
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)

# A periodic painted pattern avoids hard boundaries when the 10m tile repeats.
size = 512
random.seed(20261103)
patches = [(random.random(), random.random(), random.uniform(.035,.12), random.uniform(-.045,.045)) for _ in range(42)]
strokes = [(random.random(), random.random(), random.uniform(.002,.005), random.uniform(.008,.018), random.uniform(-.075,.075)) for _ in range(110)]
pixels=[]
for y in range(size):
    v=(y+.5)/size
    for x in range(size):
        u=(x+.5)/size
        value=.018*math.sin(2*math.pi*(u*2+v)) + .014*math.sin(2*math.pi*(v*3-u))
        for px,py,r,a in patches:
            dx=abs(u-px); dx=min(dx,1-dx); dy=abs(v-py); dy=min(dy,1-dy)
            value+=a*math.exp(-(dx*dx+dy*dy)/(r*r))
        for px,py,rx,ry,a in strokes:
            dx=abs(u-px); dx=min(dx,1-dx); dy=abs(v-py); dy=min(dy,1-dy)
            if dx<rx and dy<ry: value+=a*(1-dx/rx)*(1-dy/ry)
        pixels.extend((max(0,min(1,.22+value)),max(0,min(1,.43+value)),max(0,min(1,.21+value*.7)),1))
img=bpy.data.images.new('env_ch01_grass_albedo',width=size,height=size,alpha=True)
img.pixels.foreach_set(pixels); img.filepath_raw=texture; img.file_format='PNG'; img.save(); img.pack()
mat=bpy.data.materials.new('env_ch01_grass_Mat'); mat.diffuse_color=(.22,.43,.21,1); mat.use_nodes=True
nodes=mat.node_tree.nodes; shader=nodes.get('Principled BSDF'); shader.inputs['Roughness'].default_value=.9
tex=nodes.new('ShaderNodeTexImage'); tex.image=img; mat.node_tree.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,0)); ground=bpy.context.object; ground.name='env_ch01_grass_tile_v01'; ground.data.materials.append(mat)
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',apply_unit_scale=True,path_mode='AUTO')
# Render a presentation preview without adding presentation objects to exported geometry.
for x in (-10,0,10):
    for y in (-10,0,10):
        if x or y:
            obj=ground.copy(); obj.data=ground.data; bpy.context.collection.objects.link(obj); obj.location=(x,y,0)
bpy.ops.object.light_add(type='AREA',location=(0,-2,14)); bpy.context.object.data.energy=1700; bpy.context.object.data.shape='DISK'; bpy.context.object.data.size=16
bpy.ops.object.camera_add(location=(12,-18,18)); cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); cam.data.type='ORTHO'; cam.data.ortho_scale=25
scene=bpy.context.scene; scene.camera=cam; scene.render.engine='CYCLES'; scene.cycles.samples=16; scene.render.resolution_x=1000; scene.render.resolution_y=1000; scene.render.resolution_percentage=100
scene.world.color=(.3,.3,.3); scene.render.image_settings.file_format='PNG'; scene.render.filepath=preview
bpy.ops.render.render(write_still=True)
print('GRASS_TILE_DONE', blend, fbx, texture, preview)
