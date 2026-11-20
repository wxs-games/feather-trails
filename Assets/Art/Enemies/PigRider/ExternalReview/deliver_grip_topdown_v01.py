"""Game-angle visual acceptance; source geometry intersections are not claimed eliminated."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root/'grip_topdown_v01';dest=out/'Pig_Grip_Topdown_v01.blend'
if dest.exists():raise RuntimeError('Output exists')
out.mkdir(exist_ok=True);(out/'frames').mkdir(exist_ok=True);(out/'angles').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_motion_repaired_v02/Pig_Grip_Motion_Repaired_v02.blend'))
s=bpy.context.scene;inspect=s.camera;inspect.name='Inspection_55deg_Enlarged'
inspect.data.type='ORTHO';inspect.data.ortho_scale=3.0
target=Vector((0,0,1.1))
def heading(degrees):
 a=math.radians(degrees);inspect.location=target+Vector((-4*math.cos(a),4*math.sin(a),4*math.tan(math.radians(55))))
 inspect.rotation_euler=(target-inspect.location).to_track_quat('-Z','Y').to_euler();s.camera=inspect

# Full portrait camera uses the saved Gameplay camera configuration and vertical FOV.
camera_data=bpy.data.cameras.new('Gameplay_55deg_1080x1920');game=bpy.data.objects.new('Gameplay_55deg_1080x1920',camera_data);s.collection.objects.link(game)
game.location=(-19/math.tan(math.radians(55)),0,19);game.rotation_euler=(-game.location).to_track_quat('-Z','Y').to_euler()
game.data.type='PERSP';game.data.sensor_fit='VERTICAL';game.data.sensor_height=24;game.data.lens=24/(2*math.tan(math.radians(60)/2));game.data.clip_start=.3;game.data.clip_end=1000
s.render.resolution_x=1080;s.render.resolution_y=1920;s.render.resolution_percentage=100;s.cycles.samples=16;s.frame_set(26);s.camera=game
s.render.filepath=str(out/'gameplay_portrait.png');bpy.ops.render.render(write_still=True)

# Enlarged views make an otherwise small mobile character reviewable in chat.
s.render.resolution_x=s.render.resolution_y=512;s.cycles.samples=12
for degrees in range(0,360,45):
 heading(degrees)
 for frame,name in [(1,'open'),(19,'transition'),(26,'grip')]:
  s.frame_set(frame);s.render.filepath=str(out/'angles'/f'{degrees:03d}_{name}.png');bpy.ops.render.render(write_still=True)
heading(0)
for number,frame in enumerate(range(1,62,2)):
 s.frame_set(frame);s.render.filepath=str(out/'frames'/f'{number:04d}.png');bpy.ops.render.render(write_still=True)
heading(0);s.frame_set(26)
for area in bpy.context.screen.areas:
 if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA';area.spaces.active.shading.type='MATERIAL'
bpy.ops.wm.save_as_mainfile(filepath=str(dest))
manifest={'acceptance':'No visible clipping at the game top-down viewing angle; per user clarification.',
 'source':'grip_motion_repaired_v02/Pig_Grip_Motion_Repaired_v02.blend','triangles':7714,'bones':29,
 'game_camera_source':'Assets/Settings/Gameplay_CameraConfig.asset + Assets/Scenes/Gameplay.unity',
 'camera':{'elevation_degrees':55,'height':19,'vertical_fov_degrees':60,'portrait_resolution':[1080,1920]},
 'enlarged_views':{'projection':'orthographic inspection','headings_degrees':list(range(0,360,45)),'frames':[1,19,26]},
 'animation':{'source_fps':30,'source_frames':[1,61],'render_step':2,'preview_fps':15},
 'limitations':['Blender preview matching saved camera settings; Unity runtime integration not performed.',
 'Enlarged inspection views use orthographic projection; gameplay_portrait.png uses matching perspective camera.',
 'Close-up geometry/contact limitations from source motion_validation.json remain. This is visual acceptance from top-down only.']}
(out/'preview_manifest.json').write_text(json.dumps(manifest,indent=2))
print('DELIVERED',str(dest),flush=True)
