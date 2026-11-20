import bpy, json
from mathutils import Vector
o=next(x for x in bpy.context.scene.objects if x.type=='MESH')
pts=[o.matrix_world@v.co for v in o.data.vertices]
mn=[min(p[i] for p in pts) for i in range(3)];mx=[max(p[i] for p in pts) for i in range(3)]
print('BOUNDS',mn,mx)
im=next(i for i in bpy.data.images if i.size[0]==1024);pix=im.pixels[:];w,h=im.size
uv=o.data.uv_layers.active.data; result={}
for face in o.data.polygons:
 p=o.matrix_world@face.center
 for li in face.loop_indices:
  t=uv[li].uv; ix=max(0,min(w-1,int(t.x*w)));iy=max(0,min(h-1,int(t.y*h)));k=(iy*w+ix)*4;c=pix[k:k+3]
  n=tuple(round((p[i]-mn[i])/(mx[i]-mn[i]),2) for i in range(3))
  for name,yes in [('nose',n[0]>.8 and n[2]>.55 and .35<n[1]<.65),('shoes',n[2]<.16),('hands',.22<n[2]<.55 and (n[1]<.2 or n[1]>.8))]:
   if yes and (max(c)-min(c)>.2 or max(c)>.7): result.setdefault(name,[]).append((n,tuple(round(x,2) for x in c),tuple(round(x,3) for x in t)))
for key,values in result.items():print(key,'count',len(values),'examples',values[:30])
blue=[x for x in result.get('nose',[]) if x[0][2]>.66 and x[1][2]>x[1][0]*1.3 and x[1][2]>.25]
print('NOSE_BLUE',len(blue),'EXAMPLES',blue[:60])
