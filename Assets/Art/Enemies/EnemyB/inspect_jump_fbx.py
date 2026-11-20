import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v03/Buffalo_Jump_Trial_v03.fbx')
print('actions',[(a.name,tuple(a.frame_range),len(a.slots)) for a in bpy.data.actions])
print('armatures',[(o.name, bool(o.animation_data and o.animation_data.action)) for o in bpy.context.scene.objects if o.type=='ARMATURE'])
