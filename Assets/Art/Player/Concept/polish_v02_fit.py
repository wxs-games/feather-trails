import bpy,os,json
from mathutils import Vector
scene=bpy.context.scene;folder=CONCEPT_OUTPUT_DIR
for o in scene.objects:
    if o.name.startswith('Flat_CanvasStrap_'):
        x=o.data.vertices[0].co.x+.048
        centers=[(x,-.505,1.27),(x,-.495,1.43),(x,-.39,1.60),(x,-.26,1.77),(x,-.02,1.86),(x,.26,1.77),(x,.39,1.60),(x,.44,1.28)]
        for i,(cx,cy,cz) in enumerate(centers):
            o.data.vertices[i*2].co=(cx-.048,cy,cz);o.data.vertices[i*2+1].co=(cx+.048,cy,cz)
    if o.name.startswith('Strap_EdgeStitch'):
        x=o.data.splines[0].bezier_points[0].co.x
        for p,(_,y,z) in zip(o.data.splines[0].bezier_points,[(x,-.505,1.27),(x,-.495,1.43),(x,-.39,1.60),(x,-.26,1.77)]):p.co=(x,y-.017,z)
    if o.name.startswith('Continuous_WebbedFoot_'):
        for v in o.data.vertices:v.co.z=.035+(v.co.z-.035)*.7
        bevel=o.modifiers.get('Rounded webbing');bevel.segments=6
        smooth=o.modifiers.new('Soft organic feet','SUBSURF');smooth.levels=2
    if o.name.startswith('Webbing_Ridge'):
        for p in o.data.splines[0].bezier_points:p.co.z=.035+(p.co.z-.035)*.7
cam=scene.camera
def aim():cam.rotation_euler=(Vector((0,0,1.42))-cam.location).to_track_quat('-Z','Y').to_euler()
def render():
    cam.location=(4,-7,4.2);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png');bpy.ops.render.render(write_still=True)
    cam.location=(0,-8,3.1);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Front.png');bpy.ops.render.render(write_still=True)
    cam.location=(4,-7,4.2);aim();scene.render.filepath=os.path.join(folder,'Player_Goose_v02_Beauty.png')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Player_Goose_Concept_v02.blend'))
    with open(os.path.join(folder,'v02_fit_complete.json'),'w') as f:json.dump({'straps':'continuous over shoulder','feet':'rounded thin webbed shape'},f)
    return None
bpy.app.timers.register(render,first_interval=1)
print('Shoulder fit and webbed foot silhouette refined; final previews queued.')
