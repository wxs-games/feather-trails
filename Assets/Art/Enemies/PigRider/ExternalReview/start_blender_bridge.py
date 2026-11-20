import bpy, addon_utils
if not hasattr(bpy.types, 'BLENDERMCP_OT_StartServer'):
    addon_utils.enable('addon', default_set=False)
if not getattr(bpy.types, 'blendermcp_server', None):
    result = bpy.ops.blendermcp.start_server()
    print('Blender MCP startup:', result)
