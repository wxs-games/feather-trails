import bpy,os,json
from mathutils import Vector
root=r'E:\desktop\UnityXiangMu\Weixin\Assets\Art\Enemies\PigRider\ExternalReview';src=os.path.join(root,'hand_rebuild_trial_v02','Pig_Hand_Rebuild_Trial_v02.blend');out=os.path.join(root,'hand_wrist_repair_v01');os.makedirs(out,exist_ok=True);dest=os.path.join(out,'Pig_Hand_Wrist_Repair_v01.blend')
if os.path.exists(dest):raise RuntimeError('Output exists')
bpy.ops.wm.open_mainfile(filepath=src);scene=bpy.context.scene;rig=bpy.data.objects['Pig_TestRig'];col=bpy.data.collections['Rebuilt_Hands_Trial'];mat=bpy.data.materials['Hand_Skin_Prototype'];color=(.80,.569,.482,1);mat.diffuse_color=color;p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');p.inputs['Base Color'].default_value=color
created=[]
for side,sign in [('L',1),('R',-1)]:
 bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,location=(sign*.685,0,.065));o=bpy.context.object;o.name='Wrist_Connector_'+side;o.scale=(.17,.135,.10);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 fore=o.vertex_groups.new(name='forearm.'+side);hand=o.vertex_groups.new(name='hand.'+side)
 for v in o.data.vertices:
  t=max(0,min(1,(sign*v.co.x-.60)/.18));t=t*t*(3-2*t);fore.add([v.index],1-t,'REPLACE');hand.add([v.index],t,'REPLACE')
 mod=o.modifiers.new('Armature','ARMATURE');mod.object=rig;o.parent=rig;o.matrix_parent_inverse.identity();o.matrix_basis.identity();created.append(o.name)
bpy.context.view_layer.update();cam=scene.camera;target=Vector((-.26,0,1.48));cam.location=(-5,0,1.7);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=1.55;scene.cycles.samples=32;scene.render.filepath=os.path.join(out,'wrist_front.png');bpy.ops.render.render(write_still=True)
cam.location=(3,-6,3.1);target=Vector((-.05,0,1.2));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=3.7;scene.render.filepath=os.path.join(out,'wrist_overview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=dest)
report={'wrist_connectors':created,'skin_color_rgb':list(color[:3]),'color_basis':'median sampled from baked original hand UV','note':'Overlapping connector geometry, not welded; static pose visual test only.'}
with open(os.path.join(out,'wrist_repair_report.json'),'w') as f:json.dump(report,f,indent=2)
print('RESULT',json.dumps(report),flush=True)
