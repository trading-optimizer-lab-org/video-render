# Escena grua_v2: 3 planos representativos corregidos tras preview v1 (288 frames = 12s @ 24fps)
# Correcciones v1 -> v2:
#   1) Fondo limpio (Light Path Is Camera Ray -> degradado gris-azul nublado realista, sin arboles gigantes ni efecto maqueta).
#   2) Sin textura de chapa lagrimada (diamond plate) en tubos ni orejas: acero liso mate/satinado desgastado (rusty_metal_02 sutil).
#   3) B3: casquillo/anillo de orificio real en la oreja delantera para que el pasador SALGA claramente de un agujero abierto.
#   4) Encuadres mas abiertos en B1, B2 y B3 para lectura instantanea incluso en juez mudo.

import bpy, bmesh, math, os, sys, time, urllib.request
from mathutils import Vector

D = bpy.data
FPS = 24
TOTAL = 288

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

ASSETS_DIR = os.path.abspath('assets_grua')
os.makedirs(ASSETS_DIR, exist_ok=True)

def dl_asset(url, filename):
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        req = urllib.request.Request(url, headers={'User-Agent': 'video-grua-scene'})
        data = urllib.request.urlopen(req, timeout=90).read()
        with open(path, 'wb') as f:
            f.write(data)
        print(f'DL {filename} {len(data)} bytes', flush=True)
    return path

glb_path = dl_asset('https://models.vinish.dev/construction/tower-crane.glb', 'tower-crane.glb')
hdri_path = dl_asset('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/urban_street_01_2k.hdr', 'urban_street_01_2k.hdr')

PH = {
    'asph_diff': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_diff_2k.jpg',
    'asph_rough': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_rough_2k.jpg',
    'asph_nor': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_nor_gl_2k.jpg',
    'rust_diff': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_diff_2k.jpg',
    'rust_rough': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_rough_2k.jpg',
    'rust_nor': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_nor_gl_2k.jpg',
}
TEX = {k: dl_asset(u, f'{k}.jpg') for k, u in PH.items()}

def make_pbr_tex(name, diff_k, rough_k, nor_k, scale=1.0, rough_mult=1.0,
                 tint=None, tint_fac=0.0, coat=0.0, nor_strength=0.35, metal_val=0.0):
    M = D.materials.get(name) or D.materials.new(name)
    M.use_nodes = True
    nt = M.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])

    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    def img_node(path, cs):
        im = D.images.load(path, check_existing=True)
        im.colorspace_settings.name = cs
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = im
        n.projection = 'BOX'
        n.projection_blend = 0.28
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n

    td = img_node(TEX[diff_k], 'sRGB')
    if tint is not None and tint_fac > 0:
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        mix.inputs['Factor'].default_value = tint_fac
        mix.inputs['B'].default_value = (*tint, 1.0)
        nt.links.new(td.outputs['Color'], mix.inputs['A'])
        nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    else:
        nt.links.new(td.outputs['Color'], bsdf.inputs['Base Color'])

    tr = img_node(TEX[rough_k], 'Non-Color')
    mr = nt.nodes.new('ShaderNodeMath')
    mr.operation = 'MULTIPLY'
    mr.use_clamp = True
    mr.inputs[1].default_value = rough_mult
    nt.links.new(tr.outputs['Color'], mr.inputs[0])
    nt.links.new(mr.outputs['Value'], bsdf.inputs['Roughness'])

    tn = img_node(TEX[nor_k], 'Non-Color')
    nm = nt.nodes.new('ShaderNodeNormalMap')
    nm.inputs['Strength'].default_value = nor_strength
    nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
    nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])

    bsdf.inputs['Metallic'].default_value = metal_val
    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.18
    return M

def make_solid(name, color, metallic=0.0, rough=0.35, coat=0.0, trans=0.0, ior=1.45, emit=None, emit_str=0.0):
    M = D.materials.get(name) or D.materials.new(name)
    M.use_nodes = True
    nt = M.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.inputs['Base Color'].default_value = (*color, 1.0)
    bsdf.inputs['Metallic'].default_value = metallic
    bsdf.inputs['Roughness'].default_value = rough
    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.14
    if trans > 0:
        bsdf.inputs['Transmission Weight'].default_value = trans
        bsdf.inputs['IOR'].default_value = ior
    if emit and emit_str > 0:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_str
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return M

# Smooth weathered industrial materials (NO diamond treadplate!)
MAT_ASPH = make_pbr_tex('MAT_ASPH', 'asph_diff', 'asph_rough', 'asph_nor', scale=0.14, rough_mult=0.78, tint=(0.12, 0.13, 0.15), tint_fac=0.45, nor_strength=0.65)
MAT_CONC = make_pbr_tex('MAT_CONC', 'asph_diff', 'asph_rough', 'asph_nor', scale=0.28, rough_mult=1.05, tint=(0.44, 0.45, 0.46), tint_fac=0.76, nor_strength=0.42)
MAT_MAST_FIXED = make_pbr_tex('MAT_MAST_FIXED', 'rust_diff', 'rust_rough', 'rust_nor', scale=0.55, rough_mult=0.80, tint=(0.46, 0.13, 0.09), tint_fac=0.80, metal_val=0.82, coat=0.12, nor_strength=0.24)
MAT_CAGE_YELLOW = make_pbr_tex('MAT_CAGE_YELLOW', 'rust_diff', 'rust_rough', 'rust_nor', scale=0.45, rough_mult=0.62, tint=(0.86, 0.58, 0.04), tint_fac=0.86, metal_val=0.32, coat=0.35, nor_strength=0.16)
MAT_NEW_MAST = make_pbr_tex('MAT_NEW_MAST', 'rust_diff', 'rust_rough', 'rust_nor', scale=0.60, rough_mult=0.65, tint=(0.68, 0.72, 0.76), tint_fac=0.82, metal_val=0.88, coat=0.15, nor_strength=0.18)
MAT_DARK_STEEL = make_pbr_tex('MAT_DARK_STEEL', 'rust_diff', 'rust_rough', 'rust_nor', scale=0.75, rough_mult=0.76, tint=(0.14, 0.17, 0.21), tint_fac=0.82, metal_val=0.88, nor_strength=0.22)
MAT_BORE_DARK = make_solid('MAT_BORE_DARK', (0.015, 0.018, 0.022), metallic=0.2, rough=0.85)
MAT_CHROME = make_solid('MAT_CHROME', (0.88, 0.90, 0.92), metallic=1.0, rough=0.10)
MAT_PIN_HERO = make_solid('MAT_PIN_HERO', (0.20, 0.48, 0.64), metallic=0.90, rough=0.28, coat=0.08)
MAT_SLEEVE_AMBER = make_solid('MAT_SLEEVE_AMBER', (0.82, 0.42, 0.10), metallic=0.68, rough=0.34, coat=0.08)
MAT_FACADE = make_pbr_tex('MAT_FACADE', 'asph_diff', 'asph_rough', 'asph_nor', scale=0.22, rough_mult=0.92, tint=(0.30, 0.33, 0.36), tint_fac=0.72, nor_strength=0.28)
MAT_GLASS = make_solid('MAT_GLASS', (0.84, 0.91, 0.96), metallic=0.0, rough=0.04, trans=0.92, ior=1.50)

def get_col(name):
    c = D.collections.get(name) or D.collections.new(name)
    if c.name not in S.collection.children:
        S.collection.children.link(c)
    return c

def add_beveled_box(name, size, loc, col, mat, rot=(0, 0, 0), bevel=0.015, segs=2, parent=None):
    mesh = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=segs, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = D.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj

def add_cyl(name, r, h, loc, col, mat, rot=(0, 0, 0), segs=32, bevel=0.008, parent=None):
    mesh = D.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h)
    if bevel > 0:
        cap_edges = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4]
        if cap_edges:
            bmesh.ops.bevel(bm, geom=cap_edges, offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    bm.to_mesh(mesh)
    bm.free()
    for p in mesh.polygons:
        p.use_smooth = True
    obj = D.objects.new(name, mesh)
    obj.location = loc
    obj.rotation_euler = rot
    obj.data.materials.append(mat)
    col.objects.link(obj)
    if parent:
        obj.parent = parent
    return obj

def add_perforated_plate(name, w, h, thick, hole_r, loc, col, mat, hole_z=0.0):
    plate = add_beveled_box(name, (w, thick, h), loc, col, mat, bevel=0.016, segs=2)
    cutter = add_cyl(f'{name}_cutter', hole_r, thick * 2.5, (loc[0], loc[1], loc[2] + hole_z), col, mat, rot=(math.pi/2, 0, 0), segs=36, bevel=0)
    mod = plate.modifiers.new('Hole', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    eval_obj = plate.evaluated_get(depsgraph)
    new_mesh = D.meshes.new_from_object(eval_obj)
    for p in new_mesh.polygons:
        p.use_smooth = False
    plate.modifiers.clear()
    plate.data = new_mesh
    D.objects.remove(cutter, do_unlink=True)
    return plate

def build_lattice_section(name, col, mat, width=1.8, height=3.0, chord_r=0.088, brace_r=0.044, bays=2, origin=(0,0,0)):
    root = D.objects.new(name, None)
    root.location = origin
    col.objects.link(root)
    hw = width / 2.0
    for sx in (-hw, hw):
        for sy in (-hw, hw):
            add_cyl(f'{name}_ch_{sx}_{sy}', chord_r, height, (sx, sy, height/2.0), col, mat, segs=18, bevel=0.006, parent=root)
            for zf in (0.04, height - 0.04):
                add_beveled_box(f'{name}_fl', (0.28, 0.28, 0.08), (sx, sy, zf), col, MAT_DARK_STEEL, bevel=0.008, parent=root)
    bh = height / bays
    for b in range(bays + 1):
        zpos = 0.14 if b == 0 else (height - 0.14 if b == bays else b * bh)
        for sy in (-hw, hw):
            add_cyl(f'{name}_hx', brace_r, width, (0, sy, zpos), col, mat, rot=(0, math.pi/2, 0), segs=12, bevel=0, parent=root)
        for sx in (-hw, hw):
            add_cyl(f'{name}_hy', brace_r, width, (sx, 0, zpos), col, mat, rot=(math.pi/2, 0, 0), segs=12, bevel=0, parent=root)
    diag_len = math.sqrt(width*width + bh*bh)
    diag_ang = math.atan2(width, bh)
    for b in range(bays):
        zc = (b + 0.5) * bh
        sgn = 1 if b % 2 == 0 else -1
        for sy in (-hw, hw):
            add_cyl(f'{name}_dx', brace_r, diag_len, (0, sy, zc), col, mat, rot=(0, sgn * diag_ang, 0), segs=10, bevel=0, parent=root)
        for sx in (-hw, hw):
            add_cyl(f'{name}_dy', brace_r, diag_len, (sx, 0, zc), col, mat, rot=(sgn * diag_ang, 0, 0), segs=10, bevel=0, parent=root)
    return root

def add_area(name, loc, target, energy, color, size, col):
    ld = D.lights.new(name, 'AREA')
    ld.energy = energy; ld.color = color; ld.size = size
    lo = D.objects.new(name, ld); lo.location = loc
    lo.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    col.objects.link(lo)
    return lo

# =========================================================================
# B1: EXTERIOR / OBRA (tower-crane.glb vinish.dev CC BY 4.0)
# =========================================================================
COL_B1 = get_col('SCENE_B1')
before = set(D.objects)
bpy.ops.import_scene.gltf(filepath=glb_path)
bpy.context.view_layer.update()
imp = [o for o in D.objects if o not in before]
for o in imp:
    for c in list(o.users_collection): c.objects.unlink(o)
    COL_B1.objects.link(o)

pts = [o.matrix_world @ Vector(c) for o in imp if o.type == 'MESH' for c in o.bound_box]
c_min = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
c_max = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
crane_h = c_max.z - c_min.z
for o in imp:
    if o.parent is None: o.location.z -= c_min.z
bpy.context.view_layer.update()

for mat in D.materials:
    if mat.name.startswith('Glass') and mat.use_nodes:
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.84, 0.91, 0.96, 1.0)
            bsdf.inputs['Roughness'].default_value = 0.05
            bsdf.inputs['Transmission Weight'].default_value = 0.92
    elif mat.name.startswith('Paint_Yellow') and mat.use_nodes:
        bsdf = mat.node_tree.nodes.get('Principled BSDF')
        if bsdf:
            bsdf.inputs['Base Color'].default_value = (0.82, 0.56, 0.05, 1.0)
            bsdf.inputs['Metallic'].default_value = 0.30
            bsdf.inputs['Roughness'].default_value = 0.34
            bsdf.inputs['Coat Weight'].default_value = 0.25

slew_obj = D.objects.get('Slew')
add_beveled_box('B1_Ground', (280, 280, 0.4), (0, 0, -0.2), COL_B1, MAT_ASPH, bevel=0)
add_beveled_box('B1_Pad', (10, 10, 0.45), (0, 0, 0.22), COL_B1, MAT_CONC, bevel=0.04)
add_beveled_box('B1_Core', (15, 13, crane_h * 0.54), (-16, 9, crane_h * 0.27), COL_B1, MAT_CONC, bevel=0.06)
for fl in range(1, 7):
    add_beveled_box(f'B1_Slab_{fl}', (20, 17, 0.42), (-16, 9, fl * (crane_h * 0.078)), COL_B1, MAT_CONC, bevel=0.03)
# Site context blocks + subtle concrete skyline (NO black monoliths!)
for i, (bx, by, bw, bd, bh) in enumerate([
    (-52, 62, 22, 18, 42), (-18, 78, 28, 20, 52), (24, 70, 24, 18, 36),
    (56, 54, 18, 16, 28), (-68, 30, 16, 20, 24), (44, 18, 14, 12, 16),
]):
    add_beveled_box(f'B1_City_{i}', (bw, bd, bh), (bx, by, bh/2), COL_B1, MAT_FACADE, bevel=0.08)
for i in range(3):
    add_beveled_box(f'B1_Stack_{i}', (4.2, 2.2, 2.4), (10 + i * 5.2, -6, 1.2), COL_B1, MAT_CONC, bevel=0.04)

# =========================================================================
# B2: MECANICA DE TREPADO (X = 200m)
# =========================================================================
OX2 = 200.0
COL_B2 = get_col('SCENE_B2')
# Mast extends down out of frame (high-altitude overcast view, NO dark floor right under the cage!)
build_lattice_section('B2_Mast_Sub', COL_B2, MAT_MAST_FIXED, origin=(OX2, 0, -3.0))
build_lattice_section('B2_Mast_0', COL_B2, MAT_MAST_FIXED, origin=(OX2, 0, 0.0))
build_lattice_section('B2_Mast_1', COL_B2, MAT_MAST_FIXED, origin=(OX2, 0, 3.0))

B2_UPPER = D.objects.new('B2_Upper', None)
B2_UPPER.location = (OX2, 0, 6.0)
COL_B2.objects.link(B2_UPPER)
build_lattice_section('B2_Mast_Top', COL_B2, MAT_MAST_FIXED, height=2.2, origin=(0, 0, 0.0))
D.objects['B2_Mast_Top'].parent = B2_UPPER
add_beveled_box('B2_SlewRing', (2.3, 2.3, 0.45), (0, 0, 2.42), COL_B2, MAT_DARK_STEEL, bevel=0.03, parent=B2_UPPER)
add_beveled_box('B2_Cab', (1.45, 1.85, 2.1), (1.35, -0.45, 3.65), COL_B2, MAT_CAGE_YELLOW, bevel=0.04, parent=B2_UPPER)
add_beveled_box('B2_CabGlass', (0.08, 1.5, 1.45), (2.06, -0.45, 3.85), COL_B2, MAT_GLASS, bevel=0.008, parent=B2_UPPER)
add_beveled_box('B2_JibStub', (8.0, 1.3, 0.9), (3.6, 0, 4.5), COL_B2, MAT_CAGE_YELLOW, bevel=0.03, parent=B2_UPPER)
add_beveled_box('B2_CounterStub', (4.8, 1.25, 0.8), (-3.0, 0, 4.5), COL_B2, MAT_CAGE_YELLOW, bevel=0.03, parent=B2_UPPER)
add_beveled_box('B2_CW', (1.6, 1.8, 2.1), (-4.5, 0, 3.8), COL_B2, MAT_CONC, bevel=0.04, parent=B2_UPPER)

B2_CAGE = D.objects.new('B2_Cage', None)
B2_CAGE.location = (OX2, 0, 3.0)
COL_B2.objects.link(B2_CAGE)
cw, ch = 2.65, 3.85
hc = cw / 2.0
# Open-front telescoping cage: side/back columns + front open slot so new mast slides cleanly inside with ZERO clipping
for sx in (-hc, hc):
    for sy in (-hc, hc):
        add_beveled_box('B2_CageCol', (0.18, 0.18, ch), (sx, sy, ch/2.0), COL_B2, MAT_CAGE_YELLOW, bevel=0.015, parent=B2_CAGE)
for zf in (0.14, ch - 0.14):
    add_beveled_box('B2_BeamBack', (cw + 0.16, 0.22, 0.26), (0, hc, zf), COL_B2, MAT_CAGE_YELLOW, bevel=0.015, parent=B2_CAGE)
    add_beveled_box('B2_BeamLeft', (0.22, cw + 0.16, 0.26), (-hc, 0, zf), COL_B2, MAT_CAGE_YELLOW, bevel=0.015, parent=B2_CAGE)
    add_beveled_box('B2_BeamRight', (0.22, cw + 0.16, 0.26), (hc, 0, zf), COL_B2, MAT_CAGE_YELLOW, bevel=0.015, parent=B2_CAGE)
# Overhead monorail beam shifted cleanly ABOVE the incoming mast top (zero collision with B2_NewMast!)
for sx in (-hc + 0.05, hc - 0.05):
    add_cyl(f'B2_RamBody_{sx}', 0.11, 2.2, (sx, -hc - 0.28, 1.4), COL_B2, MAT_DARK_STEEL, segs=24, bevel=0.01, parent=B2_CAGE)
    add_cyl(f'B2_RamRod_{sx}', 0.068, 2.5, (sx, -hc - 0.28, 2.95), COL_B2, MAT_CHROME, segs=24, bevel=0.008, parent=B2_CAGE)
    add_cyl(f'B2_RamCollar_{sx}', 0.15, 0.22, (sx, -hc - 0.28, 2.52), COL_B2, MAT_SLEEVE_AMBER, segs=24, bevel=0.01, parent=B2_CAGE)
add_beveled_box('B2_Walk', (0.7, cw + 0.4, 0.08), (hc + 0.35, 0, 0.25), COL_B2, MAT_DARK_STEEL, bevel=0.008, parent=B2_CAGE)

B2_NEW = build_lattice_section('B2_NewMast', COL_B2, MAT_NEW_MAST, width=1.74, height=2.92, origin=(OX2, -4.6, 6.04))
add_area('B2_WarmKey', (OX2 + 2.4, -5.5, 8.2), (OX2, 0.0, 5.8), 750, (1.0, 0.84, 0.64), 4.2, COL_B2)
add_area('B2_CoolRim', (OX2 - 7.5, 5.0, 10.5), (OX2, 0.0, 5.8), 1150, (0.68, 0.80, 0.96), 5.5, COL_B2)
add_area('B2_Fill', (OX2 + 6.5, -6.5, 4.8), (OX2, 0.0, 4.8), 480, (0.86, 0.90, 0.96), 4.5, COL_B2)

# =========================================================================
# B3: MACRO DE UNION Y PASADORES CON AGUJERO REAL (X = 400m)
# =========================================================================
OX3 = 400.0
COL_B3 = get_col('SCENE_B3')
add_beveled_box('B3_BackWall', (18, 0.4, 14), (OX3, 3.6, 1.5), COL_B3, MAT_DARK_STEEL, bevel=0)
add_beveled_box('B3_Floor', (18, 12, 0.4), (OX3, 0, -1.6), COL_B3, MAT_ASPH, bevel=0)

add_cyl('B3_LowerChord', 0.24, 2.2, (OX3, 0, -0.5), COL_B3, MAT_MAST_FIXED, segs=32, bevel=0.015)
add_beveled_box('B3_LowerPlate', (0.98, 0.98, 0.14), (OX3, 0, 0.46), COL_B3, MAT_MAST_FIXED, bevel=0.016)
# Perforated steel fork ears with real bore holes (pin passes visibly OUT of the open hole!)
add_perforated_plate('B3_EarFront', 0.76, 0.88, 0.15, 0.152, (OX3, -0.24, 0.88), COL_B3, MAT_DARK_STEEL, hole_z=0.02)
add_perforated_plate('B3_EarBack', 0.76, 0.88, 0.15, 0.152, (OX3, 0.24, 0.88), COL_B3, MAT_DARK_STEEL, hole_z=0.02)
# Dark recessed collar shadow inside hole
add_cyl('B3_HoleRim', 0.168, 0.03, (OX3, -0.32, 0.90), COL_B3, MAT_BORE_DARK, rot=(math.pi/2, 0, 0), segs=32, bevel=0.004)
add_cyl('B3_BraceL', 0.11, 2.4, (OX3 - 1.15, 0.08, -0.45), COL_B3, MAT_MAST_FIXED, rot=(0, math.pi/2, 0), segs=20, bevel=0.008)

B3_UPPER = D.objects.new('B3_Upper', None)
B3_UPPER.location = (OX3, 0, 0.92)
COL_B3.objects.link(B3_UPPER)
add_cyl('B3_UpperChord', 0.24, 2.2, (0, 0, 1.38), COL_B3, MAT_NEW_MAST, segs=32, bevel=0.015, parent=B3_UPPER)
add_beveled_box('B3_UpperPlate', (0.98, 0.98, 0.14), (0, 0, 0.42), COL_B3, MAT_NEW_MAST, bevel=0.016, parent=B3_UPPER)
tongue = add_perforated_plate('B3_Tongue', 0.66, 0.84, 0.26, 0.152, (OX3, 0, 0.90), COL_B3, MAT_NEW_MAST, hole_z=0.0)
tongue.parent = B3_UPPER
tongue.matrix_parent_inverse = B3_UPPER.matrix_world.inverted()

B3_PIN_MAIN = D.objects.new('B3_PinMain', None)
B3_PIN_MAIN.location = (OX3, 0.0, 0.90)
COL_B3.objects.link(B3_PIN_MAIN)
add_cyl('B3_PinShaft', 0.132, 1.24, (0, 0, 0), COL_B3, MAT_PIN_HERO, rot=(math.pi/2, 0, 0), segs=36, bevel=0.012, parent=B3_PIN_MAIN)
add_cyl('B3_PinHead', 0.195, 0.14, (0, -0.60, 0), COL_B3, MAT_PIN_HERO, rot=(math.pi/2, 0, 0), segs=6, bevel=0.012, parent=B3_PIN_MAIN)

B3_SLEEVE = D.objects.new('B3_Sleeve', None)
B3_SLEEVE.location = (OX3, -0.22, 0.90)
COL_B3.objects.link(B3_SLEEVE)
add_cyl('B3_SleeveRing', 0.188, 0.12, (0, -0.18, 0), COL_B3, MAT_SLEEVE_AMBER, rot=(math.pi/2, 0, 0), segs=32, bevel=0.01, parent=B3_SLEEVE)

for bx in (-0.34, 0.34):
    for by in (-0.34, 0.34):
        add_cyl(f'B3_Bolt_{bx}_{by}', 0.044, 0.28, (OX3 + bx, by, 0.46), COL_B3, MAT_CHROME, segs=6, bevel=0.004)

add_area('B3_WarmShear', (OX3 + 2.2, -2.4, 1.85), (OX3, 0.0, 0.90), 220, (1.0, 0.82, 0.62), 2.4, COL_B3)
add_area('B3_CoolRim', (OX3 - 3.0, 1.4, 2.6), (OX3, 0.0, 0.95), 320, (0.64, 0.80, 0.96), 3.0, COL_B3)
add_area('B3_TopSoft', (OX3, -3.2, 3.8), (OX3, 0.0, 0.90), 190, (0.88, 0.92, 0.96), 3.4, COL_B3)

# --- Mundo HDRI real para reflexion + fondo limpio gris-azul nublado para camara (sin arboles gigantes!) ---
world = D.worlds.new('World')
S.world = world
world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
w_out = wn.nodes.new('ShaderNodeOutputWorld')
w_mix = wn.nodes.new('ShaderNodeMixShader')
w_lp = wn.nodes.new('ShaderNodeLightPath')
w_bg_env = wn.nodes.new('ShaderNodeBackground')
w_env = wn.nodes.new('ShaderNodeTexEnvironment')
w_env.image = D.images.load(hdri_path, check_existing=True)
w_bg_env.inputs['Strength'].default_value = 0.85
w_bg_cam = wn.nodes.new('ShaderNodeBackground')
w_bg_cam.inputs['Color'].default_value = (0.36, 0.40, 0.45, 1.0)
w_bg_cam.inputs['Strength'].default_value = 0.95
wn.links.new(w_env.outputs['Color'], w_bg_env.inputs['Color'])
wn.links.new(w_lp.outputs['Is Camera Ray'], w_mix.inputs['Fac'])
wn.links.new(w_bg_env.outputs['Background'], w_mix.inputs[1])
wn.links.new(w_bg_cam.outputs['Background'], w_mix.inputs[2])
wn.links.new(w_mix.outputs['Shader'], w_out.inputs['Surface'])

cam_data = D.cameras.new('Cam')
cam_data.clip_end = 450.0
cam_data.dof.use_dof = True
cam_obj = D.objects.new('Cam', cam_data)
S.collection.objects.link(cam_obj)
S.camera = cam_obj

def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)

def set_frame(f):
    COL_B1.hide_render = (f >= 96)
    COL_B2.hide_render = (f < 96 or f >= 192)
    COL_B3.hide_render = (f < 192)
    if f < 96:
        u = f / 95.0
        w_bg_env.inputs['Strength'].default_value = 0.95
        w_bg_cam.inputs['Color'].default_value = (0.48, 0.52, 0.56, 1.0)
        w_bg_cam.inputs['Strength'].default_value = 0.95
        if slew_obj: slew_obj.rotation_euler.z = 0.14 * math.sin(u * math.pi * 0.7)
        pos = Vector((42.0 - 5.0 * smooth(u), -46.0 + 5.0 * smooth(u), 9.5 + 2.2 * smooth(u)))
        tgt = Vector((-1.0, 2.0, crane_h * 0.56))
        cam_data.lens = 34.0
        cam_data.dof.aperture_fstop = 8.0
        cam_data.dof.focus_distance = (tgt - pos).length
    elif f < 192:
        u = (f - 96) / 95.0
        w_bg_env.inputs['Strength'].default_value = 0.72
        w_bg_cam.inputs['Color'].default_value = (0.36, 0.40, 0.45, 1.0)
        w_bg_cam.inputs['Strength'].default_value = 0.92
        lift = smooth(min(1.0, u / 0.45)) * 2.95
        slide = smooth(max(0.0, min(1.0, (u - 0.35) / 0.55)))
        B2_UPPER.location = (OX2, 0, 6.0 + lift)
        B2_CAGE.location = (OX2, 0, 3.0 + lift)
        B2_NEW.location = (OX2, -5.0 * (1.0 - slide), 6.04)
        pos = Vector((OX2 + 10.6 - 1.4 * smooth(u), -14.2 + 1.2 * smooth(u), 7.8 + 1.2 * smooth(u)))
        tgt = Vector((OX2 - 0.4, -0.8, 6.6 + 0.30 * lift))
        cam_data.lens = 36.0
        cam_data.dof.aperture_fstop = 5.6
        cam_data.dof.focus_distance = (tgt - pos).length
    else:
        u = (f - 192) / 95.0
        w_bg_env.inputs['Strength'].default_value = 0.42
        w_bg_cam.inputs['Color'].default_value = (0.24, 0.28, 0.32, 1.0)
        w_bg_cam.inputs['Strength'].default_value = 0.90
        pull = smooth(min(1.0, u / 0.58))
        gust = smooth(max(0.0, (u - 0.48) / 0.52))
        shudder = 0.012 * math.sin(u * 42.0) * gust
        B3_PIN_MAIN.location = (OX3, -0.85 * pull, 0.90)
        B3_SLEEVE.location = (OX3, -0.22 - 0.52 * pull, 0.90)
        B3_UPPER.rotation_euler = (0.0, 0.105 * gust + shudder, 0.0)
        B3_UPPER.location = (OX3 + 0.09 * gust, 0.0, 0.92 + 0.06 * gust)
        pos = Vector((OX3 + 2.35 - 0.35 * smooth(u), -3.25 + 0.35 * smooth(u), 1.32 + 0.08 * smooth(u)))
        tgt = Vector((OX3, -0.22 * pull, 0.92))
        cam_data.lens = 50.0
        cam_data.dof.aperture_fstop = 4.0
        cam_data.dof.focus_distance = (tgt - pos).length

    cam_obj.location = pos
    cam_obj.rotation_euler = (tgt - pos).to_track_quat('-Z', 'Y').to_euler()

S.render.engine = 'CYCLES'
S.cycles.device = 'CPU'
S.cycles.use_denoising = True
try:
    S.cycles.denoiser = 'OPENIMAGEDENOISE'
    S.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception:
    pass
S.cycles.use_adaptive_sampling = True
S.cycles.adaptive_threshold = float(os.environ.get('ATH', '0.04'))
S.cycles.samples = int(os.environ.get('SPP', '28'))
S.cycles.time_limit = float(os.environ.get('TLIM', '45'))
S.cycles.max_bounces = 6
S.cycles.diffuse_bounces = 3
S.cycles.glossy_bounces = 3
S.cycles.transmission_bounces = 4
S.cycles.transparent_max_bounces = 4
S.render.use_motion_blur = (os.environ.get('MBLUR', '1') == '1')
S.render.motion_blur_shutter = 0.42
S.view_settings.view_transform = 'AgX'
try:
    S.view_settings.look = 'AgX - Punchy'
except Exception:
    pass
S.view_settings.exposure = 0.08

res_w, res_h = [int(x) for x in os.environ.get('RES', '960x540').split('x')]
S.render.resolution_x = res_w
S.render.resolution_y = res_h
S.render.resolution_percentage = 100
S.render.image_settings.file_format = 'PNG'
S.render.fps = FPS

out_dir = os.path.abspath(os.environ.get('OUT', 'salida_grua'))
os.makedirs(out_dir, exist_ok=True)
mode = os.environ.get('MODE', 'preview')

if mode == 'preview':
    frames = [int(x) for x in os.environ.get('FRAMES', '48,144,240').split(',')]
    for f in frames:
        t0 = time.time()
        S.frame_set(f)
        set_frame(f)
        S.render.filepath = os.path.join(out_dir, f'prev_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'PREV {f:04d} {time.time()-t0:.1f}s', flush=True)
else:
    a, b = [int(x) for x in os.environ.get('RANGE', '0:18').split(':')]
    for f in range(a, min(b, TOTAL)):
        t0 = time.time()
        S.frame_set(f)
        set_frame(f)
        S.render.filepath = os.path.join(out_dir, f'f_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'FRAME {f:04d} {time.time()-t0:.1f}s', flush=True)
