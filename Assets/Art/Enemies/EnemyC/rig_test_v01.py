import bpy,math,os
p=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\EnemyC\ExtractedGorilla_v02';bpy.ops.wm.open_mainfile(filepath=os.path.join(p,'gorilla_low_bake_test.blend'));o=bpy.data.objects['Gorilla_Low_Prototype'];bpy.ops.object.select_all(action='DESELECT');o.hide_set(False);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
bpy.ops.object.armature_add();rig=bpy.context.object;rig.name='Gorilla_Rig_Test';bpy.ops.object.mode_set(mode='EDIT');rig.data.edit_bones.remove(rig.data.edit_bones[0]); bones={}
def bone(n,h,t,parent=None):
 b=rig.data.edit_bones.new(n);b.head=h;b.tail=t
 if parent:b.parent=bones[parent]
 bones[n]=b
bone('root',(-.355,.17,-.16),(-.355,.17,.05));bone('spine',(-.355,.17,.05),(-.355,.17,.35),'root');bone('head',(-.355,.17,.35),(-.355,.17,.63),'spine')
for side,sign in [('L',-1),('R',1)]:
 x=-.355;bone('upper_arm.'+side,(x+sign*.14,.17,.30),(x+sign*.28,.17,.16),'spine');bone('forearm.'+side,(x+sign*.28,.17,.16),(x+sign*.40,.16,.03),'upper_arm.'+side);bone('hand.'+side,(x+sign*.40,.16,.03),(x+sign*.47,.15,-.05),'forearm.'+side);bone('thigh.'+side,(x+sign*.10,.17,-.12),(x+sign*.14,.17,-.21),'root');bone('shin.'+side,(x+sign*.14,.17,-.21),(x+sign*.15,.17,-.29),'thigh.'+side);bone('foot.'+side,(x+sign*.15,.17,-.29),(x+sign*.15,.08,-.30),'shin.'+side)
bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.select_all(action='DESELECT');o.select_set(True);rig.select_set(True);bpy.context.view_layer.objects.active=rig;bpy.ops.object.parent_set(type='ARMATURE_AUTO');print('GROUPS',len(o.vertex_groups),flush=True)
for name in ['Idle_Test','Move_Test','Throw_Test']:
 rig.animation_data_clear();act=bpy.data.actions.new(name);rig.animation_data_create();rig.animation_data.action=act
 for frame in [1,13,25]:
  for pb in rig.pose.bones: pb.rotation_mode='XYZ';pb.rotation_euler=(0,0,0)
  if frame==13:
   if name=='Idle_Test': rig.pose.bones['spine'].rotation_euler.x=.05
   if name=='Move_Test': rig.pose.bones['thigh.L'].rotation_euler.x=.35;rig.pose.bones['thigh.R'].rotation_euler.x=-.35
   if name=='Throw_Test': rig.pose.bones['upper_arm.R'].rotation_euler.y=-.55;rig.pose.bones['forearm.R'].rotation_euler.x=-.6
  for pb in rig.pose.bones:pb.keyframe_insert(data_path='rotation_euler',frame=frame)
rig.animation_data.action=bpy.data.actions['Throw_Test'];bpy.context.scene.frame_set(13);bpy.context.scene.cycles.samples=8;bpy.context.scene.render.filepath=os.path.join(p,'throw_binding_test.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(p,'gorilla_rig_test.blend'));print('SAVED',flush=True)
