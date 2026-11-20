import bpy,os,math,json,bmesh
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_retopo_trial_v01','Pig_Hand_Retopo_Trial_v01.blend');out=os.path.join(root,'hand_rebuild_trial_v02');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Rebuild_Trial_v02.blend')
if os.path.exists(dest):raise RuntimeError('Destination exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh'];names={g.index:g.name for g in mesh.vertex_groups};groups=set()
for v in mesh.data.vertices:
 p=mesh.matrix_basis@v.co
 if abs(p.x)>.735 and -.05<p.z<.22 and abs(p.y)<.19 and any((names.get(g.group,'').startswith('hand.') or names.get(g.group,'').startswith('finger')) and g.weight>.2 for g in v.groups):groups.add(v.index)
if len(groups)<20:raise RuntimeError('Hand selection failed')
bm=bmesh.new();bm.from_mesh(mesh.data);bm.verts.ensure_lookup_table();selected=[v for v in bm.verts if v.index in groups];bmesh.ops.delete(bm,geom=selected,context='VERTS');boundary=[e for e in bm.edges if e.is_boundary];filled=bmesh.ops.holes_fill(bm,edges=boundary,sides=0);print('WRIST_FILL',len(boundary),len(filled['faces']));bm.to_mesh(mesh.data);bm.free();mesh.data.update()
mat=bpy.data.materials.new('Hand_Skin_Prototype');mat.diffuse_color=(.74,.39,.34,1);mat.use_nodes=True;bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');bs.inputs['Base Color'].default_value=(.74,.39,.34,1);bs.inputs['Roughness'].default_value=.8
collection=bpy.data.collections.new('Rebuilt_Hands_Trial');scene.collection.children.link(collection)
def sphere(name,center,scale,bone):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=center);o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 collection.objects.link(o);o.data.materials.append(mat)
 for poly in o.data.polygons:poly.use_smooth=True
 g=o.vertex_groups.new(name=bone);g.add(list(range(len(o.data.vertices))),1.0,'REPLACE');mod=o.modifiers.new('Armature','ARMATURE');mod.object=rig;o.parent=rig;o.matrix_parent_inverse.identity();o.matrix_basis.identity();return o
for side,sign in [('L',1),('R',-1)]:
 sphere('Palm_'+side,(sign*.752,0,.065),(.15,.125,.09),'hand.'+side)
 for i,y in enumerate((-.075,0,.075),1):sphere('Finger%d_%s'%(i,side),(sign*.837,y,.065),(.075,.035,.035),'finger%d.%s'%(i,side))
 sphere('Thumb_'+side,(sign*.75,-.105,.038),(.07,.045,.04),'hand.'+side)
bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'rebuilt_hands_front.png');bpy.ops.render.render(write_still=True);bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'removed_original_hand_vertices':len(groups),'replacement_parts':len(collection.objects),'note':'Experimental separate hand meshes with overlap at wrist; material is approximate, topology and skin seams need visual review.'}
with open(os.path.join(out,'hand_rebuild_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
