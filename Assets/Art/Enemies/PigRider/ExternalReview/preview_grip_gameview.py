import bpy,math
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent;out=root/'grip_gameview_review';out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_motion_repaired_v02/Pig_Grip_Motion_Repaired_v02.blend'))
s=bpy.context.scene;cam=s.camera;s.render.resolution_x=s.render.resolution_y=640;s.cycles.samples=16
target=Vector((0,0,1.1));cam.data.type='ORTHO';cam.data.ortho_scale=3.0
for heading in (0,90,180,270):
 angle=math.radians(heading);offset=Vector((-math.cos(angle)*4,math.sin(angle)*4,4*math.tan(math.radians(55))))
 cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
 for frame,name in [(1,'open'),(19,'transition'),(26,'grip')]:
  s.frame_set(frame);s.render.filepath=str(out/f'{heading:03d}_{name}.png');bpy.ops.render.render(write_still=True)
print('DONE_GAMEVIEW',flush=True)
