import bpy, os
s=bpy.context.scene
print('hyper3d_enabled=',getattr(s,'blendermcp_use_hyper3d',None),'mode=',getattr(s,'blendermcp_hyper3d_mode',None),'hyper_key_configured=',bool(getattr(s,'blendermcp_hyper3d_api_key','') or os.environ.get('BLENDERMCP_HYPER3D_API_KEY')),'hunyuan_enabled=',getattr(s,'blendermcp_use_hunyuan3d',None))
