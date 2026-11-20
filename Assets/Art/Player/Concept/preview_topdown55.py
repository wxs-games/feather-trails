import bpy,math,os,json
from mathutils import Vector
folder=CONCEPT_OUTPUT_DIR
source=bpy.context.scene
if source.name!='Goose_Polished_v02':
    source=bpy.data.scenes.get('Goose_Polished_v02')
if source is None:raise RuntimeError('Open the V02 sample before rendering previews.')
scene=bpy.data.scenes.new('Preview_55deg_Only')
for obj in source.objects:
    if obj.type!='CAMERA':scene.collection.objects.link(obj)
scene.world=source.world
camera=bpy.data.objects.new('Validation55_Camera',bpy.data.cameras.new('Validation55_Camera'))
scene.collection.objects.link(camera);scene.camera=camera
target=Vector((0,0,1.30));distance=9;angle=math.radians(55)
camera.location=target+Vector((0,-distance*math.cos(angle),distance*math.sin(angle)))
camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
camera.data.type='ORTHO';camera.data.ortho_scale=3.65
scene.render.engine='CYCLES';scene.cycles.samples=64;scene.cycles.use_denoising=True
scene.view_settings.view_transform=source.view_settings.view_transform
scene.view_settings.exposure=source.view_settings.exposure
scene.render.image_settings.file_format='PNG';scene.render.resolution_percentage=100
def render():
    for size,label in [(1100,'Large'),(160,'160px'),(80,'80px')]:
        scene.render.resolution_x=size;scene.render.resolution_y=size
        scene.render.filepath=os.path.join(folder,'Player_Goose_55deg_'+label+'.png')
        bpy.ops.render.render(write_still=True,scene=scene.name)
    record={'source_scene':source.name,'elevation_above_horizon_deg':55,'unity_pitch_deg':55,'projection':'orthographic close-up for silhouette testing; not Unity gameplay capture','render_canvas_px':[1100,160,80],'model_modified':False,'source_blend_saved':False,'files':['Player_Goose_55deg_Large.png','Player_Goose_55deg_160px.png','Player_Goose_55deg_80px.png']}
    with open(os.path.join(folder,'topdown55_complete.json'),'w',encoding='utf-8') as f:json.dump(record,f,indent=2)
    return None
bpy.app.timers.register(render,first_interval=1)
print('55-degree preview scene created; model and original camera preserved. Three renders queued.')
