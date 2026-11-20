import bpy, os, math
from mathutils import Vector
folder=os.path.dirname(os.path.abspath(__file__))
o=next(x for x in bpy.context.scene.objects if x.type=='MESH')
mat=o.data.materials[0]; fixed=mat.copy();fixed.name='Nose_Color_Repair_Trial'
nodes=fixed.node_tree.nodes; links=fixed.node_tree.links
shader=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
tex=next(n for n in nodes if n.bl_idname=='ShaderNodeTexImage' and n.image)
for link in list(shader.inputs['Base Color'].links):links.remove(link)
hsv=nodes.new('ShaderNodeHueSaturation');hsv.inputs['Saturation'].default_value=.12
links.new(tex.outputs['Color'],hsv.inputs['Color']);links.new(hsv.outputs['Color'],shader.inputs['Base Color'])
o.data.materials.append(fixed); slot=len(o.data.materials)-1
points=[o.matrix_world@v.co for v in o.data.vertices];mn=[min(p[i] for p in points) for i in range(3)];mx=[max(p[i] for p in points) for i in range(3)]
im=tex.image; pix=im.pixels[:];w,h=im.size;uv=o.data.uv_layers.active.data;count=0
for face in o.data.polygons:
 p=o.matrix_world@face.center;n=[(p[i]-mn[i])/(mx[i]-mn[i]) for i in range(3)]
 if not (n[0]>.88 and .35<n[1]<.65 and .725<n[2]<.785):continue
 blue=0
 for li in face.loop_indices:
  t=uv[li].uv;x=max(0,min(w-1,int(t.x*w)));y=max(0,min(h-1,int(t.y*h)));k=(y*w+x)*4;r,g,b=pix[k:k+3]
  if b>r*1.30 and b>g*1.15 and b>.25:blue+=1
 if blue>=max(1,len(face.loop_indices)//2):face.material_index=slot;count+=1
if not count:raise RuntimeError('No nose faces matched')
scene=bpy.context.scene;scene.render.filepath=os.path.join(folder,'nose_repair_preview.png');bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(folder,'Tripo_LocalRepair_Trial.blend'))
print('NOSE_FIXED_FACES',count)
