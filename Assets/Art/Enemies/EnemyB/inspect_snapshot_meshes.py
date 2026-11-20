import bpy,os
base=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB'
for path in ['UserBlenderJumpPreview_v01/UserBlender_Snapshot_v01.blend','JumpAnimationTrial_v09/Buffalo_Jump_Trial_v09.blend']:
 bpy.ops.wm.open_mainfile(filepath=os.path.join(base,path));print(path)
 for n in ['Angry brow','Eye','L horn','R horn','L trouser leg','R trouser leg','Jacket','Shirt front']:
  o=bpy.data.objects[n]; print(n,'v=',len(o.data.vertices),'p=',len(o.data.polygons),'first=',list(o.data.polygons[0].vertices),'loc=',tuple(round(x,4) for x in o.location),'rot=',tuple(round(x,4) for x in o.rotation_euler))
