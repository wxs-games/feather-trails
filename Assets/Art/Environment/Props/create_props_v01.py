# -*- coding: utf-8 -*-
# 生成第 1 章场景装饰：草丛与花朵（低模，移动端）
# 用法：blender.exe -b -P create_props_v01.py
# 产物（同目录）：env_ch01_grass_tuft_v01.blend/.fbx、env_ch01_flower_v01.blend/.fbx
# 规范：Docs/art/art-bible.md §3.1 色板 / §8 命名 env_ch01_{物件}
import bpy, math, os, random

root = os.path.dirname(os.path.abspath(__file__))

# Art Bible 色板
DEEP_GREEN = (0x2E/255.0, 0x7D/255.0, 0x32/255.0, 1.0)   # 辅色：场景草地
MID_GREEN = (0x43/255.0, 0x8A/255.0, 0x47/255.0, 1.0)    # 草叶亮面（深绿邻域）
WHITE = (1.0, 1.0, 1.0, 1.0)                              # 花瓣
STEM_GREEN = (0x38/255.0, 0x6E/255.0, 0x3C/255.0, 1.0)   # 茎/花蕊

def make_material(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = None
    for node in mat.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break
    if bsdf is None:
        raise RuntimeError('Principled BSDF not found')
    bsdf.inputs['Base Color'].default_value = rgba
    bsdf.inputs['Roughness'].default_value = 0.9
    return mat

def build_grass_tuft(name, grass_mat):
    # 8 片草叶，每片 3 三角面；底宽尖细、向外倾斜、随机高差
    random.seed(7)
    verts, faces = [], []
    for b in range(8):
        ang = b * (math.pi * 2.0 / 8) + random.uniform(-0.25, 0.25)
        lean = random.uniform(0.18, 0.42)
        height = random.uniform(0.30, 0.46)
        cx, cy = math.cos(ang) * 0.05, math.sin(ang) * 0.05
        tipx = cx + math.cos(ang) * lean * height
        tipy = cy + math.sin(ang) * lean * height
        px, py = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
        w0, w1 = 0.028, 0.006
        a = len(verts); verts.append((cx - px*w0, cy - py*w0, 0.0))
        b1 = len(verts); verts.append((cx + px*w0, cy + py*w0, 0.0))
        c = len(verts); verts.append((cx*0.55+tipx*0.45 - px*w1, cy*0.55+tipy*0.45 - py*w1, height*0.55))
        d = len(verts); verts.append((cx*0.55+tipx*0.45 + px*w1, cy*0.55+tipy*0.45 + py*w1, height*0.55))
        e = len(verts); verts.append((tipx, tipy, height))
        faces.append((a, b1, d)); faces.append((a, d, c)); faces.append((c, d, e))
    mesh = bpy.data.meshes.new(name + 'Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(grass_mat)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for poly in mesh.polygons:
        poly.use_smooth = False
    return obj

def build_flower(name, stem_mat, petal_mat):
    # 茎（6 边棱柱）+ 花蕊盘 + 6 花瓣（各 2 三角面），总约 40 面
    verts, faces = [], []
    stem_h = 0.26
    r_stem = 0.012
    ring0 = [len(verts) + i for i in range(6)]
    for i in range(6):
        a = i * math.pi / 3
        verts.append((math.cos(a) * r_stem, math.sin(a) * r_stem, 0.0))
    ring1 = [len(verts) + i for i in range(6)]
    for i in range(6):
        a = i * math.pi / 3 + 0.15
        verts.append((math.cos(a) * r_stem * 0.8, math.sin(a) * r_stem * 0.8, stem_h))
    for i in range(6):
        j = (i + 1) % 6
        faces.append((ring0[i], ring0[j], ring1[j])); faces.append((ring0[i], ring1[j], ring1[i]))
    center = len(verts); verts.append((0.0, 0.0, stem_h))
    disc = []
    r_disc = 0.035
    for i in range(6):
        a = i * math.pi / 3 + 0.15
        disc.append(len(verts)); verts.append((math.cos(a) * r_disc, math.sin(a) * r_disc, stem_h + 0.008))
    for i in range(6):
        j = (i + 1) % 6
        faces.append((center, disc[j], disc[i]))
    # 花瓣：6 片四边形，向外展开微翘
    r_petal, w_petal = 0.085, 0.030
    for i in range(6):
        a = i * math.pi / 3 + 0.15
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        ix, iy = ux * r_disc * 0.9, uy * r_disc * 0.9
        ox, oy = ux * (r_disc + r_petal), uy * (r_disc + r_petal)
        p = len(verts)
        verts.append((ix - px*w_petal, iy - py*w_petal, stem_h + 0.006))
        verts.append((ix + px*w_petal, iy + py*w_petal, stem_h + 0.006))
        verts.append((ox + px*w_petal, oy + py*w_petal, stem_h + 0.030))
        verts.append((ox - px*w_petal, oy - py*w_petal, stem_h + 0.030))
        faces.append((p, p+1, p+2)); faces.append((p, p+2, p+3))
    mesh = bpy.data.meshes.new(name + 'Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(stem_mat)    # 槽 0：茎+蕊
    mesh.materials.append(petal_mat)   # 槽 1：花瓣
    stem_face_count = len(faces) - 12
    for poly in mesh.polygons:
        poly.material_index = 0 if poly.index < stem_face_count else 1
        poly.use_smooth = False
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    return obj

def export(obj, blend_path, fbx_path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True, object_types={'MESH'},
                             axis_forward='-Z', axis_up='Y', apply_unit_scale=True)

for existing in list(bpy.data.objects):
    bpy.data.objects.remove(existing, do_unlink=True)

mat_grass = make_material('GrassTuft_Mat', MID_GREEN)
tuft = build_grass_tuft('env_ch01_grass_tuft_v01', mat_grass)
tuft_faces = len(tuft.data.polygons)
export(tuft,
       os.path.join(root, 'env_ch01_grass_tuft_v01.blend'),
       os.path.join(root, 'env_ch01_grass_tuft_v01.fbx'))

bpy.ops.wm.read_homefile(use_empty=True)
for existing in list(bpy.data.objects):
    bpy.data.objects.remove(existing, do_unlink=True)
mat_stem = make_material('Flower_Stem_Mat', STEM_GREEN)
mat_petal = make_material('Flower_Petal_Mat', WHITE)
flower = build_flower('env_ch01_flower_v01', mat_stem, mat_petal)
flower_faces = len(flower.data.polygons)
export(flower,
       os.path.join(root, 'env_ch01_flower_v01.blend'),
       os.path.join(root, 'env_ch01_flower_v01.fbx'))

print('PROPS_DONE tuft_faces=%d flower_faces=%d' % (tuft_faces, flower_faces))
