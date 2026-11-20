import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def evaluated(obj):
    bpy.context.view_layer.update()
    ob=obj.evaluated_get(bpy.context.evaluated_depsgraph_get());data=ob.to_mesh()
    points=[ob.matrix_world@v.co for v in data.vertices];polygons=[list(p.vertices) for p in data.polygons]
    ob.to_mesh_clear();return points,polygons

def inside(bvh,point):
    direction=Vector((.917,.273,.291)).normalized();origin=point.copy();crossings=0
    for _ in range(32):
        hit,_,_,_=bvh.ray_cast(origin,direction,10.0)
        if hit is None:return crossings%2==1
        crossings+=1;origin=hit+direction*.000001
    raise RuntimeError('Ambiguous ray parity')

def setup(mesh,rig):
    rig.data.pose_position='REST';rest,_=evaluated(mesh);rig.data.pose_position='POSE'
    region={v.index for v in mesh.data.vertices if abs((mesh.matrix_basis@v.co).x)>.58 and -.12<(mesh.matrix_basis@v.co).z<.26 and abs((mesh.matrix_basis@v.co).y)<.27}
    edges=[(e.vertices[0],e.vertices[1]) for e in mesh.data.edges if all(i in region for i in e.vertices) and (rest[e.vertices[0]]-rest[e.vertices[1]]).length>.002]
    hand_ids={side:[v.index for v in mesh.data.vertices if sign*(mesh.matrix_basis@v.co).x>.705 and -.05<(mesh.matrix_basis@v.co).z<.17] for side,sign in [('L',1),('R',-1)]}
    bar_points,bar_polys=evaluated(bpy.data.objects['Handlebar']);bar_bvh=BVHTree.FromPolygons(bar_points,bar_polys)
    return rest,edges,hand_ids,bar_bvh

def measure(mesh,setup_data,details=False):
    rest,edges,hand_ids,bar_bvh=setup_data;points,polys=evaluated(mesh)
    ratios=sorted((points[a]-points[b]).length/(rest[a]-rest[b]).length for a,b in edges)
    contacts={}
    for side,ids in hand_ids.items():
        signed=[];bad=[]
        for i in ids:
            _,_,_,distance=bar_bvh.find_nearest(points[i]);distance=-distance if inside(bar_bvh,points[i]) else distance;signed.append(distance)
            if distance<-.0002:bad.append({'id':i,'distance':distance,'rest':list(mesh.matrix_basis@mesh.data.vertices[i].co),'world':list(points[i])})
        contacts[side]={'sampled_vertices':len(ids),'vertices_inside_over_1mm':sum(d<-.001 for d in signed),'max_depth_m':max(0,-min(signed)),
                        'min_surface_distance_m':min(abs(d) for d in signed)}
        if details:contacts[side]['inside_vertices']=bad
    overlaps=BVHTree.FromPolygons(points,polys).overlap(bar_bvh)
    def is_hand_face(index):
        return any(abs((mesh.matrix_basis@mesh.data.vertices[i].co).x)>.58 and -.12<(mesh.matrix_basis@mesh.data.vertices[i].co).z<.26 for i in polys[index])
    hand_crossings=sum(is_hand_face(a) for a,_ in overlaps)
    return {'edge_count':len(edges),'edge_p95':ratios[int(.95*(len(ratios)-1))],'edge_max':max(ratios),'edges_over_2':sum(r>2 for r in ratios),
            'bar_surface_crossing_face_pairs':len(overlaps),'hand_bar_crossing_face_pairs':hand_crossings,
            'other_body_bar_crossing_face_pairs':len(overlaps)-hand_crossings,'hands':contacts}

if __name__=='__main__':
    import json
    from pathlib import Path
    root=Path(__file__).resolve().parent
    bpy.ops.wm.open_mainfile(filepath=str(root/'grip_repair_v01/Pig_Grip_Repair_Work.blend'))
    rig=bpy.data.objects['Pig_TestRig'];mesh=bpy.data.objects['Pig_TestMesh']
    report=measure(mesh,setup(mesh,rig),True)
    (root/'grip_repair_v01/static_contacts.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report),flush=True)
