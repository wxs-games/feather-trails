import bpy,os,json,bmesh
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'wrist_weight_refine_v01','Pig_Wrist_Weight_Refine_v01.blend');out=os.path.join(root,'wrist_weight_refine_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Wrist_Weight_Refine_v02.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_Weld_TestMesh'];rig.data.pose_position='REST';bpy.context.view_layer.objects.active=mesh;mesh.hide_set(False);bpy.ops.object.select_all(action='DESELECT');mesh.select_set(True)
mod=mesh.modifiers.new('Triangle_Budget','DECIMATE');mod.ratio=.91;mod.use_collapse_triangulate=True
while mesh.modifiers.find(mod.name)>0:bpy.ops.object.modifier_move_up(modifier=mod.name)
bpy.ops.object.modifier_apply(modifier=mod.name);rig.data.pose_position='POSE';bpy.context.view_layer.update();scene.render.filepath=os.path.join(out,'weld_front.png');scene.cycles.samples=32;bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
bm=bmesh.new();bm.from_mesh(mesh.data);unseen=set(bm.verts);comps=[]
while unseen:
 v=unseen.pop();stack=[v];n=0
 while stack:
  v=stack.pop();n+=1
  for e in v.link_edges:
   u=e.other_vert(v)
   if u in unseen:unseen.remove(u);stack.append(u)
 comps.append(n)
report={'triangles':sum(len(p.vertices)-2 for p in mesh.data.polygons),'vertices':len(mesh.data.vertices),'components':len(comps),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'unweighted':sum(not v.groups for v in mesh.data.vertices),'uv_layers':len(mesh.data.uv_layers)};bm.free()
with open(os.path.join(out,'weld_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
