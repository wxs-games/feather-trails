import bpy, os
scene=bpy.context.scene
image=bpy.data.images.load(r'C:\Users\WSX.LAPTOP-5HQ2JJQQ\.codex\generated_images\01a1ac0f-b458-7cd1-890b-4058a5c16d7b\exec-b0a6e495-58ef-464e-a7fe-ba9de5e89e0d.png',check_existing=False)
for mat in bpy.data.materials:
 if not mat.use_nodes: continue
 for node in mat.node_tree.nodes:
  if node.bl_idname=='ShaderNodeTexImage' and node.image: node.image=image
scene.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'generated_texture_test.png')
bpy.ops.render.render(write_still=True)
