import bpy,os,json
from mathutils import Vector
base=os.path.dirname(os.path.abspath(__file__));out=os.path.join(base,"UserBlenderJumpPreview_v01")
snapshot=os.path.join(out,"UserBlender_Snapshot_v01.blend");source=os.path.join(base,"JumpAnimationTrial_v09","Buffalo_Jump_Trial_v09.blend")
blend=os.path.join(out,"UserBuffalo_Jump_v01.blend");fbx=os.path.join(out,"UserBuffalo_Jump_v01.fbx")
if os.path.exists(blend) or os.path.exists(fbx):raise RuntimeError("Output already exists")
with open(os.path.join(out,"snapshot_comparison.json"),encoding="utf8") as f:comparison=json.load(f)
if comparison["missing"] or comparison["added"]:raise RuntimeError("Object set differs; cannot safely transfer rig")
if any(x in comparison["topology_changed"] for x in ("L trouser leg","R trouser leg")):raise RuntimeError("Trouser topology changed; cannot transfer mixed weights by index")
bpy.ops.wm.open_mainfile(filepath=snapshot,load_ui=False)
targets={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"}
dg=bpy.context.evaluated_depsgraph_get()
def world_vertices(o):
    ev=o.evaluated_get(dg);m=ev.to_mesh()
    try:return [ev.matrix_world@v.co for v in m.vertices]
    finally:ev.to_mesh_clear()
before={n:world_vertices(o) for n,o in targets.items()}
names=sorted(targets)+["BuffaloJump_Trial_Rig"]
with bpy.data.libraries.load(source,link=False) as (src,dst):
    if any(n not in src.objects for n in names):raise RuntimeError("Rig source missing expected parts")
    dst.objects=list(names)
refs=dict(zip(names,dst.objects));rig=refs["BuffaloJump_Trial_Rig"];bpy.context.scene.collection.objects.link(rig)
if rig.animation_data is None or rig.animation_data.action is None:raise RuntimeError("Source animation missing")
for name,obj in targets.items():
    ref=refs[name]
    if not ref.vertex_groups:raise RuntimeError("Missing weights for "+name)
    if obj.vertex_groups:raise RuntimeError("Target already has groups: "+name)
    groups={g.index:obj.vertex_groups.new(name=g.name) for g in ref.vertex_groups}
    if len(groups)==1:
        next(iter(groups.values())).add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    else:
        if len(ref.data.vertices)!=len(obj.data.vertices) or name in comparison["topology_changed"]:raise RuntimeError("Unsafe mixed-weight transfer: "+name)
        for v in ref.data.vertices:
            for g in v.groups:
                if g.group in groups and g.weight>0:groups[g.group].add([v.index],g.weight,"REPLACE")
    matrix=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=matrix
    modifier=obj.modifiers.new("Jump trial skin","ARMATURE");modifier.object=rig
scene=bpy.context.scene;scene.frame_start=1;scene.frame_end=49;scene.render.fps=30;scene.frame_set(1);dg.update()
errors={}
for name,obj in targets.items():
    after=world_vertices(obj);old=before[name]
    if len(old)!=len(after):raise RuntimeError("Evaluated vertex count changed for "+name)
    errors[name]=max(((a-b).length for a,b in zip(old,after)),default=0.0)
max_error=max(errors.values(),default=0.0)
if max_error>.0001:raise RuntimeError("Rest pose differs from snapshot: %.8f"%max_error)
bpy.ops.object.select_all(action="DESELECT")
for obj in targets.values():obj.select_set(True)
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.export_scene.fbx(filepath=fbx,use_selection=True,object_types={"MESH","ARMATURE"},axis_forward="-Z",axis_up="Y",apply_scale_options="FBX_SCALE_ALL",add_leaf_bones=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_use_all_bones=True,bake_anim_simplify_factor=0,bake_anim_force_startend_keying=True)
with open(os.path.join(out,"rig_transfer_verification.json"),"w",encoding="utf8") as f:json.dump({"snapshot_objects":len(targets),"rest_pose_max_vertex_error":max_error,"unchanged_user_horn_transforms":comparison["transforms_changed"],"source_action":rig.animation_data.action.name,"limitations":["Automatic weights are a trial; altered geometry and animation interaction still need visual validation."]},f,ensure_ascii=False,indent=2)
print("RIG TRANSFERRED",len(targets),"max_rest_pose_error",max_error,"horn_changes",comparison["transforms_changed"])
