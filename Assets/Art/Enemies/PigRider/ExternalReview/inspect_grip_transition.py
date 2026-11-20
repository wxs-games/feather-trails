import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));import grip_contact_tools as g
bpy.ops.wm.open_mainfile(filepath=str(root/'grip_motion_repaired_v02/Pig_Grip_Motion_Repaired_v02.blend'))
s=bpy.context.scene;m=bpy.data.objects['Pig_TestMesh'];r=bpy.data.objects['Pig_TestRig'];d=g.setup(m,r)
for frame in (1,19,26):
 s.frame_set(frame);pts,polys=g.evaluated(m);pairs=BVHTree.FromPolygons(pts,polys).overlap(d[3]);ids=set(a for a,b in pairs)
 means=[]
 for i in ids:
  mean=sum((m.matrix_basis@m.data.vertices[v].co for v in polys[i]),Vector())/len(polys[i])
  if abs(mean.x)>.5:means.append([round(v,3) for v in mean])
 print('CROSS',frame,means,flush=True)
 cam=s.camera;target=Vector((-.25,-.31,1.56));cam.location=(-2,-2,2.1);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=.65;s.cycles.samples=16
 s.render.filepath=str(root/'grip_motion_repaired_v02'/f'diagnostic_{frame}.png');bpy.ops.render.render(write_still=True)
