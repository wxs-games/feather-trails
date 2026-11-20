import bpy,os,json
folder=CONCEPT_OUTPUT_DIR;scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
idle=bpy.data.actions.get('Player_Idle')
if idle:idle.use_frame_range=True;idle.frame_start=1;idle.frame_end=31
spec=[('Idle','Player_Idle',16),('Run','Player_Run',9),('Die','Player_Die',20)]
for label,name,frame in spec:
    act=bpy.data.actions[name];rig.animation_data.action=act
    if act.slots:rig.animation_data.action_slot=act.slots[0]
    scene.frame_set(frame)
    scene.render.resolution_x=800;scene.render.resolution_y=800;scene.render.resolution_percentage=100
    scene.render.filepath=os.path.join(folder,'Player_'+label+'_Preview.png')
    bpy.ops.render.render(write_still=True,scene=scene.name)
report=json.loads(open(os.path.join(folder,'animation_v03_report.json'),encoding='utf-8').read())
report['actions']=[{'name':name,'frame_start':float(bpy.data.actions[name].frame_start),'frame_end':float(bpy.data.actions[name].frame_end),'preview_frame':frame} for label,name,frame in spec]
with open(os.path.join(folder,'animation_v03_report.json'),'w',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2)
print('Rendered Idle, Run, Die pose previews at 800px.')
