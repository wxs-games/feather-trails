"""Reorient palms, place anatomical finger pivots and add distal/thumb joints."""
import bpy, bmesh, math, json, sys
from pathlib import Path
from mathutils import Vector, Matrix

root=Path(__file__).resolve().parent
out=root/'grip_repair_v06'; out.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(root/'wrist_original_repaired_v01/Pig_Wrist_Original_Repaired_v01.blend'))
scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
bm=bmesh.new();bm.from_mesh(mesh.data)
edges=[e for e in bm.edges if all(abs((mesh.matrix_basis@v.co).x)>.755 and -.025<(mesh.matrix_basis@v.co).z<.15 for v in e.verts) and e.calc_length()>.018]
bmesh.ops.subdivide_edges(bm,edges=edges,cuts=1,use_grid_fill=True)
bm.to_mesh(mesh.data);bm.free();mesh.data.update()
print('LOCAL_TESSELLATION',sum(len(p.vertices)-2 for p in mesh.data.polygons),flush=True)
rig.animation_data_clear()
for b in rig.pose.bones:
 if b.name.startswith(('hand.','finger')):b.matrix_basis=Matrix.Identity(4)
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.object.mode_set(mode='EDIT')
ys=(-.052,.018,.087)
for side,sign in [('L',1),('R',-1)]:
 for i,y in enumerate(ys,1):
  b=rig.data.edit_bones[f'finger{i}.{side}'];b.head=(sign*.805,y,.060);b.tail=(sign*.844,y,.060);b.align_roll(Vector((0,0,1)))
  b=rig.data.edit_bones.new(f'finger{i}_tip.{side}');b.head=(sign*.844,y,.060);b.tail=(sign*(.886 if i==2 else .867),y,.060)
  b.parent=rig.data.edit_bones[f'finger{i}.{side}'];b.use_connect=True;b.align_roll(Vector((0,0,1)))
 b=rig.data.edit_bones.new(f'thumb.{side}');b.head=(sign*.742,-.064,.059);b.tail=(sign*.774,-.113,.054);b.parent=rig.data.edit_bones['hand.'+side];b.align_roll(Vector((0,0,1)))
 b=rig.data.edit_bones.new(f'thumb_tip.{side}');b.head=(sign*.774,-.113,.054);b.tail=(sign*.802,-.144,.048);b.parent=rig.data.edit_bones['thumb.'+side];b.use_connect=True;b.align_roll(Vector((0,0,1)))
bpy.ops.object.mode_set(mode='OBJECT')
for b in rig.data.bones:
 if b.use_deform and mesh.vertex_groups.get(b.name) is None:mesh.vertex_groups.new(name=b.name)

def smooth(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

# Repartition only the existing hand influence; forearm/wrist weights are retained.
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 for side,sign in [('L',1),('R',-1)]:
  if sign*p.x<.64 or not -.12<p.z<.26:continue
  names=['forearm.'+side,'hand.'+side]+[f'finger{i}.{side}' for i in (1,2,3)]
  total=sum(g.weight for g in v.groups if mesh.vertex_groups[g.group].name in names)
  if total<1e-7:continue
  for name in names:mesh.vertex_groups[name].remove([v.index])
  x=sign*p.x;hand_factor=smooth(.64,.765,x)
  mesh.vertex_groups['forearm.'+side].add([v.index],total*(1-hand_factor),'REPLACE')
  total*=hand_factor
  thumb=smooth(-.074,-.108,p.y)*(1-smooth(.803,.828,x))
  finger=smooth(.790,.825,x)*(1-thumb)
  w={'hand.'+side:total*(1-thumb-finger)}
  tip=smooth(.832,.862,x)
  factors=[math.exp(-((p.y-y)/.033)**2) for y in ys];s=sum(factors)
  for i,f in enumerate(factors,1):
   w[f'finger{i}.{side}']=total*finger*f/s*(1-tip)
   w[f'finger{i}_tip.{side}']=total*finger*f/s*tip
  thtip=smooth(-.103,-.137,p.y)
  w['thumb.'+side]=total*thumb*(1-thtip);w['thumb_tip.'+side]=total*thumb*thtip
  for name,weight in w.items():
   if weight>1e-7:mesh.vertex_groups[name].add([v.index],weight,'REPLACE')

def update():bpy.context.view_layer.update()

# Drive the existing two-bone arm IK to the actual wrist pivot, not the old bone tail.
for side,sign in [('L',1),('R',-1)]:
 b=rig.pose.bones['forearm.'+side];b.rotation_mode='XYZ';b.rotation_euler.y=-1.8*sign
 target=bpy.data.objects['Fit_Target_forearm.'+side]
 desired=Vector((-.13,-sign*.31,1.58))
 for _ in range(35):
  update();current=rig.matrix_world@rig.pose.bones['hand.'+side].head;error=desired-current
  if error.length<.00005:break
  target.location+=error*.75
 update()
 # The hand's rest X axis now points forward; its width follows the bar.
 orientation=Matrix.Diagonal(Vector((-sign,-sign,1)))
 b=rig.pose.bones['hand.'+side];world=(orientation@b.bone.matrix_local.to_3x3()).to_4x4()
 world.translation=rig.matrix_world@b.head
 b.matrix=rig.matrix_world.inverted()@world
 update()

thumb_closed={}
for side,sign in [('L',1),('R',-1)]:
 for name,direction in [('thumb.'+side,Vector((-.024,sign*.01,-.05))),('thumb_tip.'+side,Vector((-.01,sign*.006,-.04)))]:
  b=rig.pose.bones[name];b.rotation_mode='QUATERNION';world=rig.matrix_world@b.matrix
  q=world.to_quaternion();q=world.col[1].xyz.rotation_difference(direction)@q
  desired=q.to_matrix().to_4x4();desired.translation=world.translation;b.matrix=rig.matrix_world.inverted()@desired;update()
  thumb_closed[name]=b.rotation_quaternion.copy()

def pose(curl):
 for side in ('L','R'):
  for i in (1,2,3):
   for name,angle in [(f'finger{i}.{side}',-.3),(f'finger{i}_tip.{side}',-.8)]:
    b=rig.pose.bones[name];b.rotation_mode='XYZ';b.rotation_euler=(angle*curl,0,0)
  for name in ('thumb.'+side,'thumb_tip.'+side):
   b=rig.pose.bones[name];b.rotation_quaternion=Matrix.Identity(3).to_quaternion().slerp(thumb_closed[name],curl)
 update()

cam=scene.camera;target=Vector((-.25,0,1.51));cam.location=(-5,-1.4,2.15)
cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.32
scene.render.resolution_x=scene.render.resolution_y=640;scene.render.resolution_percentage=100;scene.cycles.samples=16
for name,curl in [('open',0),('grip',1)]:
 pose(curl);scene.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
pose(1)
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Pig_Grip_Repair_Work.blend'))
print('REPAIR_SAVED',flush=True)
