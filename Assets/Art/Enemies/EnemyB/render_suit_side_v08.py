import bpy, os
from mathutils import Vector
root=os.path.dirname(os.path.abspath(__file__));out=os.path.join(root,"DirectGameModel_v08")
bpy.ops.wm.open_mainfile(filepath=os.path.join(out,"Buffalo_DirectGame_v08.blend"))
world=bpy.data.worlds.new("Side review");bpy.context.scene.world=world;world.color=(.65,.65,.65)
bpy.ops.object.light_add(type="AREA",location=(4,-6,8));light=bpy.context.object;light.data.energy=900;light.data.size=7
bpy.ops.object.camera_add(location=(6,-1.5,2.6));cam=bpy.context.object;target=Vector((0,0,1.5));cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=4
scene=bpy.context.scene;scene.camera=cam;scene.render.engine="CYCLES";scene.cycles.samples=24;scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="AgX";scene.render.filepath=os.path.join(out,"side.png");bpy.ops.render.render(write_still=True)

