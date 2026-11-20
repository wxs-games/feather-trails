import bpy, bmesh, os
folder=os.path.dirname(os.path.abspath(__file__))
stones=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('SM_ArchStone_')]
if len(stones)!=11: raise RuntimeError('Expected 11 arch stones')
for obj in stones:
    bm=bmesh.new();bm.from_mesh(obj.data)
    if not all(e.is_manifold for e in bm.edges): raise RuntimeError('Unclosed '+obj.name)
    if bm.calc_volume(signed=True)<0:
        bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    bm.normal_update()
    if bm.calc_volume(signed=True)<=0: raise RuntimeError('Normals remain invalid: '+obj.name)
    bm.to_mesh(obj.data);bm.free();obj.data.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'DesertGate_Skills_v03_NormalsFixed.blend'))
path=os.path.join(folder,'export_skills_gate_v02.py')
with open(path,encoding='utf8') as f: code=f.read()
code=code.replace('DesertGate_Skills_v02_Unity.fbx','DesertGate_Skills_v03_Unity.fbx').replace('DesertGate_Skills_v02_export_report.json','DesertGate_Skills_v03_export_report.json').replace('DesertGate_Skills_v02.blend','DesertGate_Skills_v03_NormalsFixed.blend')
exec(compile(code,path,'exec'),{'__file__':path,'__name__':'__main__'})
