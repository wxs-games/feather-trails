import bpy,os
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC';out=os.path.join(p,'OptimizedGorilla_v02');bpy.ops.wm.open_mainfile(filepath=os.path.join(out,'gorilla_retopology_test.blend'));lo=bpy.data.objects['Gorilla_Retopology_Test'];src=os.path.join(p,'ExtractedGorilla_v02','gorilla_rig_test.blend')
with bpy.data.libraries.load(src,link=False) as (a,b): b.objects=['Gorilla_Rig_Test']
rig=b.objects[0];bpy.context.collection.objects.link(rig);rig.animation_data_clear();bpy.ops.object.select_all(action='DESELECT');lo.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.parent_set(type='ARMATURE_AUTO');print('VERTEX_WEIGHTED',sum(bool(v.groups) for v in lo.data.vertices),'/',len(lo.data.vertices),flush=True)
rig.animation_data_create();act=bpy.data.actions.new('Throw_Binding_Check');act.use_fake_user=True;rig.animation_data.action=act
for frame in (1,13,25):
 for pb in rig.pose.bones:pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
 if frame==13:rig.pose.bones['upper_arm.R'].rotation_euler.y=-.55;rig.pose.bones['forearm.R'].rotation_euler.x=-.6
 for pb in rig.pose.bones:pb.keyframe_insert(data_path='rotation_euler',frame=frame)
bpy.context.scene.frame_set(13);bpy.context.scene.render.filepath=os.path.join(out,'throw_test.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,'gorilla_rig_binding_test.blend'));print('COMPLETE')
