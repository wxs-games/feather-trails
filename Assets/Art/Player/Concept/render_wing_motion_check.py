import bpy, os, json, math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree

folder = os.path.join(CONCEPT_OUTPUT_DIR, 'Wing_Motion_Check')
if os.path.exists(folder): raise RuntimeError('预览目录已存在，停止以避免覆盖。')
os.makedirs(folder)
scene = bpy.data.scenes.get('Player_Animated_v03_Final')
if not scene: raise RuntimeError('未找到主角动画场景。')
rig = next(o for o in scene.objects if o.type == 'ARMATURE' and 'Wing.L' in o.pose.bones)
old_scene = bpy.context.window.scene
old_frame = scene.frame_current
old_action = rig.animation_data.action if rig.animation_data else None
old_slot = rig.animation_data.action_slot if rig.animation_data and old_action else None
old_pose = {p.name: (p.rotation_mode, p.matrix_basis.copy()) for p in rig.pose.bones}
old_camera = scene.camera
old_path = scene.render.filepath
old_res = (scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage)
old_samples = scene.cycles.samples
camera = old_camera.copy(); camera.data = old_camera.data.copy(); scene.collection.objects.link(camera)
def bvh(obj, depsgraph):
    evaluated = obj.evaluated_get(depsgraph)
    mesh = evaluated.to_mesh()
    try:
        world = evaluated.matrix_world
        verts = [world @ v.co for v in mesh.vertices]
        polys = [tuple(p.vertices) for p in mesh.polygons]
        return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.00001)
    finally:
        evaluated.to_mesh_clear()
def run():
    results = []
    try:
        bpy.context.window.scene = scene
        if rig.animation_data: rig.animation_data.action = None
        for p in rig.pose.bones: p.matrix_basis.identity()
        wings = {}
        for name, direction in [('Wing.L', Vector((-1,0,0))), ('Wing.R', Vector((1,0,0)))]:
            pose = rig.pose.bones[name]; basis = rig.data.bones[name].matrix_local.to_3x3()
            target = Vector((0,1,0)).rotation_difference((basis.inverted() @ direction).normalized())
            pose.rotation_mode = 'QUATERNION'; wings[name] = target
        scene.camera = camera; scene.cycles.samples = 12
        scene.render.resolution_x = 448; scene.render.resolution_y = 448; scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'PNG'; camera.data.type = 'ORTHO'; camera.data.ortho_scale = 4.4
        target = Vector((0,0,1.48))
        # Ten evenly spaced poses. Render each camera at the same pose.
        for i in range(10):
            amount = i / 9
            for name, end in wings.items(): rig.pose.bones[name].rotation_quaternion = Quaternion((1,0,0,0)).slerp(end, amount)
            bpy.context.view_layer.update(); deps = bpy.context.evaluated_depsgraph_get()
            wing_objs = [o for o in scene.objects if o.type == 'MESH' and o.parent == rig and o.parent_bone in wings and o.name.startswith('Wing_') and not o.hide_render]
            straps = [o for o in scene.objects if o.type == 'MESH' and o.parent == rig and o.name.startswith('Flat_CanvasStrap_') and not o.hide_render]
            intersections = []
            for wing in wing_objs:
                wt = bvh(wing, deps)
                for strap in straps:
                    overlap = wt.overlap(bvh(strap, deps))
                    if overlap: intersections.append({'wing':wing.name,'strap':strap.name,'triangle_pair_count':len(overlap)})
            results.append({'sample':i,'fraction':round(amount,4),'surface_intersections':intersections})
            for label, loc in [('front',(0,-8,1.8)),('oblique',(6,-6,3.1))]:
                camera.location=loc; camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
                scene.render.filepath=os.path.join(folder, f'{label}_{i:02d}.png')
                bpy.ops.render.render(write_still=True, scene=scene.name)
        with open(os.path.join(folder,'sampling.json'),'w',encoding='utf-8') as f:
            json.dump({'samples':results,'method':'evaluated mesh surface triangle intersections, not volume containment; body feather intersections not included','rig':rig.name,'saved_source':False},f,ensure_ascii=False,indent=2)
        with open(os.path.join(folder,'complete.json'),'w') as f: json.dump({'complete':True,'poses':10,'views':2},f)
    finally:
        scene.camera=old_camera;scene.render.filepath=old_path
        scene.render.resolution_x,scene.render.resolution_y,scene.render.resolution_percentage=old_res
        scene.cycles.samples=old_samples
        if rig.animation_data:
            rig.animation_data.action=old_action
            if old_action and old_slot: rig.animation_data.action_slot=old_slot
        scene.frame_set(old_frame)
        for p in rig.pose.bones:
            p.rotation_mode=old_pose[p.name][0];p.matrix_basis=old_pose[p.name][1]
        camera.hide_render=True
        bpy.context.window.scene=old_scene
    return None
bpy.app.timers.register(run,first_interval=1)
print('Queued 10 poses x 2 views and sampled wing/strap surface intersections.')
