# Escena corte_v3.1: camion de basura libre de 125.355 tris (vinish.dev CC BY 4.0)
# + texturas PBR reales 2K (Poly Haven CC0: asphalt_02, metal_plate, rusty_metal_02)
# + corte lateral limpio por bmesh (sin fallos de Boolean) con marco naranja industrial,
#   interior hidraulico 100% dentro de la caja y animacion de prensa.
import bpy, bmesh, math, os, random, sys, time, urllib.request
from mathutils import Vector, Euler

D = bpy.data
FPS = 24
TOTAL = 192  # 8.0 segundos exactos

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

ASSETS_DIR = os.path.abspath('assets_v3')
os.makedirs(ASSETS_DIR, exist_ok=True)

def dl_asset(url, filename):
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(path) or os.path.getsize(path) < 1000:
        req = urllib.request.Request(url, headers={'User-Agent': 'video-scene'})
        data = urllib.request.urlopen(req, timeout=90).read()
        with open(path, 'wb') as f:
            f.write(data)
        print(f'DL {filename} {len(data)} bytes', flush=True)
    return path

glb_path = dl_asset('https://vinish-models.pages.dev/trucks/garbage-truck.glb', 'garbage-truck.glb')
hdri_path = dl_asset('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/urban_street_01_2k.hdr', 'urban_street_01_2k.hdr')

PH = {
    'asph_diff': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_diff_2k.jpg',
    'asph_rough': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_rough_2k.jpg',
    'asph_nor': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/asphalt_02/asphalt_02_nor_gl_2k.jpg',
    'mp_diff': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_diff_2k.jpg',
    'mp_rough': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_rough_2k.jpg',
    'mp_nor': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_nor_gl_2k.jpg',
    'mp_metal': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_metal_2k.jpg',
    'rust_diff': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_diff_2k.jpg',
    'rust_rough': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_rough_2k.jpg',
    'rust_nor': 'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_nor_gl_2k.jpg',
}
TEX = {k: dl_asset(u, f'{k}.jpg') for k, u in PH.items()}

bpy.ops.import_scene.gltf(filepath=glb_path)
bpy.context.view_layer.update()

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))

truck_objs = [o for o in D.objects if o.type == 'MESH']
g_min = Vector((min(world_bbox(o)[0].x for o in truck_objs),
                min(world_bbox(o)[0].y for o in truck_objs),
                min(world_bbox(o)[0].z for o in truck_objs)))
g_max = Vector((max(world_bbox(o)[1].x for o in truck_objs),
                max(world_bbox(o)[1].y for o in truck_objs),
                max(world_bbox(o)[1].z for o in truck_objs)))

w1 = D.objects.get('Wheel_1_Left')
w3 = D.objects.get('Wheel_3_Left')
if w1 and w3 and w1.matrix_world.translation.y > w3.matrix_world.translation.y:
    for r in [o for o in D.objects if o.parent is None]:
        r.rotation_euler.z += math.pi
    bpy.context.view_layer.update()

z_shift = -g_min.z
if abs(z_shift) > 0.002:
    for r in [o for o in D.objects if o.parent is None]:
        r.location.z += z_shift
    bpy.context.view_layer.update()

body_obj = D.objects.get('Body')
tailgate_obj = D.objects.get('Tailgate')
packer_obj = D.objects.get('Packer')
b_min, b_max = world_bbox(body_obj)
t_min, t_max = world_bbox(tailgate_obj)
print(f'TRUCK_BBOX min=({g_min.x:.2f},{g_min.y:.2f},{g_min.z:.2f}) max=({g_max.x:.2f},{g_max.y:.2f},{g_max.z:.2f})', flush=True)

# --- Helper materiales PBR Poly Haven 2K ---
def make_pbr_tex_mat(name, diff_path, rough_path, nor_path, metal_path=None,
                     scale=1.0, rough_mult=1.0, tint=None, tint_fac=0.0, coat=0.0,
                     nor_strength=1.0, metal_val=0.0, box_proj=True):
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
    nt.links.new(tc.outputs['Object' if box_proj else 'UV'], mp.inputs['Vector'])

    def load_img(p, colorspace):
        img = D.images.load(p, check_existing=True)
        img.colorspace_settings.name = colorspace
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = img
        if box_proj:
            n.projection = 'BOX'
            n.projection_blend = 0.25
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n

    tex_d = load_img(diff_path, 'sRGB')
    if tint is not None and tint_fac > 0:
        mix = nt.nodes.new('ShaderNodeMix')
        mix.data_type = 'RGBA'
        mix.blend_type = 'MIX'
        mix.inputs['Factor'].default_value = tint_fac
        mix.inputs['B'].default_value = (*tint, 1.0)
        nt.links.new(tex_d.outputs['Color'], mix.inputs['A'])
        nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    else:
        nt.links.new(tex_d.outputs['Color'], bsdf.inputs['Base Color'])

    tex_r = load_img(rough_path, 'Non-Color')
    math_r = nt.nodes.new('ShaderNodeMath')
    math_r.operation = 'MULTIPLY'
    math_r.use_clamp = True
    math_r.inputs[1].default_value = rough_mult
    nt.links.new(tex_r.outputs['Color'], math_r.inputs[0])
    nt.links.new(math_r.outputs['Value'], bsdf.inputs['Roughness'])

    tex_n = load_img(nor_path, 'Non-Color')
    nmap = nt.nodes.new('ShaderNodeNormalMap')
    nmap.inputs['Strength'].default_value = nor_strength
    nt.links.new(tex_n.outputs['Color'], nmap.inputs['Color'])
    nt.links.new(nmap.outputs['Normal'], bsdf.inputs['Normal'])

    if metal_path:
        tex_m = load_img(metal_path, 'Non-Color')
        nt.links.new(tex_m.outputs['Color'], bsdf.inputs['Metallic'])
    else:
        bsdf.inputs['Metallic'].default_value = metal_val

    if coat > 0:
        bsdf.inputs['Coat Weight'].default_value = coat
        bsdf.inputs['Coat Roughness'].default_value = 0.14
    return M

def make_solid_mat(name, color, metallic=0.0, rough=0.35, coat=0.0, emit_color=None, emit_str=0.0):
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
    if emit_color is not None and emit_str > 0:
        bsdf.inputs['Emission Color'].default_value = (*emit_color, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emit_str
    nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    return M

M_ASPH = make_pbr_tex_mat('v3_asphalt', TEX['asph_diff'], TEX['asph_rough'], TEX['asph_nor'],
                          scale=0.32, rough_mult=0.68, tint=(0.035, 0.038, 0.044), tint_fac=0.42,
                          coat=0.22, nor_strength=1.15, metal_val=0.0)
M_STEEL_PLATE = make_pbr_tex_mat('v3_metal_plate', TEX['mp_diff'], TEX['mp_rough'], TEX['mp_nor'],
                                 metal_path=TEX['mp_metal'], scale=0.80, rough_mult=0.78,
                                 tint=(0.30, 0.32, 0.35), tint_fac=0.22, nor_strength=1.05)
M_RUST_STEEL = make_pbr_tex_mat('v3_rust_steel', TEX['rust_diff'], TEX['rust_rough'], TEX['rust_nor'],
                                scale=0.90, rough_mult=0.88, tint=(0.32, 0.18, 0.10), tint_fac=0.25,
                                nor_strength=1.25, metal_val=0.35)
M_CUT_RIM = make_solid_mat('v3_cut_rim', (0.76, 0.11, 0.004), metallic=0.0, rough=0.30, coat=0.32)
M_CHROME = make_solid_mat('v3_chrome', (0.92, 0.94, 0.97), metallic=1.0, rough=0.05)
M_DARK_STEEL = make_solid_mat('v3_dark_steel', (0.11, 0.12, 0.14), metallic=0.95, rough=0.32)
M_HYD_BARREL = make_solid_mat('v3_hyd_barrel', (0.16, 0.20, 0.24), metallic=0.85, rough=0.28, coat=0.35)
M_BRASS = make_solid_mat('v3_brass', (0.85, 0.60, 0.18), metallic=1.0, rough=0.20)
M_LED_STRIP = make_solid_mat('v3_led_strip', (1.0, 0.84, 0.56), metallic=0.0, rough=0.2,
                             emit_color=(1.0, 0.78, 0.42), emit_str=12.0)
M_BAG_BLK = make_solid_mat('v3_bag_blk', (0.018, 0.020, 0.025), metallic=0.0, rough=0.24, coat=0.28)
M_BAG_BLU = make_solid_mat('v3_bag_blu', (0.04, 0.11, 0.22), metallic=0.0, rough=0.26, coat=0.24)
M_BAG_GRN = make_solid_mat('v3_bag_grn', (0.05, 0.14, 0.08), metallic=0.0, rough=0.28, coat=0.22)
M_CARD = make_solid_mat('v3_cardboard', (0.40, 0.27, 0.15), metallic=0.0, rough=0.84)
M_PAPER = make_solid_mat('v3_paper', (0.64, 0.60, 0.52), metallic=0.0, rough=0.80)

# Mejorar materiales del camion importado
for M in D.materials:
    if not M.use_nodes:
        continue
    bsdf = next((n for n in M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf:
        continue
    nm = M.name
    if nm == 'Paint_Lime':
        if not bsdf.inputs['Base Color'].is_linked:
            bsdf.inputs['Base Color'].default_value = (0.055, 0.175, 0.21, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.28
        bsdf.inputs['Roughness'].default_value = 0.24
        bsdf.inputs['Coat Weight'].default_value = 0.68
        bsdf.inputs['Coat Roughness'].default_value = 0.09
    elif nm == 'Paint_White':
        if not bsdf.inputs['Base Color'].is_linked:
            bsdf.inputs['Base Color'].default_value = (0.62, 0.65, 0.68, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.08
        bsdf.inputs['Roughness'].default_value = 0.28
        bsdf.inputs['Coat Weight'].default_value = 0.58
        bsdf.inputs['Coat Roughness'].default_value = 0.11
    elif nm == 'Stripe_Orange':
        bsdf.inputs['Coat Weight'].default_value = 0.45
        bsdf.inputs['Roughness'].default_value = 0.30
    elif nm in ('Chrome', 'Hydraulic', 'Lamp_Chrome', 'Mirror'):
        bsdf.inputs['Metallic'].default_value = 1.0
        bsdf.inputs['Roughness'].default_value = min(bsdf.inputs['Roughness'].default_value, 0.08)
    elif nm in ('Steel', 'Alu', 'Disc', 'Nut', 'Bolt'):
        bsdf.inputs['Metallic'].default_value = 1.0
        bsdf.inputs['Roughness'].default_value = 0.30
    elif nm == 'Beacon':
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.40, 0.02, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 9.0
    elif nm in ('Projector', 'LED'):
        bsdf.inputs['Emission Color'].default_value = (0.95, 0.96, 1.0, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 5.0
    elif nm == 'Lamp_Amber':
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.42, 0.04, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 2.5
    elif nm == 'Lamp_Red':
        bsdf.inputs['Emission Color'].default_value = (0.95, 0.05, 0.02, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 2.2

# --- CORTE LATERAL LIMPIO EN BMESH (SIN BOOLEAN NI TRIANGULOS COLGANDO) ---
# Borra cualquier cara que tenga al menos un vertice dentro de la ventana de corte
# (asi se eliminan todas las costillas diagonales largas) y luego coloca el marco naranja
# justo en el borde real de la chapa para cerrar limpio.
cut_y0 = -0.82
cut_y1 = 2.98
cut_z0 = 1.60
cut_z1 = 3.04
cut_x_max = -0.18

def cutaway_shell(obj, x_max, y0, y1, z0, z1, match_any=True):
    if obj is None:
        return 0, None, y0, y1
    mw = obj.matrix_world
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.faces.ensure_lookup_table()
    to_del = []
    min_x = 999.0
    actual_y0 = 999.0
    actual_y1 = -999.0
    for f in bm.faces:
        pts = [mw @ v.co for v in f.verts]
        hits = [p for p in pts if p.x < x_max and (y0 <= p.y <= y1) and (z0 <= p.z <= z1)]
        if (hits and match_any) or (len(hits) == len(pts)):
            to_del.append(f)
            for p in pts:
                if p.x < x_max:
                    min_x = min(min_x, p.x)
                    if z0 <= p.z <= z1:
                        actual_y0 = min(actual_y0, p.y)
                        actual_y1 = max(actual_y1, p.y)
    if to_del:
        bmesh.ops.delete(bm, geom=to_del, context='FACES')
        bm.to_mesh(obj.data)
        obj.data.update()
    bm.free()
    return len(to_del), (min_x if min_x < 900 else None), (actual_y0 if actual_y0 < 900 else y0), (actual_y1 if actual_y1 > -900 else y1)

del_b, wall_x_b, ay0_b, ay1_b = cutaway_shell(body_obj, cut_x_max, cut_y0, cut_y1, cut_z0, cut_z1, match_any=True)
del_t, wall_x_t, _, _ = cutaway_shell(tailgate_obj, cut_x_max, cut_y0, 2.75, cut_z0, cut_z1, match_any=True)
wall_x = wall_x_b if wall_x_b is not None else -1.24
print(f'CUT_BMESH body_del={del_b} tail_del={del_t} wall_x={wall_x:.3f} actual_y=[{ay0_b:.2f},{ay1_b:.2f}]', flush=True)

# --- INTERIOR MECANICO REALISTA ---
col_int = D.collections.new('INTERIOR_V3')
S.collection.children.link(col_int)

def add_box(name, cx, cy, cz, sx, sy, sz, mat, bevel=0.014, rot=(0,0,0), parent=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=2, affect='EDGES', clamp_overlap=True)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = D.objects.new(name, me)
    o.location = (cx, cy, cz)
    o.rotation_euler = rot
    o.data.materials.append(mat)
    col_int.objects.link(o)
    if parent is not None:
        o.parent = parent
    return o

def add_cyl_between(name, p0, p1, radius, mat, segs=24):
    p0 = Vector(p0); p1 = Vector(p1)
    vec = p1 - p0
    ln = vec.length
    if ln < 1e-4:
        return None
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs,
                          radius1=radius, radius2=radius, depth=ln)
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    o = D.objects.new(name, me)
    o.location = (p0 + p1) * 0.5
    o.rotation_euler = vec.to_track_quat('Z', 'Y').to_euler()
    o.data.materials.append(mat)
    col_int.objects.link(o)
    return o

# Marco industrial naranja limpio bordeando la ventana de corte (simula espesor real de chapa)
rim_x = wall_x + 0.08
rim_t = 0.06
rim_d = 0.24
add_box('cut_rim_bot', rim_x, (cut_y0+cut_y1)*0.5, cut_z0 + rim_t*0.5, rim_d, (cut_y1-cut_y0)+0.08, rim_t, M_CUT_RIM, bevel=0.008)
add_box('cut_rim_top', rim_x, (cut_y0+cut_y1)*0.5, cut_z1 - rim_t*0.5, rim_d, (cut_y1-cut_y0)+0.08, rim_t, M_CUT_RIM, bevel=0.008)
add_box('cut_rim_front', rim_x, cut_y0 + rim_t*0.5, (cut_z0+cut_z1)*0.5, rim_d, rim_t, (cut_z1-cut_z0), M_CUT_RIM, bevel=0.008)
add_box('cut_rim_rear', rim_x, cut_y1 - rim_t*0.5, (cut_z0+cut_z1)*0.5, rim_d, rim_t, (cut_z1-cut_z0), M_CUT_RIM, bevel=0.008)

# Dimensiones del interior (100% contenidas dentro de la caja [y=-1.05..3.28, z=1.56..3.08])
in_y0 = cut_y0 + 0.05
in_y1 = cut_y1 - 0.05
in_x0 = wall_x + 0.08
in_x1 = 1.06
in_z_floor = cut_z0 + 0.06
in_z_ceil = cut_z1 - 0.06

# Suelo interior de chapa de acero PBR
add_box('int_floor', (in_x0+in_x1)*0.5, (in_y0+in_y1)*0.5, in_z_floor,
        (in_x1-in_x0), (in_y1-in_y0), 0.08, M_STEEL_PLATE, bevel=0.01)

# Pared interior lejana oxidada + techo interior + mamparo delantero
add_box('int_far_wall', in_x1 - 0.04, (in_y0+in_y1)*0.5, (in_z_floor+in_z_ceil)*0.5,
        0.07, (in_y1-in_y0), (in_z_ceil-in_z_floor), M_RUST_STEEL, bevel=0.01)
add_box('int_ceiling', (in_x0+in_x1)*0.5, (in_y0+in_y1)*0.5, in_z_ceil + 0.02,
        (in_x1-in_x0), (in_y1-in_y0), 0.06, M_DARK_STEEL, bevel=0.008)
add_box('int_front_wall', (in_x0+in_x1)*0.5, in_y0 + 0.03, (in_z_floor+in_z_ceil)*0.5,
        (in_x1-in_x0), 0.07, (in_z_ceil-in_z_floor), M_DARK_STEEL, bevel=0.008)

# Tira LED calida en el techo interior (da look de maqueta iluminada de museo)
add_box('int_led_strip', -0.25, (in_y0+in_y1)*0.5, in_z_ceil - 0.03,
        0.06, (in_y1-in_y0) - 0.55, 0.03, M_LED_STRIP, bevel=0.004)

# Costillas verticales estructurales de refuerzo en la pared lejana
n_ribs = 7
for i in range(n_ribs):
    ry = in_y0 + 0.30 + i * ((in_y1 - in_y0 - 0.60) / max(1, n_ribs - 1))
    add_box(f'int_rib_{i}', in_x1 - 0.10, ry, (in_z_floor+in_z_ceil)*0.5,
            0.09, 0.07, (in_z_ceil-in_z_floor-0.08), M_DARK_STEEL, bevel=0.008)

# Dos railes guia de acero en el suelo
for rx in (-0.42, 0.42):
    add_box(f'int_rail_{rx:.2f}', rx, (in_y0+in_y1)*0.5, in_z_floor + 0.07,
            0.09, (in_y1-in_y0-0.12), 0.07, M_DARK_STEEL, bevel=0.008)

# Placa eyectora pesada (tercio delantero -> pared fija contra la que se aplasta la basura)
eject_y = in_y0 + 0.62
add_box('eject_plate', -0.05, eject_y, in_z_floor + 0.68,
        1.98, 0.15, 1.24, M_RUST_STEEL, bevel=0.02)
add_box('eject_frame_top', -0.05, eject_y - 0.07, in_z_floor + 1.22,
        1.94, 0.11, 0.11, M_DARK_STEEL, bevel=0.01)
add_box('eject_frame_mid', -0.05, eject_y - 0.07, in_z_floor + 0.64,
        1.94, 0.11, 0.11, M_DARK_STEEL, bevel=0.01)
add_box('eject_frame_bot', -0.05, eject_y - 0.07, in_z_floor + 0.14,
        1.94, 0.11, 0.11, M_DARK_STEEL, bevel=0.01)

# Cilindro hidraulico telescopico central de 3 etapas (sostiene la placa eyectora)
cyl_z = in_z_floor + 0.64
add_cyl_between('eject_cyl_1', (-0.05, in_y0 + 0.04, cyl_z), (-0.05, eject_y - 0.28, cyl_z), 0.092, M_HYD_BARREL)
add_cyl_between('eject_collar', (-0.05, eject_y - 0.30, cyl_z), (-0.05, eject_y - 0.24, cyl_z), 0.105, M_BRASS)
add_cyl_between('eject_cyl_2', (-0.05, eject_y - 0.24, cyl_z), (-0.05, eject_y - 0.06, cyl_z), 0.064, M_CHROME)

# Dos vigas guia SUPERIORES bien visibles donde corre el carro de la prensa (1,5 m de recorrido!)
rail_top_z = in_z_ceil - 0.16
add_box('slide_rail_near', -0.68, (in_y0+in_y1)*0.5 + 0.18, rail_top_z,
        0.09, (in_y1-in_y0-0.55), 0.11, M_DARK_STEEL, bevel=0.01)
add_box('slide_rail_far', 0.56, (in_y0+in_y1)*0.5 + 0.18, rail_top_z,
        0.09, (in_y1-in_y0-0.55), 0.11, M_DARK_STEEL, bevel=0.01)

# Carro movil (slide carriage) + pala compactadora articulada (ciclo real 2 tiempos de carga trasera)
press_carriage = D.objects.new('press_carriage', None)
press_carriage.location = (-0.05, 2.50, rail_top_z - 0.08)
col_int.objects.link(press_carriage)

# Bloque del carro con banda naranja visible para leer el recorrido de un vistazo
add_box('carriage_beam', 0.0, 0.0, 0.0, 1.88, 0.28, 0.14, M_DARK_STEEL, bevel=0.012, parent=press_carriage)
add_box('carriage_accent', -0.78, 0.0, 0.0, 0.22, 0.30, 0.16, M_CUT_RIM, bevel=0.01, parent=press_carriage)

press_pivot = D.objects.new('press_pivot', None)
press_pivot.location = (0.0, 0.0, -0.06)
press_pivot.parent = press_carriage
col_int.objects.link(press_pivot)

# Pala pesada de chapa diamantada + labio naranja rascando la tolva (EN ESPACIO LOCAL)
add_box('press_blade', 0.0, 0.04, -0.50, 1.84, 0.14, 0.96, M_STEEL_PLATE, bevel=0.016, parent=press_pivot)
add_box('press_lip', 0.0, 0.04, -0.96, 1.88, 0.22, 0.11, M_CUT_RIM, bevel=0.012, parent=press_pivot)
add_box('press_hinge', 0.0, 0.0, 0.0, 1.98, 0.16, 0.16, M_DARK_STEEL, bevel=0.015, parent=press_pivot)
add_cyl_between('press_pin', (-1.02, 0, 0), (1.02, 0, 0), 0.044, M_BRASS)
D.objects['press_pin'].location = (0, 0, 0)
D.objects['press_pin'].rotation_euler = (0, math.pi * 0.5, 0)
D.objects['press_pin'].parent = press_pivot

# Piston hidraulico horizontal largo que empuja TODO el carro (anclado atras y siguiendo al carro)
cyl_rear_anchor = Vector((-0.68, in_y1 - 0.04, rail_top_z - 0.20))
cyl_front_offset = Vector((-0.63, -0.10, -0.12))
bpy.context.view_layer.update()
hyd_barrel_top = add_cyl_between('press_hyd_barrel', cyl_rear_anchor,
                                 (-0.68, in_y1 - 1.05, rail_top_z - 0.20), 0.072, M_HYD_BARREL)
hyd_barrel_top['base_len'] = (Vector((-0.68, in_y1 - 1.05, rail_top_z - 0.20)) - cyl_rear_anchor).length
hyd_rod_top = add_cyl_between('press_hyd_rod', (-0.68, in_y1 - 0.40, rail_top_z - 0.20),
                              press_carriage.matrix_world @ cyl_front_offset, 0.042, M_CHROME)
hyd_rod_top['base_len'] = ((press_carriage.matrix_world @ cyl_front_offset) - Vector((-0.68, in_y1 - 0.40, rail_top_z - 0.20))).length
add_cyl_between('hyd_line_1', (-0.68, in_y0 + 0.08, in_z_ceil - 0.07),
                (-0.68, in_y1 - 0.08, in_z_ceil - 0.07), 0.018, M_BRASS, segs=12)
add_cyl_between('hyd_line_2', (-0.68, in_y0 + 0.08, in_z_ceil - 0.12),
                (-0.68, in_y1 - 0.08, in_z_ceil - 0.12), 0.016, M_DARK_STEEL, segs=12)

# --- RESIDUOS ESCULPIDOS (grupo que la pala barre y aplasta contra la placa eyectora) ---
random.seed(42)
waste_root = D.objects.new('waste_root', None)
waste_root.location = (0.0, eject_y + 1.05, in_z_floor)
col_int.objects.link(waste_root)
waste_objs = []
def add_trash_bag(name, loc, scale, mat, seed):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rng = random.Random(seed)
    for v in bm.verts:
        p = v.co
        bump = (math.sin(p.x*5.2+seed) * math.cos(p.y*4.7-seed) * 0.14
                + math.sin(p.z*8.1+p.x*4.3) * 0.07
                + rng.uniform(-0.03, 0.03))
        v.co = Vector((p.x * scale[0] * (1 + bump),
                       p.y * scale[1] * (1 + bump),
                       p.z * scale[2] * (1 + bump * 0.8)))
        if v.co.z < -scale[2] * 0.55:
            v.co.z = -scale[2] * 0.55
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = D.objects.new(name, me)
    o.location = (loc[0], loc[1] - waste_root.location.y, loc[2] - waste_root.location.z)
    o.data.materials.append(mat)
    o.parent = waste_root
    col_int.objects.link(o)
    waste_objs.append((o, Vector(o.location)))
    return o

bag_specs = [
    (-0.62, eject_y + 0.55, in_z_floor + 0.25, (0.28, 0.30, 0.25), M_BAG_BLK, 1),
    (-0.14, eject_y + 0.62, in_z_floor + 0.27, (0.31, 0.32, 0.26), M_BAG_BLU, 2),
    ( 0.36, eject_y + 0.58, in_z_floor + 0.26, (0.29, 0.30, 0.26), M_BAG_BLK, 3),
    (-0.48, eject_y + 1.18, in_z_floor + 0.25, (0.32, 0.29, 0.24), M_BAG_GRN, 4),
    ( 0.06, eject_y + 1.24, in_z_floor + 0.28, (0.33, 0.31, 0.28), M_BAG_BLK, 5),
    (-0.52, eject_y + 0.88, in_z_floor + 0.58, (0.27, 0.26, 0.22), M_BAG_BLU, 6),
    (-0.02, eject_y + 0.94, in_z_floor + 0.62, (0.26, 0.27, 0.22), M_BAG_BLK, 7),
    (-0.34, eject_y + 1.72, in_z_floor + 0.24, (0.30, 0.30, 0.24), M_BAG_BLK, 8),
    ( 0.20, eject_y + 1.78, in_z_floor + 0.25, (0.28, 0.28, 0.24), M_BAG_BLU, 9),
    (-0.36, eject_y + 1.48, in_z_floor + 0.52, (0.25, 0.25, 0.20), M_BAG_GRN, 10),
    (-0.72, eject_y + 1.56, in_z_floor + 0.24, (0.25, 0.26, 0.22), M_BAG_BLK, 11),
]
for i, (bx, by, bz, bs, bm_mat, sd) in enumerate(bag_specs):
    add_trash_bag(f'bag_{i}', (bx, by, bz), bs, bm_mat, sd)

c1 = add_box('card_1', -0.28, 0.42 - 1.05, 0.52, 0.40, 0.28, 0.22, M_CARD, bevel=0.01, rot=(0.12, -0.08, 0.35), parent=waste_root)
c2 = add_box('card_2', -0.62, 1.38 - 1.05, 0.48, 0.34, 0.30, 0.18, M_CARD, bevel=0.01, rot=(-0.15, 0.16, -0.22), parent=waste_root)
p1 = add_box('paper_1', -0.20, 0.96 - 1.05, 0.78, 0.26, 0.18, 0.05, M_PAPER, bevel=0.005, rot=(0.20, 0.1, 0.45), parent=waste_root)

# --- SUELO DE ASFALTO 2K PBR ---
bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=6, y_segments=6, size=80.0)
me_g = D.meshes.new('v3_ground')
bm_g.to_mesh(me_g)
bm_g.free()
o_g = D.objects.new('v3_ground', me_g)
o_g.data.materials.append(M_ASPH)
S.collection.objects.link(o_g)

# --- MUNDO ---
W = D.worlds.new('v3_world')
W.use_nodes = True
tw = W.node_tree
tw.nodes.clear()
co_w = tw.nodes.new('ShaderNodeTexCoord')
mp_w = tw.nodes.new('ShaderNodeMapping')
mp_w.inputs['Rotation'].default_value = (0, 0, math.radians(125))
env_w = tw.nodes.new('ShaderNodeTexEnvironment')
env_w.image = D.images.load(hdri_path, check_existing=True)
bg_lit = tw.nodes.new('ShaderNodeBackground')
bg_lit.inputs[1].default_value = 0.30
bg_cam = tw.nodes.new('ShaderNodeBackground')
bg_cam.inputs[0].default_value = (0.022, 0.032, 0.048, 1.0)
bg_cam.inputs[1].default_value = 1.0
lp = tw.nodes.new('ShaderNodeLightPath')
mix_w = tw.nodes.new('ShaderNodeMixShader')
ow_w = tw.nodes.new('ShaderNodeOutputWorld')
tw.links.new(co_w.outputs['Generated'], mp_w.inputs[0])
tw.links.new(mp_w.outputs[0], env_w.inputs[0])
tw.links.new(env_w.outputs[0], bg_lit.inputs[0])
tw.links.new(lp.outputs['Is Camera Ray'], mix_w.inputs['Fac'])
tw.links.new(bg_lit.outputs[0], mix_w.inputs[1])
tw.links.new(bg_cam.outputs[0], mix_w.inputs[2])
tw.links.new(mix_w.outputs[0], ow_w.inputs[0])
S.world = W

# --- ILUMINACION CALIDA / FRIA ESTILO MUSTARD ---
def add_area(name, loc, tgt, power, size, color):
    ld = D.lights.new(name, 'AREA')
    ld.energy = power
    ld.size = size
    ld.color = color
    lo = D.objects.new(name, ld)
    lo.location = loc
    lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    S.collection.objects.link(lo)
    return lo

sd = D.lights.new('sun_key', 'SUN')
sd.energy = 1.75
sd.color = (1.0, 0.92, 0.82)
sd.angle = math.radians(2.2)
so = D.objects.new('sun_key', sd)
so.rotation_euler = (math.radians(44), 0, math.radians(-42))
S.collection.objects.link(so)

add_area('int_warm_1', (-2.4, eject_y + 0.55, 2.55), (0.2, eject_y + 0.70, 2.05), 320, 1.8, (1.0, 0.78, 0.48))
add_area('int_warm_2', (-2.4, 2.15, 2.50), (0.2, 1.95, 2.05), 290, 1.5, (1.0, 0.74, 0.42))
add_area('rim_cool', (4.2, 3.6, 5.4), (0.0, 0.2, 1.9), 480, 2.4, (0.50, 0.76, 1.0))
add_area('cab_fill', (-5.0, -6.2, 2.5), (-0.2, -2.5, 1.6), 190, 2.8, (0.78, 0.88, 1.0))
add_area('undercarriage', (-3.2, 0.5, 0.58), (0.0, 0.5, 0.72), 55, 2.2, (0.76, 0.86, 1.0))

# --- CAMARA ---
cam_d = D.cameras.new('cam_v3')
cam_d.lens = 34.0
cam_d.clip_start = 0.1
cam_d.clip_end = 250.0
cam_d.dof.use_dof = True
cam_d.dof.aperture_fstop = 5.6
cam_d.dof.aperture_blades = 7
cam = D.objects.new('cam_v3', cam_d)
S.collection.objects.link(cam)
S.camera = cam

# --- CYCLES + AgX Punchy ---
S.render.engine = 'CYCLES'
c = S.cycles
c.device = 'CPU'
c.use_adaptive_sampling = True
c.use_denoising = True
c.max_bounces = 6
c.diffuse_bounces = 3
c.glossy_bounces = 3
c.transmission_bounces = 3
c.sample_clamp_indirect = 8
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Punchy'
S.view_settings.exposure = 0.06
S.render.use_motion_blur = os.environ.get('MB', '1') == '1'
S.render.motion_blur_shutter = 0.40

def update_cyl(obj, p0, p1):
    if obj is None:
        return
    p0 = Vector(p0); p1 = Vector(p1)
    vec = p1 - p0
    ln = max(1e-3, vec.length)
    obj.location = (p0 + p1) * 0.5
    obj.rotation_euler = vec.to_track_quat('Z', 'Y').to_euler()
    base_len = obj.get('base_len', ln)
    obj.scale = (1.0, 1.0, ln / base_len)

def smoothstep(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)

def set_frame_state(f):
    p = f / max(1, TOTAL - 1)

    # Ciclo REAL en 2 tiempos de camion de carga trasera (1,5 m de recorrido visible!):
    # 0.00-0.18: pala abierta arriba/atras (deja ver la carga)
    # 0.18-0.42: pala baja y se clava detras de la basura
    # 0.42-0.78: el carro empuja 1,47 m hacia delante y APLASTA la basura contra la placa fija
    # 0.78-0.84: pausa breve a maxima presion
    # 0.84-1.00: pala se abre y retrocede lista para la siguiente carga
    if p < 0.18:
        t = smoothstep(p / 0.18)
        car_y = 2.55
        blade_deg = -42.0 + 6.0 * t
        crush = 0.0
    elif p < 0.42:
        t = smoothstep((p - 0.18) / 0.24)
        car_y = 2.55 - 0.12 * t
        blade_deg = -36.0 + 52.0 * t  # baja de -36 a +16 deg mordiendo la carga
        crush = 0.05 * t
    elif p < 0.78:
        t = smoothstep((p - 0.42) / 0.36)
        car_y = 2.43 - 1.35 * t       # BARRE 1,35 m hacia delante!
        blade_deg = 16.0 - 6.0 * t
        crush = 0.05 + 0.95 * t       # APLASTA la basura!
    elif p < 0.84:
        car_y = 1.08
        blade_deg = 10.0
        crush = 1.0
    else:
        t = smoothstep((p - 0.84) / 0.16)
        car_y = 1.08 + 1.12 * t
        blade_deg = 10.0 - 44.0 * t
        crush = 1.0                   # la basura se queda compactada contra la placa!

    press_carriage.location.y = car_y
    press_pivot.rotation_euler = (math.radians(blade_deg), 0.0, 0.0)
    bpy.context.view_layer.update()

    # Piston hidraulico cromado sigue al carro a lo largo de los 1,47 m
    tip = press_carriage.matrix_world @ cyl_front_offset
    update_cyl(hyd_barrel_top, cyl_rear_anchor, cyl_rear_anchor.lerp(tip, 0.52))
    update_cyl(hyd_rod_top, cyl_rear_anchor.lerp(tip, 0.15), tip)

    # La carga se desplaza hacia la placa eyectora y se aplasta claramente (Y: 100%->48%, Z: 100%->124%)
    waste_root.location.y = (eject_y + 1.05) - 0.56 * crush
    waste_root.scale = (1.0, 1.0 - 0.52 * crush, 1.0 + 0.24 * crush)

    beacon_mat = D.materials.get('Beacon')
    if beacon_mat and beacon_mat.use_nodes:
        bsdf = next((n for n in beacon_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Emission Strength'].default_value = 5.0 + 8.0 * (0.5 + 0.5 * math.sin(f * 0.45))

    # Camara CASI FIJA sobre el camion entero (solo respiracion sutil de 0,3 m -> nunca corta la cabina!)
    ep = smoothstep(p)
    loc = Vector((-9.45, -5.85, 2.75)).lerp(Vector((-9.15, -5.50, 2.68)), ep)
    tgt = Vector((0.05, 0.12, 1.76)).lerp(Vector((0.05, 0.20, 1.78)), ep)
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 34.5
    cam.data.dof.focus_distance = (tgt - loc).length

rx, ry = map(int, os.environ.get('RES', '1280x720').split('x'))
spp = int(os.environ.get('SPP', '48'))
ath = float(os.environ.get('ATH', '0.03'))
tlim = int(os.environ.get('TLIM', '60'))
S.render.resolution_x, S.render.resolution_y = rx, ry
S.render.fps = FPS
c.samples = spp
c.adaptive_threshold = ath
c.time_limit = tlim
S.render.image_settings.file_format = 'PNG'

out_dir = os.path.abspath(os.environ.get('OUT', 'salida_v3'))
os.makedirs(out_dir, exist_ok=True)

mode = os.environ.get('MODE', 'preview')
if mode == 'preview':
    frames = [int(x) for x in os.environ.get('FRAMES', '0,96,185').split(',')]
    for f in frames:
        t0 = time.time()
        S.frame_set(f)
        set_frame_state(f)
        S.render.filepath = os.path.join(out_dir, f'prev_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'PREV {f} {round(time.time() - t0, 1)}s', flush=True)
else:
    rng = os.environ['RANGE']
    a, b = map(int, rng.split(':'))
    for f in range(a, b):
        t0 = time.time()
        S.frame_set(f)
        set_frame_state(f)
        S.render.filepath = os.path.join(out_dir, f'f_{f:04d}.png')
        bpy.ops.render.render(write_still=True)
        print(f'FRAME {f} {round(time.time() - t0, 1)}s', flush=True)
