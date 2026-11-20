import bpy,os
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));out=os.path.join(base,"JumpAnimationTrial_v01")
bpy.ops.wm.open_mainfile(filepath=os.path.join(out,"Buffalo_Jump_Trial_v01.blend"))
scene=bpy.context.scene;rig=bpy.data.objects["BuffaloJump_Trial_Rig"];soles=[o for o in bpy.context.scene.objects if o.type=="MESH" and o.name.startswith("Shoe sole")]
dg=bpy.context.evaluated_depsgraph_get()
lines=[]
for frame in (1,10,19,22,30,38,41,44,49):
 scene.frame_set(frame);dg.update();feet=[]
 for o in soles:
  ev=o.evaluated_get(dg);mesh=ev.to_mesh();feet.append(min((ev.matrix_world@v.co).z for v in mesh.vertices));ev.to_mesh_clear()
 root=rig.matrix_world@rig.pose.bones["root"].head
 hands=[]
 for name in ("arm.L","arm.R"):
  b=rig.pose.bones[name];p=rig.matrix_world@b.tail;hands.append("(%+.2f,%+.2f,%+.2f)"%tuple(p))
 lines.append("frame=%d root=(%.3f,%.3f,%.3f) feet=%s hands=%s"%(frame,root.x,root.y,root.z,",".join("%.3f"%x for x in feet),",".join(hands)))
report="\n".join(lines)+"\n";print(report)
with open(os.path.join(out,"pose_samples.txt"),"w",encoding="utf8") as f:f.write(report)
