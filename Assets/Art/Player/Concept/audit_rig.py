import bpy,json
s=bpy.data.scenes.get('Goose_Polished_v02')
print('scene',s.name if s else None,'active',bpy.context.scene.name)
for o in sorted(s.objects,key=lambda x:x.name):
 print(o.name,o.type,'hidden',o.hide_render,'loc',tuple(round(v,3) for v in o.location),'parent',o.parent.name if o.parent else None,'verts',len(o.data.vertices) if o.type=='MESH' else '-')
print('existing actions',[(a.name,len(a.fcurves) if hasattr(a,'fcurves') else '?') for a in bpy.data.actions])
