import bpy
p=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v03/Buffalo_Jump_Trial_v03.blend'
bpy.ops.wm.open_mainfile(filepath=p);r=bpy.data.objects['BuffaloJump_Trial_Rig'];print('action',r.animation_data.action.name,'slot',r.animation_data.action_slot,'slots',[(s.identifier,s.target_id_type) for s in r.animation_data.action.slots]);print('range',tuple(r.animation_data.action.frame_range));print('animdata',r.animation_data.action_slot_handle)
