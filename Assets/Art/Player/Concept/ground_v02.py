import bpy,os,json
from mathutils import Vector
scene=bpy.context.scene;folder=CONCEPT_OUTPUT_DIR
depsgraph=bpy.context.evaluated_depsgraph_get()
for obj in scene.objects:
    if obj.name.startswith('Continuous_WebbedFoot_'):
        evaluated=obj.evaluated_get(depsgraph)
        bottom=min((evaluated.matrix_world@Vector(corner)).z for corner in evaluated.bound_box)
        obj.location.z+=-.03-bottom
    if obj.name.split('.')[0] in {'Leg_-1','Leg_1'}:
        obj.location.z=.30;obj.scale.z=.29
    if obj.name.startswith('Webbing_Ridge'):obj.location.z-=.07
cam=scene.camera
def aim():cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
def render():
    cam.location=(4,-7,4.2);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png');bpy.ops.render.render(write_still=True)
    cam.location=(0,-8,3.1);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Front.png');bpy.ops.render.render(write_still=True)
    cam.location=(4,-7,4.2);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v02.blend'))
    with open(os.path.join(folder,'v02_final_complete.json'),'w') as f:json.dump({'contact':'evaluated feet aligned to plinth top -0.03','renders':2},f)
    return None
bpy.app.timers.register(render,first_interval=1)
print('Ground contact aligned; final render queued.')
