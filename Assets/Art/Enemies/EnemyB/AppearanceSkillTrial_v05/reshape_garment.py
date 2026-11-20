import bpy, math, os
from mathutils import Vector
folder = os.path.dirname(os.path.abspath(__file__))
scene = bpy.context.scene
rig = bpy.data.objects.get('BuffaloJump_Trial_Rig')
if not rig: raise RuntimeError('Original rig missing')
scene.frame_set(1)
# Shape each existing weighted garment mesh, retaining the bone and animation data.
for name in ('Jacket', 'L suit sleeve', 'R suit sleeve'):
    obj = bpy.data.objects.get(name)
    if not obj: raise RuntimeError('Missing ' + name)
    inverse = obj.matrix_world.inverted_safe()
    for vert in obj.data.vertices:
        p = obj.matrix_world @ vert.co
        if name == 'Jacket':
            waist = math.exp(-((p.z-1.12)/.24)**2)
            chest = math.exp(-((p.z-1.64)/.34)**2)
            p.x *= 1 - .055*waist + .025*chest
            p.y *= 1 - .025*waist
        else:
            upper = max(0, min(1, (p.z-1.30)/.5))
            side = -1 if name.startswith('L') else 1
            p.x += side*.035*upper
            p.y *= 1 + .05*upper
        vert.co = inverse @ p
    obj.data.update()
camera=scene.camera
camera.location=(4,-7.5,4)
camera.rotation_euler=(Vector((0,0,1.55))-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=4.5
scene.render.resolution_x=scene.render.resolution_y=800
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Buffalo_Clothing_Trial_v05.blend'))
for frame,name in ((1,'standing.png'),(19,'jump.png'),(41,'landing.png')):
    scene.frame_set(frame);scene.render.filepath=os.path.join(folder,name);bpy.ops.render.render(write_still=True)
print('SAVED',len(bpy.data.actions),'actions')
