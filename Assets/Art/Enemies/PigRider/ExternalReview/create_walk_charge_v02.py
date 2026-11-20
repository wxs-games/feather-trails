import bpy,json,math
from pathlib import Path
from mathutils import Vector,Quaternion
root=Path(__file__).resolve().parent;out=root/'walk_charge_trial_v02';out.mkdir(exist_ok=True);dest=out/'Pig_Walk_Charge_Trial_v02.blend'
if dest.exists():raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=str(root/'dismount_early_arms_v01/Pig_Dismount_Early_Arms_v01.blend'))
s=bpy.context.scene;r=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh'];s.frame_set(60);bpy.context.view_layer.update();standing={b.name:b.matrix_basis.copy() for b in r.pose.bones}
def reset():
 for b in r.pose.bones:b.matrix_basis=standing[b.name]
def key(frame):
 for b in r.pose.bones:
  for prop in ('location','rotation_quaternion','scale'):b.keyframe_insert(data_path=prop,frame=frame,group=b.name)
def clip(name):
 a=bpy.data.actions.new(name);a.use_fake_user=True;r.animation_data.action=a;return a
def smooth(t):
 t=max(0,min(1,t));return t*t*(3-2*t)
def rotate(name,axis,angle):
 b=r.pose.bones[name];b.rotation_mode='QUATERNION';b.rotation_quaternion=b.rotation_quaternion@Quaternion(axis,angle)
def points():
 bpy.context.view_layer.update();ob=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get());data=ob.to_mesh();p=[ob.matrix_world@v.co for v in data.vertices];ob.to_mesh_clear();return p
names={g.index:g.name for g in mesh.vertex_groups};feet={side:[v.index for v in mesh.data.vertices if any(names[x.group]=='lower_leg.'+side and x.weight>.5 for x in v.groups)] for side in ('L','R')}
convert=(r.matrix_world.to_3x3()@r.pose.bones['root'].bone.matrix_local.to_3x3()).inverted()
clip('Walk_InPlace_Trial');walk_samples=[]
for f in range(1,32):
 s.frame_set(f);reset();phase=2*math.pi*(f-1)/30;wave=math.sin(phase)
 for side,sign in [('L',1),('R',-1)]:
  rotate('upper_leg.'+side,(1,0,0),sign*.42*wave)
  rotate('lower_leg.'+side,(1,0,0),max(0,-sign*wave)*.32)
  rotate('upper_arm.'+side,(1,0,0),-sign*.13*wave)
 p=points();foot_min=min(p[i].z for group in feet.values() for i in group);r.pose.bones['root'].location+=convert@Vector((0,0,-foot_min));key(f)
 p=points();walk_samples.append({'frame':f,'feet_min':{side:min(p[i].z for i in ids) for side,ids in feet.items()}})
clip('Charge_Attack_Trial');attack_samples=[]
for f in range(1,49):
 s.frame_set(f);reset();wind=smooth((f-1)/11);dash=smooth((f-11)/16);swing=smooth((f-20)/8)
 r.pose.bones['root'].location+=convert@Vector((-1.15*dash,0,.06*math.sin(math.pi*dash)))
 rotate('spine',(1,0,0),.13*dash)
 for name in ('upper_arm.R','forearm.R'):
  b=r.pose.bones[name];bpy.context.view_layer.update();world=r.matrix_world@b.matrix;direction=(r.matrix_world.to_3x3()@(b.tail-b.head)).normalized()
  desired=Vector((-.35,.1,.93)).lerp(Vector((-.95,0,-.31)),swing).normalized()
  influence=max(wind,swing);q=Quaternion().slerp(direction.rotation_difference(desired.normalized()),influence);matrix=(q@world.to_quaternion()).to_matrix().to_4x4();matrix.translation=world.translation;b.matrix=r.matrix_world.inverted()@matrix
 key(f)
 p=points();attack_samples.append({'frame':f,'feet_min':{side:min(p[i].z for i in ids) for side,ids in feet.items()}})
s.render.resolution_x=s.render.resolution_y=640;s.cycles.samples=12
for action,frame in [('Walk_InPlace_Trial',8),('Charge_Attack_Trial',10),('Charge_Attack_Trial',27),('Charge_Attack_Trial',45)]:
 r.animation_data.action=bpy.data.actions[action];s.frame_set(frame);s.render.filepath=str(out/(action+'_'+str(frame)+'.png'));bpy.ops.render.render(write_still=True)
r.animation_data.action=bpy.data.actions['Walk_InPlace_Trial'];s.frame_start=1;s.frame_end=31;s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(dest))
(out/'motion_samples.json').write_text(json.dumps({'walk':walk_samples,'charge_attack':attack_samples,'notes':['Walking is in place for later gameplay movement.','Charge uses trial root-bone displacement; no AI, hit detection or weapon attachment is implemented.']},indent=2))
print('SAVED',dest,flush=True)

