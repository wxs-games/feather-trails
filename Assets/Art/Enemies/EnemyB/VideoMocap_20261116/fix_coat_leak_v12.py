import bpy,os
base=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(base,'Tripo_TrueSide_Jump_v11.blend'),load_ui=False);s=bpy.context.scene;r=bpy.data.objects['BuffaloJump_Trial_Rig'];m=bpy.data.objects['Tripo_Buffalo_RigTrial'];T=r.matrix_world.inverted()@m.matrix_world;n=0
for v in m.data.vertices:
 p=T@v.co
 if not (.65<p.z<1.22 and abs(p.x)<.80):continue
 moved=0
 for side in ['L','R']:
  for part in ['arm','forearm','hand']:
   g=m.vertex_groups[part+'.'+side]
   try:w=g.weight(v.index)
   except:continue
   moved+=w;g.remove([v.index])
 if moved:
  name='root' if p.z<1.08 else 'torso';g=m.vertex_groups[name]
  try:old=g.weight(v.index)
  except:old=0
  g.add([v.index],old+moved,'REPLACE');n+=1
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base,'Tripo_TrueSide_Jump_v12.blend'))
for fr in [1,40,60,75,95,119,130,169]:s.frame_set(fr);s.render.filepath=os.path.join(base,'jump_v12_%03d.png'%fr);bpy.ops.render.render(write_still=True)
print('COAT FIX',n)
