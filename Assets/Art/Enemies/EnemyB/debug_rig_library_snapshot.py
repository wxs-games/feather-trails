import bpy
snap=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/UserBlenderJumpPreview_v01/UserBlender_Snapshot_v01.blend'; srcpath=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB/JumpAnimationTrial_v09/Buffalo_Jump_Trial_v09.blend'
bpy.ops.wm.open_mainfile(filepath=snap);names=sorted(o.name for o in bpy.context.scene.objects if o.type=='MESH')+['BuffaloJump_Trial_Rig'];print('before',len(names),names[-2:])
with bpy.data.libraries.load(srcpath,link=False) as (src,dst): dst.objects=list(names)
print('after',len(names),len(dst.objects),'last',names[-2:],[(o.name if o else None) for o in dst.objects[-2:]])
