import bpy, os
base=r'E:/desktop/UnityXiangMu/Weixin/Assets/Art/Enemies/EnemyB'
for label,file in [('source','ModelDraft_v04/Buffalo_EnemyB_Draft_v04.fbx'),('low','MobileLowPoly_v01/Buffalo_EnemyB_Mobile_v01.fbx')]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=os.path.join(base,file));meshes=[o for o in bpy.context.scene.objects if o.type=='MESH'];print(label,'meshes',len(meshes),'uv_count',sum(bool(o.data.uv_layers) for o in meshes),'materials',len({m.name for o in meshes for m in o.data.materials if m}))
