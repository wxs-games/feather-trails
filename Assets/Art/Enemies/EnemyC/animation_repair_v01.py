import bpy,os,math
from mathutils import Vector
base=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\OptimizedGorilla_v02';src=os.path.join(base,'AnimationDraft_v01','EnemyC_Animation_Draft.blend');out=os.path.join(base,'AnimationRepair_v01');os.makedirs(out,exist_ok=True);bpy.ops.wm.open_mainfile(filepath=src);sc=bpy.context.scene;rig=bpy.data.objects['Gorilla_Rig_Test'];mesh=bpy.data.objects['Gorilla_Retopology_Test'];sc.render.fps=30
# Sample the lowest evaluated mesh point and correct the root bone's local location per frame.
def ground(frame):
 sc.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();obj=mesh.evaluated_get(dg);me=obj.to_mesh();z=min((obj.matrix_world@v.co).z for v in me.vertices);obj.to_mesh_clear();return z
rig.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];root=rig.pose.bones['root'];rest=-.32113236
for f in range(1,32):
 sc.frame_set(f);root.location=(0,0,0);bpy.context.view_layer.update();z=ground(f);delta=rest-z;world=Vector((0,0,delta));local=root.bone.matrix_local.to_3x3().inverted()@world;root.location=local;root.keyframe_insert(data_path='location',frame=f,group='root')
print('MOVE ground errors',[(f,round(ground(f)-rest,5)) for f in (1,5,9,13,16,20,24,27,31)],flush=True)
# Death: retain initial pose then rotate root about its bone's local X axis, adding ground correction each frame.
rig.animation_data.action=bpy.data.actions['EnemyC_Die_Draft'];root=rig.pose.bones['root']
for f in range(1,36):
 sc.frame_set(f);root.location=(0,0,0);bpy.context.view_layer.update();z=ground(f);world=Vector((0,0,rest-z));root.location=root.bone.matrix_local.to_3x3().inverted()@world;root.keyframe_insert(data_path='location',frame=f,group='root')
print('DIE ground errors',[(f,round(ground(f)-rest,5)) for f in (1,8,16,26,35)],flush=True)
# Separate placeholder coconut with keyframed trajectory for an isolated throw preview.
rig.animation_data.action=bpy.data.actions['EnemyC_Throw_Draft'];bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=16,radius=.075);ball=bpy.context.object;ball.name='Coconut_Placeholder_ThrowPreview';mat=bpy.data.materials.new('Coconut_Brown_Placeholder');mat.diffuse_color=(.19,.075,.025,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color;ball.data.materials.append(mat)
for f in range(1,26):
 sc.frame_set(f);bpy.context.view_layer.update();hand=rig.matrix_world@rig.pose.bones['hand.R'].matrix;pt=hand.translation+hand.to_3x3()@Vector((0,.04,-.025))
 if f<=16: release=pt.copy()
 else: pt=release+Vector((0,-.08*(f-16),.035*(f-16)-.004*(f-16)**2))
 ball.location=pt;ball.keyframe_insert(data_path='location',frame=f)
ball.hide_render=False;ball.hide_set(False)
sc.frame_end=25;sc.frame_set(12);sc.render.filepath=os.path.join(out,'throw_hold.png');bpy.ops.render.render(write_still=True);sc.frame_set(20);sc.render.filepath=os.path.join(out,'throw_release.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Move_Draft'];ball.hide_render=True;sc.frame_set(16);sc.render.filepath=os.path.join(out,'move_ground.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Die_Draft'];sc.frame_set(26);sc.render.filepath=os.path.join(out,'die_ground.png');bpy.ops.render.render(write_still=True);rig.animation_data.action=bpy.data.actions['EnemyC_Throw_Draft'];ball.hide_render=False;sc.frame_end=25;sc.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'EnemyC_AnimationRepair_Test.blend'));print('SAVED',flush=True)
