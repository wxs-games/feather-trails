import bpy
p=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v09/Buffalo_Jump_Trial_v09.blend'
bpy.ops.wm.read_factory_settings(use_empty=True)
names=['Jacket','BuffaloJump_Trial_Rig']
with bpy.data.libraries.load(p,link=False) as (src,dst):
 print('present',[(n,n in src.objects) for n in names]); dst.objects=list(names)
print('names',names,'got',[(o.name if o else None) for o in dst.objects])
