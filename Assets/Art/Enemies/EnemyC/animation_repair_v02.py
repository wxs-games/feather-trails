import bpy,os,math,json
from mathutils import Vector
base=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\OptimizedGorilla_v02';src=os.path.join(base,'AnimationRepair_v01','EnemyC_AnimationRepair_Test.blend');out=os.path.join(base,'AnimationRepair_v02');os.makedirs(out,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=src);sc=bpy.context.scene;rig=bpy.data.objects['Gorilla_Rig_Test'];obj=bpy.data.objects['Gorilla_Retopology_Test'];root=rig.pose.bones['root'];rest=-.32113236

def zmin():
 bpy.context.view_layer.update();ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();z=min((ev.matrix_world@v.co).z for v in me.vertices);ev.to_mesh_clear();return z

def correct(action,end):
 rig.animation_data.action=action
 for f in range(1,end+1):
  sc.frame_set(f);z=zmin();old=root.location.y;root.location.y=old+.01;dz=zmin()-z;root.location.y=old
  if abs(dz)>1e-6:root.location.y=old+(rest-z)*.01/dz
  root.keyframe_insert(data_path='location',frame=f,group='root')
 errs=[]
 for f in range(1,end+1):sc.frame_set(f);errs.append(abs(zmin()-rest))
 return max(errs)
move=correct(bpy.data.actions['EnemyC_Move_Draft'],31);death=correct(bpy.data.actions['EnemyC_Die_Draft'],35);print('GROUND_MAX_ERROR',move,death,flush=True)
rig.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];sc.frame_set(16);sc.render.filepath=os.path.join(out,'move_check.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Die_Draft'];sc.frame_set(26);sc.render.filepath=os.path.join(out,'death_check.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Throw_Draft'];sc.frame_set(12);sc.render.filepath=os.path.join(out,'hold_check.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];sc.frame_set(1);sc.frame_end=31;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'EnemyC_AnimationRepair_v02.blend'));open(os.path.join(out,'validation.json'),'w').write(json.dumps({'move_max_mesh_ground_deviation':move,'die_max_mesh_ground_deviation':death,'sampled':'every integer frame','limitation':'lowest body vertex only; no ground contact or foot-specific test'},indent=2));print('SAVED',flush=True)
