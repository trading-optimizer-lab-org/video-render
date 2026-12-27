# Escena corte_v3: camion de basura libre de 125.355 tris (vinish.dev CC BY 4.0)
# + texturas PBR reales 2K (Poly Haven CC0: asphalt_02, metal_plate, rusty_metal_02)
# + corte lateral mecanico con borde naranja, interior hidraulico real y animacion de prensa.
import bpy, bmesh, math, os, random, sys, time, urllib.request, json
from mathutils import Vector, Matrix, Euler

D = bpy.data
S = bpy.context.scene
FPS = 24
TOTAL = 192  # 8.0 segundos exactos

# Limpiar escena por defecto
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

# Texturas PBR CC0 Poly Haven (2K JPG)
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

# Importar GLB del camion
bpy.ops.import_scene.gltf(filepath=glb_path)
bpy.context.view_layer.update()

def world_bbox(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]; zs = [p.z for p in pts]
    return Vector((min(xs), min(ys), min(zs))), Vector((max(xs), max(ys), max(zs)))

# Inspeccionar todos los objetos importados
truck_objs = [o for o in D.objects if o.type == 'MESH']
for o in truck_objs:
    b0, b1 = world_bbox(o)
    print(f'OBJ {o.name:18s} tris={len(o.data.polygons):6d} min=({b0.x:.2f},{b0.y:.2f},{b0.z:.2f}) max=({b1.x:.2f},{b1.y:.2f},{b1.z:.2f})', flush=True)

# Guardar bbox global del camion
g_min = Vector((min(world_bbox(o)[0].x for o in truck_objs),
                min(world_bbox(o)[0].y for o in truck_objs),
                min(world_bbox(o)[0].z for o in truck_objs)))
g_max = Vector((max(world_bbox(o)[1].x for o in truck_objs),
                max(world_bbox(o)[1].y for o in truck_objs),
                max(world_bbox(o)[1].z for o in truck_objs)))
print(f'TRUCK_BBOX min=({g_min.x:.2f},{g_min.y:.2f},{g_min.z:.2f}) max=({g_max.x:.2f},{g_max.y:.2f},{g_max.z:.2f})', flush=True)

# Determinar cual eje es frente/trasera usando Wheel_1 vs Wheel_3
w1 = D.objects.get('Wheel_1_Left')
w3 = D.objects.get('Wheel_3_Left')
w1_pos = w1.matrix_world.translation if w1 else Vector((0, -3, 0))
w3_pos = w3.matrix_world.translation if w3 else Vector((0, 2.5, 0))
print(f'WHEEL_POS front={tuple(round(c,2) for c in w1_pos)} rear={tuple(round(c,2) for c in w3_pos)}', flush=True)

# Asegurar que el frente del camion apunta hacia -Y (si no, rotar el root 180 deg)
# En nuestro encuadre 3/4 queremos ver el lateral derecho (-X) o izquierdo (+X) limpio.
# Si front.y < rear.y, frente = -Y, trasera = +Y, lado derecho del conductor = -X.
# Para maxima comodidad ponemos la camara en (-X, -Y) mirando hacia el centro del camion.
if w1_pos.y > w3_pos.y:
    root_empties = [o for o in D.objects if o.parent is None]
    for r in root_empties:
        r.rotation_euler.z += math.pi
    bpy.context.view_layer.update()
    w1_pos = w1.matrix_world.translation
    w3_pos = w3.matrix_world.translation
    print(f'ROTATED_TO_-Y front={tuple(round(c,2) for c in w1_pos)} rear={tuple(round(c,2) for c in w3_pos)}', flush=True)

# Poner ruedas exactamente tocando Z = 0
z_shift = -g_min.z
if abs(z_shift) > 0.002:
    for r in [o for o in D.objects if o.parent is None]:
        r.location.z += z_shift
    bpy.context.view_layer.update()

body_obj = D.objects.get('Body')
tailgate_obj = D.objects.get('Tailgate')
packer_obj = D.objects.get('Packer')
binlift_obj = D.objects.get('Bin_Lift')

# Guardar transformacion base de Packer y Bin_Lift
packer_base_loc = packer_obj.location.copy() if packer_obj else Vector()
packer_base_rot = packer_obj.rotation_euler.copy() if packer_obj else Euler()
packer_base_quat = packer_obj.rotation_quaternion.copy() if packer_obj else None
packer_rot_mode = packer_obj.rotation_mode if packer_obj else 'XYZ'

# --- Helper materiales PBR con Poly Haven 2K ---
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

# Crear materiales PBR reales
M_ASPH = make_pbr_tex_mat('v3_asphalt', TEX['asph_diff'], TEX['asph_rough'], TEX['asph_nor'],
                          scale=0.35, rough_mult=0.72, tint=(0.03, 0.034, 0.04), tint_fac=0.45,
                          coat=0.18, nor_strength=1.15, metal_val=0.0)
M_STEEL_PLATE = make_pbr_tex_mat('v3_metal_plate', TEX['mp_diff'], TEX['mp_rough'], TEX['mp_nor'],
                                 metal_path=TEX['mp_metal'], scale=0.85, rough_mult=0.85,
                                 tint=(0.24, 0.25, 0.27), tint_fac=0.25, nor_strength=1.0)
M_RUST_STEEL = make_pbr_tex_mat('v3_rust_steel', TEX['rust_diff'], TEX['rust_rough'], TEX['rust_nor'],
                                scale=0.95, rough_mult=0.92, tint=(0.28, 0.16, 0.09), tint_fac=0.25,
                                nor_strength=1.25, metal_val=0.35)
M_CUT_RIM = make_solid_mat('v3_cut_rim', (0.86, 0.14, 0.008), metallic=0.0, rough=0.30, coat=0.35)
M_CHROME = make_solid_mat('v3_chrome', (0.90, 0.92, 0.95), metallic=1.0, rough=0.06)
M_DARK_STEEL = make_solid_mat('v3_dark_steel', (0.09, 0.10, 0.12), metallic=0.95, rough=0.34)
M_HYD_BARREL = make_solid_mat('v3_hyd_barrel', (0.14, 0.16, 0.19), metallic=0.85, rough=0.32, coat=0.3)
M_BRASS = make_solid_mat('v3_brass', (0.82, 0.58, 0.18), metallic=1.0, rough=0.22)
M_BAG_BLK = make_solid_mat('v3_bag_blk', (0.018, 0.020, 0.024), metallic=0.0, rough=0.24, coat=0.25)
M_BAG_BLU = make_solid_mat('v3_bag_blu', (0.035, 0.085, 0.16), metallic=0.0, rough=0.28, coat=0.22)
M_CARD = make_solid_mat('v3_cardboard', (0.34, 0.23, 0.13), metallic=0.0, rough=0.86)
M_PAPER = make_solid_mat('v3_paper', (0.58, 0.54, 0.46), metallic=0.0, rough=0.82)

# Mejorar materiales del camion importado (pintura industrial sobria estilo Mustard/Animagraffs + clearcoat + emision faros)
for M in D.materials:
    if not M.use_nodes:
        continue
    bsdf = next((n for n in M.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not bsdf:
        continue
    nm = M.name
    if nm == 'Paint_Lime':
        # Cambiar verde lima chillón por verde-pizarra municipal elegante satinado
        if not bsdf.inputs['Base Color'].is_linked:
            bsdf.inputs['Base Color'].default_value = (0.055, 0.165, 0.195, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.28
        bsdf.inputs['Roughness'].default_value = 0.26
        bsdf.inputs['Coat Weight'].default_value = 0.65
        bsdf.inputs['Coat Roughness'].default_value = 0.10
    elif nm == 'Paint_White':
        if not bsdf.inputs['Base Color'].is_linked:
            bsdf.inputs['Base Color'].default_value = (0.58, 0.61, 0.64, 1.0)
        bsdf.inputs['Metallic'].default_value = 0.08
        bsdf.inputs['Roughness'].default_value = 0.30
        bsdf.inputs['Coat Weight'].default_value = 0.55
        bsdf.inputs['Coat Roughness'].default_value = 0.12
    elif nm == 'Stripe_Orange':
        bsdf.inputs['Coat Weight'].default_value = 0.45
        bsdf.inputs['Roughness'].default_value = 0.32
    elif nm in ('Chrome', 'Hydraulic', 'Lamp_Chrome', 'Mirror'):
        bsdf.inputs['Metallic'].default_value = 1.0
        bsdf.inputs['Roughness'].default_value = min(bsdf.inputs['Roughness'].default_value, 0.10)
    elif nm in ('Steel', 'Alu', 'Disc', 'Nut', 'Bolt'):
        bsdf.inputs['Metallic'].default_value = 1.0
        bsdf.inputs['Roughness'].default_value = 0.32
    elif nm == 'Beacon':
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.38, 0.02, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 8.0
    elif nm in ('Projector', 'LED'):
        bsdf.inputs['Emission Color'].default_value = (0.95, 0.96, 1.0, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 4.5
    elif nm == 'Lamp_Amber':
        bsdf.inputs['Emission Color'].default_value = (1.0, 0.42, 0.04, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 2.2
    elif nm == 'Lamp_Red':
        bsdf.inputs['Emission Color'].default_value = (0.95, 0.05, 0.02, 1.0)
        bsdf.inputs['Emission Strength'].default_value = 2.0

# --- CORTE LATERAL LIMPIO EN LA CARROCERIA (Body) Y PORTON TRASERO (Tailgate) ---
# Medimos Body y Tailgate en mundo para cortar SOLO la pared del lado camara (-X)
# por encima del chasis/ruedas (Z > 1.38) y detras de la cabina (Y > cab_rear_y)
b_min, b_max = world_bbox(body_obj)
t_min, t_max = world_bbox(tailgate_obj) if tailgate_obj else (b_min, b_max)

# Buscar el limite delantero del compactador: esta detras de Wheel_1 y suele ser ~Y=-1.8 a -1.5
# En vinish garbage-truck, la cabina esta al frente (Y mas negativo) hasta ~Y=-1.85 y la tolva sigue hasta t_max.y
cut_y_start = w1_pos.y + 1.85  # detras de la cabina y frente del tanque hidraulico
cut_y_end = t_max.y - 0.14
cut_z_bot = 1.48               # por encima del chasis, deposito de combustible y guardabarros
cut_z_top = b_max.z + 0.30
cut_x_outer = b_min.x - 0.50   # lado camara (-X)
cut_x_inner = -0.18            # abre bien el interior dejando el otro lateral intacto

print(f'CUT_BOX x=[{cut_x_outer:.2f},{cut_x_inner:.2f}] y=[{cut_y_start:.2f},{cut_y_end:.2f}] z=[{cut_z_bot:.2f},{cut_z_top:.2f}]', flush=True)

def make_cutter(name, x0, x1, y0, y1, z0, z1, mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = D.objects.new(name, me)
    S.collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.hide_render = True
    obj.display_type = 'WIRE'
    return obj

cutter_body = make_cutter('cutter_body', cut_x_outer, cut_x_inner, cut_y_start, cut_y_end, cut_z_bot, cut_z_top, M_CUT_RIM)
cutter_tail = make_cutter('cutter_tail', cut_x_outer, cut_x_inner, cut_y_start, cut_y_end, cut_z_bot, cut_z_top, M_CUT_RIM)

# Aplicar modificador Boolean (EXACT) al Body y al Tailgate para que las caras de corte queden naranjas
for target, cutter in [(body_obj, cutter_body), (tailgate_obj, cutter_tail)]:
    if target is None:
        continue
    if M_CUT_RIM.name not in [m.name for m in target.data.materials if m]:
        target.data.materials.append(M_CUT_RIM)
    mod = target.modifiers.new('corte_lateral', 'BOOLEAN')
    mod.operation = 'DIFFERENCE'
    mod.solver = 'EXACT'
    mod.object = cutter
    mod.material_mode = 'TRANSFER'

# --- INTERIOR MECANICO REALISTA (suelo acero, railes, placa eyectora, cilindros hidraulicos, basura realista) ---
col_int = D.collections.new('INTERIOR_V3')
S.collection.children.link(col_int)

def add_box(name, cx, cy, cz, sx, sy, sz, mat, bevel=0.015, rot=(0,0,0)):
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

# Suelo interior de chapa metalica acanalada (dentro de la caja compactadora)
in_y0 = cut_y_start + 0.08
in_y1 = cut_y_end - 0.10
in_x0 = -0.14
in_x1 = 1.02
in_z_floor = cut_z_bot + 0.04
in_z_ceil = b_max.z - 0.18

add_box('int_floor', (in_x0+in_x1)*0.5, (in_y0+in_y1)*0.5, in_z_floor,
        (in_x1-in_x0), (in_y1-in_y0), 0.08, M_STEEL_PLATE, bevel=0.01)

# Revestimiento trasero interior oxidado/usado en el lado lejano (+X)
add_box('int_far_wall', in_x1 - 0.04, (in_y0+in_y1)*0.5, (in_z_floor+in_z_ceil)*0.5,
        0.07, (in_y1-in_y0), (in_z_ceil-in_z_floor), M_RUST_STEEL, bevel=0.01)

# Costillas verticales estructurales de refuerzo (detras del corte, lado lejano)
n_ribs = 7
for i in range(n_ribs):
    ry = in_y0 + 0.35 + i * ((in_y1 - in_y0 - 0.70) / max(1, n_ribs - 1))
    add_box(f'int_rib_{i}', in_x1 - 0.10, ry, (in_z_floor+in_z_ceil)*0.5,
            0.09, 0.07, (in_z_ceil-in_z_floor-0.08), M_DARK_STEEL, bevel=0.008)

# Dos railes guia de acero en el suelo para la placa eyectora
for rx in (0.12, 0.72):
    add_box(f'int_rail_{rx:.2f}', rx, (in_y0+in_y1)*0.5, in_z_floor + 0.08,
            0.09, (in_y1-in_y0-0.12), 0.08, M_DARK_STEEL, bevel=0.008)

# Placa eyectora pesada (situada en el tercio delantero de la caja)
eject_y = in_y0 + 1.15
eject_plate = add_box('eject_plate', 0.42, eject_y, in_z_floor + 0.85,
                      1.06, 0.16, 1.56, M_RUST_STEEL, bevel=0.02)
# Refuerzos en X de la placa eyectora + cabezales laton
add_box('eject_frame_top', 0.42, eject_y - 0.06, in_z_floor + 1.52,
        1.02, 0.12, 0.12, M_DARK_STEEL, bevel=0.01)
add_box('eject_frame_mid', 0.42, eject_y - 0.06, in_z_floor + 0.82,
        1.02, 0.12, 0.12, M_DARK_STEEL, bevel=0.01)

# Cilindro hidraulico telescopico central de 3 etapas (empuja la placa eyectora)
add_cyl_between('eject_cyl_1', (0.42, in_y0 + 0.08, in_z_floor + 0.86),
                (0.42, eject_y - 0.50, in_z_floor + 0.86), 0.088, M_HYD_BARREL)
add_cyl_between('eject_cyl_2', (0.42, eject_y - 0.52, in_z_floor + 0.86),
                (0.42, eject_y - 0.22, in_z_floor + 0.86), 0.062, M_CHROME)
add_cyl_between('eject_cyl_3', (0.42, eject_y - 0.24, in_z_floor + 0.86),
                (0.42, eject_y - 0.04, in_z_floor + 0.86), 0.042, M_CHROME)
add_cyl_between('eject_collar', (0.42, eject_y - 0.54, in_z_floor + 0.86),
                (0.42, eject_y - 0.46, in_z_floor + 0.86), 0.098, M_BRASS)

# Placa compactadora interna articulada (pala de prensa visible en la tolva trasera)
pivot_y = in_y1 - 1.28
pivot_z = in_z_floor + 1.48
press_pivot = D.objects.new('press_pivot', None)
press_pivot.location = (0.36, pivot_y, pivot_z)
col_int.objects.link(press_pivot)

# Brazo / pala de compactacion
pala = add_box('press_blade', 0.36, pivot_y + 0.18, pivot_z - 0.62,
               0.98, 0.14, 1.05, M_STEEL_PLATE, bevel=0.018, rot=(math.radians(-18), 0, 0))
pala_lip = add_box('press_lip', 0.36, pivot_y + 0.34, pivot_z - 1.06,
                   1.00, 0.22, 0.12, M_CUT_RIM, bevel=0.012, rot=(math.radians(-18), 0, 0))
pala.parent = press_pivot; pala.matrix_parent_inverse = press_pivot.matrix_world.inverted()
pala_lip.parent = press_pivot; pala_lip.matrix_parent_inverse = press_pivot.matrix_world.inverted()

# Cilindro hidraulico superior visible que empuja la pala de compactacion (animado por frame)
cyl_top_anchor = Vector((0.02, pivot_y - 0.85, pivot_z + 0.18))
cyl_rod_anchor_local = Vector((-0.34, 0.16, -0.34))  # respecto a press_pivot
hyd_barrel_top = add_cyl_between('press_hyd_barrel', cyl_top_anchor,
                                 (0.02, pivot_y - 0.15, pivot_z - 0.05), 0.068, M_HYD_BARREL)
hyd_rod_top = add_cyl_between('press_hyd_rod', (0.02, pivot_y - 0.30, pivot_z),
                              press_pivot.matrix_world @ cyl_rod_anchor_local, 0.038, M_CHROME)
# Tubos de manguera hidraulica rigidos (detalle industrial)
add_cyl_between('hyd_line_1', (0.02, in_y0 + 0.15, in_z_ceil - 0.12),
                (0.02, pivot_y - 0.85, in_z_ceil - 0.12), 0.018, M_BRASS, segs=12)
add_cyl_between('hyd_line_2', (0.02, in_y0 + 0.15, in_z_ceil - 0.20),
                (0.02, pivot_y - 0.85, in_z_ceil - 0.20), 0.018, M_DARK_STEEL, segs=12)

# --- RESIDUOS REALISTAS (bolsas arrugadas esculpidas + cajas de carton prensadas) ---
random.seed(42)
waste_objs = []
def add_trash_bag(name, loc, scale, mat, seed):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    rng = random.Random(seed)
    for v in bm.verts:
        p = v.co
        bump = (math.sin(p.x*5.2+seed) * math.cos(p.y*4.7-seed) * 0.14
                + math.sin(p.z*8.1+p.x*4.3) * 0.07
                + rng.uniform(-0.035, 0.035))
        v.co = Vector((p.x * scale[0] * (1 + bump),
                       p.y * scale[1] * (1 + bump),
                       p.z * scale[2] * (1 + bump * 0.8)))
        if v.co.z < -scale[2] * 0.55:
            v.co.z = -scale[2] * 0.55  # apoyo plano en el suelo
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    o = D.objects.new(name, me)
    o.location = loc
    o.data.materials.append(mat)
    col_int.objects.link(o)
    waste_objs.append((o, Vector(loc), Vector(scale)))
    return o

# Monton compactado entre la placa eyectora y la pala de prensa
bag_specs = [
    (0.18, eject_y + 0.55, in_z_floor + 0.28, (0.28, 0.30, 0.26), M_BAG_BLK, 1),
    (0.55, eject_y + 0.62, in_z_floor + 0.30, (0.30, 0.32, 0.28), M_BAG_BLU, 2),
    (0.32, eject_y + 0.98, in_z_floor + 0.26, (0.32, 0.28, 0.24), M_BAG_BLK, 3),
    (0.68, eject_y + 1.05, in_z_floor + 0.32, (0.28, 0.30, 0.29), M_BAG_BLK, 4),
    (0.24, eject_y + 0.78, in_z_floor + 0.62, (0.26, 0.27, 0.23), M_BAG_BLU, 5),
    (0.54, eject_y + 0.88, in_z_floor + 0.66, (0.25, 0.26, 0.22), M_BAG_BLK, 6),
    (0.36, eject_y + 1.32, in_z_floor + 0.25, (0.29, 0.28, 0.23), M_BAG_BLK, 7),
    (0.62, eject_y + 1.40, in_z_floor + 0.28, (0.27, 0.27, 0.25), M_BAG_BLU, 8),
    (0.40, eject_y + 1.18, in_z_floor + 0.56, (0.24, 0.26, 0.20), M_BAG_BLK, 9),
]
for i, (bx, by, bz, bs, bm_mat, sd) in enumerate(bag_specs):
    add_trash_bag(f'bag_{i}', (bx, by, bz), bs, bm_mat, sd)

# Algunas cajas de carton y papel aplastados
add_box('card_1', 0.48, eject_y + 0.42, in_z_floor + 0.55, 0.38, 0.28, 0.22, M_CARD, bevel=0.01, rot=(0.12, -0.08, 0.35))
add_box('card_2', 0.18, eject_y + 1.18, in_z_floor + 0.50, 0.32, 0.30, 0.18, M_CARD, bevel=0.01, rot=(-0.15, 0.18, -0.22))
add_box('paper_1', 0.42, eject_y + 0.90, in_z_floor + 0.82, 0.24, 0.18, 0.05, M_PAPER, bevel=0.005, rot=(0.22, 0.1, 0.5))

# --- SUELO DE ASFALTO 2K PBR ---
bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=6, y_segments=6, size=80.0)
me_g = D.meshes.new('v3_ground')
bm_g.to_mesh(me_g)
bm_g.free()
o_g = D.objects.new('v3_ground', me_g)
o_g.location = (0.0, 0.0, 0.0)
o_g.data.materials.append(M_ASPH)
S.collection.objects.link(o_g)

# --- MUNDO: HDRI calle real atenuado + fondo pizarra limpio (Mustard/Animagraffs) ---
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
bg_lit.inputs[1].default_value = 0.26
bg_cam = tw.nodes.new('ShaderNodeBackground')
bg_cam.inputs[0].default_value = (0.020, 0.030, 0.044, 1.0)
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

# Sol rasante suave
sd = D.lights.new('sun_key', 'SUN')
sd.energy = 1.6
sd.color = (1.0, 0.91, 0.80)
sd.angle = math.radians(2.0)
so = D.objects.new('sun_key', sd)
so.rotation_euler = (math.radians(46), 0, math.radians(-38))
S.collection.objects.link(so)

# Interior calido ambar dentro del corte
mid_y = (in_y0 + in_y1) * 0.5
add_area('int_warm_1', (-1.85, eject_y + 0.55, 2.75), (0.35, eject_y + 0.70, 2.05), 260, 1.5, (1.0, 0.76, 0.44))
add_area('int_warm_2', (-1.85, pivot_y + 0.15, 2.65), (0.35, pivot_y + 0.10, 2.05), 240, 1.3, (1.0, 0.72, 0.38))
# Recorte frio azulado desde arriba-atras
add_area('rim_cool', (3.6, 3.2, 5.2), (0.0, 0.2, 1.9), 420, 2.2, (0.48, 0.74, 1.0))
# Relleno suave para cabina y neumaticos
add_area('cab_fill', (-4.2, -5.6, 2.4), (-0.2, -2.5, 1.6), 145, 2.6, (0.76, 0.86, 1.0))
add_area('undercarriage', (-2.8, 0.4, 0.55), (0.0, 0.4, 0.75), 42, 2.0, (0.74, 0.84, 1.0))

# --- CAMARA ---
cam_d = D.cameras.new('cam_v3')
cam_d.lens = 35.0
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
S.view_settings.exposure = 0.18
S.render.use_motion_blur = os.environ.get('MB', '1') == '1'
S.render.motion_blur_shutter = 0.40

# --- Animacion por fotograma (prensa + cilindro + camara + pulso de balizas) ---
def update_cyl(obj, p0, p1):
    if obj is None:
        return
    p0 = Vector(p0); p1 = Vector(p1)
    vec = p1 - p0
    obj.location = (p0 + p1) * 0.5
    obj.rotation_euler = vec.to_track_quat('Z', 'Y').to_euler()

def set_frame_state(f):
    p = f / max(1, TOTAL - 1)
    ep = p * p * (3 - 2 * p)

    # Balanceo suave de la pala compactadora empujando la basura hacia delante
    swing = math.radians(-10.0 + 48.0 * (p ** 1.05))
    press_pivot.rotation_euler = (swing, 0.0, 0.0)
    bpy.context.view_layer.update()

    # Actualizar barra cromada telescopica conectada a la pala
    tip = press_pivot.matrix_world @ cyl_rod_anchor_local
    update_cyl(hyd_barrel_top, cyl_top_anchor, cyl_top_anchor.lerp(tip, 0.56))
    update_cyl(hyd_rod_top, cyl_top_anchor.lerp(tip, 0.30), tip)

    # Tambien mover el nodo Packer nativo del GLB sutilmente en sintonia
    if packer_obj:
        if packer_rot_mode == 'QUATERNION' and packer_base_quat is not None:
            packer_obj.rotation_quaternion = packer_base_quat
        else:
            packer_obj.rotation_euler = Euler((packer_base_rot.x + math.radians(18.0 * ep),
                                               packer_base_rot.y, packer_base_rot.z), 'XYZ')

    # Pequeña compresion de las bolsas de basura cuando entra la pala
    comp = max(0.0, (p - 0.35) / 0.65)
    for o, base_loc, _ in waste_objs:
        o.location.y = base_loc.y - 0.14 * comp * (1.0 if base_loc.y > eject_y + 0.9 else 0.35)

    # Pulso ambar de la baliza superior
    beacon_mat = D.materials.get('Beacon')
    if beacon_mat and beacon_mat.use_nodes:
        bsdf = next((n for n in beacon_mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if bsdf:
            bsdf.inputs['Emission Strength'].default_value = 5.0 + 7.0 * (0.5 + 0.5 * math.sin(f * 0.45))

    # Arco de camara 3/4 limpio mostrando cabina + lateral abierto + mecanismo + ruedas
    loc = Vector((-6.85, -4.95, 2.75)).lerp(Vector((-5.25, -2.55, 2.38)), ep)
    tgt = Vector((0.05, 0.35, 1.88)).lerp(Vector((0.10, 0.78, 1.98)), ep)
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 35.0 + 4.0 * ep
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
