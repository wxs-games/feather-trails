# -*- coding: utf-8 -*-
# 按用户参考图重建装饰模型 v2：草丛/花朵/石头
# 参考：Reference/ref_1(草丛) ref_2(花朵) ref_3(石头)；数据：analyze_refs.ps1 输出
# 用法：blender.exe -b -P create_props_v02.py
import bpy, math, os, random

root = os.path.dirname(os.path.abspath(__file__))

# 参考图取色（主色聚类结果）
DEEP_GREEN = (0x2E/255.0, 0x7D/255.0, 0x32/255.0, 1.0)   # 草叶主色（ref_1 #287828 邻域，对齐 Art Bible 辅色）
LIME_TIP   = (0x7C/255.0, 0xB3/255.0, 0x42/255.0, 1.0)   # 叶尖亮黄绿（ref_1 #78C828 柔化）
PETAL_WHITE= (1.0, 1.0, 1.0, 1.0)                         # 花瓣白（ref_2）
HEART_YELLOW=(0xF9/255.0, 0xA8/255.0, 0x25/255.0, 1.0)   # 花心暖黄
STEM_GREEN = (0x55/255.0, 0x8B/255.0, 0x2F/255.0, 1.0)   # 茎/叶绿
ROCK_DARK  = (0x5A/255.0, 0x5A/255.0, 0x54/255.0, 1.0)   # 石头暗面（ref_3 #505050 邻域）
ROCK_LIGHT = (0x9A/255.0, 0x9A/255.0, 0x8C/255.0, 1.0)   # 石头亮面/青苔调（#787850 邻域）

def make_material(name, rgba):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = None
    for node in mat.node_tree.nodes:
        if node.type == 'BSDF_PRINCIPLED':
            bsdf = node
            break
    bsdf.inputs['Base Color'].default_value = rgba
    bsdf.inputs['Roughness'].default_value = 0.9
    return mat

def finish(obj):
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for poly in obj.data.polygons:
        poly.use_smooth = False
    return obj

def export(obj, blend_path, fbx_path):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    bpy.ops.export_scene.fbx(filepath=fbx_path, use_selection=True, object_types={'MESH'},
                             axis_forward='-Z', axis_up='Y', apply_unit_scale=True)

def build_grass_tuft_v02(name, dark_mat, tip_mat):
    # 16 叶双色：下段深绿、上段亮黄绿叶尖；茂密团簇，叶尖外弯
    random.seed(21)
    verts, faces = [], []
    for b in range(16):
        ang = b * (math.pi * 2.0 / 16) + random.uniform(-0.22, 0.22)
        rr = random.uniform(0.0, 0.09)
        cx, cy = math.cos(ang) * rr, math.sin(ang) * rr
        height = random.uniform(0.28, 0.52)
        lean = random.uniform(0.30, 0.55)
        tipx = cx + math.cos(ang) * lean * height
        tipy = cy + math.sin(ang) * lean * height
        px, py = math.cos(ang + math.pi / 2), math.sin(ang + math.pi / 2)
        w0, w1 = 0.030, 0.012
        bl = len(verts); verts.append((cx - px*w0, cy - py*w0, 0.0))
        br = len(verts); verts.append((cx + px*w0, cy + py*w0, 0.0))
        ml = len(verts); verts.append((cx*0.5 + tipx*0.5 - px*w1, cy*0.5 + tipy*0.5 - py*w1, height*0.5))
        mr = len(verts); verts.append((cx*0.5 + tipx*0.5 + px*w1, cy*0.5 + tipy*0.5 + py*w1, height*0.5))
        t  = len(verts); verts.append((tipx + math.cos(ang)*0.02, tipy + math.sin(ang)*0.02, height))
        faces.append((bl, br, mr)); faces.append((bl, mr, ml))      # 槽0 深绿
        faces.append((ml, mr, t))                                    # 槽1 亮尖
    mesh = bpy.data.meshes.new(name + 'Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(dark_mat)
    mesh.materials.append(tip_mat)
    for poly in mesh.polygons:
        poly.material_index = 0 if poly.index < 32 else 1
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish(obj)

def build_flower_v02(name, stem_mat, petal_mat, heart_mat):
    # 花头大（白瓣 8 片+黄花心），茎短带 2 小叶；总高约 0.45
    verts, faces = [], []
    stem_h = 0.20
    r_stem = 0.013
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
    for leaf_ang in (0.9, 0.9 + math.pi):
        lx, ly = math.cos(leaf_ang), math.sin(leaf_ang)
        p0 = len(verts); verts.append((lx * 0.015, ly * 0.015, stem_h * 0.55))
        p1 = len(verts); verts.append((lx * 0.10, ly * 0.10, stem_h * 0.62))
        p2 = len(verts); verts.append((lx * 0.06, ly * 0.06, stem_h * 0.75))
        faces.append((p0, p1, p2))
    center = len(verts); verts.append((0.0, 0.0, stem_h))
    disc = []
    r_disc = 0.040
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        disc.append(len(verts)); verts.append((math.cos(a) * r_disc, math.sin(a) * r_disc, stem_h + 0.010))
    for i in range(8):
        j = (i + 1) % 8
        faces.append((center, disc[j], disc[i]))
    r_petal, w_petal = 0.105, 0.040
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        ux, uy = math.cos(a), math.sin(a)
        px, py = -uy, ux
        ix, iy = ux * r_disc * 0.85, uy * r_disc * 0.85
        ox, oy = ux * (r_disc + r_petal), uy * (r_disc + r_petal)
        p = len(verts)
        verts.append((ix - px*w_petal, iy - py*w_petal, stem_h + 0.008))
        verts.append((ix + px*w_petal, iy + py*w_petal, stem_h + 0.008))
        verts.append((ox + px*w_petal, oy + py*w_petal, stem_h + 0.034))
        verts.append((ox - px*w_petal, oy - py*w_petal, stem_h + 0.034))
        faces.append((p, p+1, p+2)); faces.append((p, p+2, p+3))
    mesh = bpy.data.meshes.new(name + 'Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    stem_face_count = 12 + 2              # 茎 12 面 + 叶 2 面
    heart_face_count = 8                  # 花心 8 面
    mesh.materials.append(stem_mat)       # 槽0
    mesh.materials.append(heart_mat)      # 槽1
    mesh.materials.append(petal_mat)      # 槽2
    for poly in mesh.polygons:
        if poly.index < stem_face_count:
            poly.material_index = 0
        elif poly.index < stem_face_count + heart_face_count:
            poly.material_index = 1
        else:
            poly.material_index = 2
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish(obj)

def build_rock_v01(name, dark_mat, light_mat):
    # 圆顶平底多面体：6 边底环 + 6 中环（外扩+随机高）+ 1 顶点；下半暗、上半亮
    random.seed(33)
    verts, faces = [], []
    r_base = 0.26
    ring0 = []
    for i in range(6):
        a = i * math.pi / 3 + random.uniform(-0.1, 0.1)
        ring0.append(len(verts))
        verts.append((math.cos(a) * r_base * random.uniform(0.85, 1.1), math.sin(a) * r_base * random.uniform(0.85, 1.1), 0.0))
    ring1 = []
    for i in range(6):
        a = i * math.pi / 3 + random.uniform(-0.1, 0.1)
        ring1.append(len(verts))
        verts.append((math.cos(a) * r_base * random.uniform(0.9, 1.15), math.sin(a) * r_base * random.uniform(0.9, 1.15), random.uniform(0.16, 0.24)))
    top = len(verts); verts.append((random.uniform(-0.04, 0.04), random.uniform(-0.04, 0.04), 0.32))
    for i in range(6):
        j = (i + 1) % 6
        faces.append((ring0[i], ring0[j], ring1[j]))
        faces.append((ring0[i], ring1[j], ring1[i]))
        faces.append((ring1[i], ring1[j], top))
    mesh = bpy.data.meshes.new(name + 'Mesh')
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(dark_mat)
    mesh.materials.append(light_mat)
    for poly in mesh.polygons:
        poly.material_index = 0 if poly.index < 12 else 1
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return finish(obj)

# ---------- 生成并导出三个模型 ----------
for existing in list(bpy.data.objects):
    bpy.data.objects.remove(existing, do_unlink=True)

m_grass_dark = make_material('GrassTuft_Mat', DEEP_GREEN)
m_grass_tip  = make_material('GrassTip_Mat', LIME_TIP)
tuft = build_grass_tuft_v02('env_ch01_grass_tuft_v02', m_grass_dark, m_grass_tip)
tuft_faces = len(tuft.data.polygons)
export(tuft,
       os.path.join(root, 'env_ch01_grass_tuft_v02.blend'),
       os.path.join(root, 'env_ch01_grass_tuft_v02.fbx'))

bpy.ops.wm.read_homefile(use_empty=True)
for existing in list(bpy.data.objects):
    bpy.data.objects.remove(existing, do_unlink=True)

m_stem  = make_material('Flower_Stem_Mat', STEM_GREEN)
m_heart = make_material('Flower_Heart_Mat', HEART_YELLOW)
m_petal = make_material('Flower_Petal_Mat', PETAL_WHITE)
flower = build_flower_v02('env_ch01_flower_v02', m_stem, m_petal, m_heart)
flower_faces = len(flower.data.polygons)
export(flower,
       os.path.join(root, 'env_ch01_flower_v02.blend'),
       os.path.join(root, 'env_ch01_flower_v02.fbx'))

bpy.ops.wm.read_homefile(use_empty=True)
for existing in list(bpy.data.objects):
    bpy.data.objects.remove(existing, do_unlink=True)

m_rock_dark  = make_material('Rock_Mat', ROCK_DARK)
m_rock_light = make_material('Rock_Top_Mat', ROCK_LIGHT)
rock = build_rock_v01('env_ch01_rock_v01', m_rock_dark, m_rock_light)
rock_faces = len(rock.data.polygons)
export(rock,
       os.path.join(root, 'env_ch01_rock_v01.blend'),
       os.path.join(root, 'env_ch01_rock_v01.fbx'))

print('PROPS_V2_DONE tuft=%d flower=%d rock=%d' % (tuft_faces, flower_faces, rock_faces))


