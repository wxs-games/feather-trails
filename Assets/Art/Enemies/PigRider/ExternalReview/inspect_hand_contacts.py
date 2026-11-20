import bpy, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'hand_motion_test_v01/Pig_Hand_Motion_Test_v01.blend'))
rig=bpy.data.objects['Pig_TestRig']; mesh=bpy.data.objects['Pig_TestMesh']; scene=bpy.context.scene
scene.frame_set(1); bpy.context.view_layer.update()
ev=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get()); data=ev.to_mesh()
report={'bar_matrix':[list(x) for x in bpy.data.objects['Handlebar'].matrix_world], 'hand_vertices':[],'bones':{}}
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 if abs(p.x)>.64 and -.12<p.z<.27:
  report['hand_vertices'].append({'id':v.index,'rest':list(p),'world':list(ev.matrix_world@data.vertices[v.index].co),
   'weights':{mesh.vertex_groups[g.group].name:g.weight for g in v.groups}})
for b in rig.pose.bones:
 if any(x in b.name for x in ('hand','finger','forearm')):
  m=rig.matrix_world@b.matrix
  report['bones'][b.name]={'head':list(rig.matrix_world@b.head),'tail':list(rig.matrix_world@b.tail),
   'rest_head':list(b.bone.head_local),'rest_tail':list(b.bone.tail_local),'world_matrix':[list(row) for row in m]}
ev.to_mesh_clear()
(root/'hand_contacts_inspection.json').write_text(json.dumps(report,indent=2))
cam=scene.camera;scene.render.resolution_x=scene.render.resolution_y=640;scene.cycles.samples=16
rig.data.pose_position='REST'
target=rig.matrix_world@Vector((.82,0,.065))
for name,offset in [('rest_palm',Vector((0,0,2))),('rest_side',Vector((0,-2,0)))]:
 cam.location=target+offset;cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.45
 scene.render.filepath=str(root/(name+'.png'));bpy.ops.render.render(write_still=True)
print('INSPECT',json.dumps(report['bones']),flush=True)
