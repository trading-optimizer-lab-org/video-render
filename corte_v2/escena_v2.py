# Carga camion/escena.py en modo corte lateral (c_m1..c_m2 en movimiento),
# aplica las mejoras v2.1 (sin casas de juguete, sin cubo fill plano, corte naranja industrial,
# contraste calido/frio Mustard y camara 3/4 con aire) y renderiza animatic o final en Cycles CPU.
import bpy, bmesh, math, os, random, sys, time
from mathutils import Vector, Matrix, noise

CAMION_DIR = os.path.abspath('camion')
sys.path.insert(0, CAMION_DIR)
escena_path = os.path.join(CAMION_DIR, 'escena.py')
g = {'__file__': escena_path, '__name__': 'escena_base'}
exec(compile(open(escena_path, encoding='utf-8').read(), escena_path, 'exec'), g)

D = bpy.data
S = bpy.context.scene
T = g['T']
COL = g['COL']
RAIZ = D.objects['body'].parent
FPS = 24
TOTAL = 192  # 8.0 segundos exactos a 24 fps

# Ocultar casas/arboles planos de juguete (CALLE) y usar fondo oscuro limpio estilo Mustard/Animagraffs
for c in COL.values():
    c.hide_render = True
for gr_name in ('T', 'T_cov', 'T_cut'):
    if gr_name in COL:
        COL[gr_name].hide_render = False
T.cut_(True)
COL['T_near'].hide_render = True
g['nofire']()
g['tags_off']()
T.root.location = (0, 0, 0)
T.root.rotation_euler = (0, 0, 0)
for o in T.pr:
    o.hide_render = True

# Ocultar el bloque marron plano "fill" que mataba el realismo detras de la tolva
if hasattr(T, 'fill') and T.fill:
    T.fill.hide_render = True

# Pose inicial y ejecucion de mejora geometrica/material (una sola vez)
T.pose(q=0.05, e=2.65, hop=0.88)

MEJ_DIR = os.path.abspath('corte_v2')
mej_src = open(os.path.join(MEJ_DIR, 'mejora_corte.py'), encoding='utf-8').read()
exec(compile(mej_src, 'mejora_corte.py', 'exec'), globals())

# Suelo de asfalto oscuro satinado (sin casas ni arboles planos) para sombras de contacto y reflejos
bm_g = bmesh.new()
bmesh.ops.create_grid(bm_g, x_segments=4, y_segments=4, size=60.0)
me_g = D.meshes.new('v2_ground')
bm_g.to_mesh(me_g)
bm_g.free()
o_g = D.objects.new('v2_ground', me_g)
D.collections['MEJORA'].objects.link(o_g)
o_g.location = (1.0, 0.0, 0.0)
if 'asph' in D.materials:
    o_g.data.materials.append(D.materials['asph'])

# --- HDRI calle real atenuado + fondo visible mas sobrio (Mustard cool slate / dark industrial)
hdri_path = os.path.abspath('calle.hdr')
if not os.path.exists(hdri_path):
    import urllib.request
    req = urllib.request.Request(
        'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/urban_street_01_2k.hdr',
        headers={'User-Agent': 'video-scene'}
    )
    open(hdri_path, 'wb').write(urllib.request.urlopen(req, timeout=90).read())

W = D.worlds.get('mej_hdri') or D.worlds.new('mej_hdri')
W.use_nodes = True
tw = W.node_tree
tw.nodes.clear()
co_w = tw.nodes.new('ShaderNodeTexCoord')
mp_w = tw.nodes.new('ShaderNodeMapping')
mp_w.inputs['Rotation'].default_value = (0, 0, math.radians(110))
env_w = tw.nodes.new('ShaderNodeTexEnvironment')
env_w.image = D.images.load(hdri_path, check_existing=True)
bg_lit = tw.nodes.new('ShaderNodeBackground')
bg_lit.inputs[1].default_value = 0.24  # reflejos naturales frios sin lavar sombras
bg_cam = tw.nodes.new('ShaderNodeBackground')
bg_cam.inputs[0].default_value = (0.022, 0.032, 0.044, 1.0)  # fondo azul-pizarra muy sobrio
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

# --- PBR estricto: metal 0 o 1, barniz y desgaste realista en cantos
def principled(n):
    M = D.materials.get(n)
    return (M, next((x for x in M.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)) if M else (None, None)

# Material de asfalto oscuro humedo con reflejo sutil
material('asph', (0.025, 0.028, 0.032), rugoso=0.42, metal=0.0, grano=0.09, escala=55, sucio=0.35)
# Corte naranja industrial saturado (evita el tono salmon pastel)
material('cut', (0.68, 0.065, 0.002), rugoso=0.36, metal=0.0, sucio=0.22, grano=0.012)
# Refuerzo interior oscuro en la cubeta de la tolva para que el acero luzca creible
material('rust', (0.10, 0.088, 0.075), rugoso=0.58, metal=0.0, rayas=0.25, grano=0.09, sucio=0.88)
material('bagk', (0.013, 0.015, 0.018), rugoso=0.22, metal=0.0, grano=0.055, escala=16, sucio=0.35)
material('blk', (0.028, 0.028, 0.032), rugoso=0.46, metal=0.0, sucio=0.3)
material('wht', (0.48, 0.50, 0.53), rugoso=0.44, metal=0.0, barro=0.35, rayas=0.18, sucio=0.55)

for n, met in (
    ('paint', 0), ('paint2', 0), ('yel', 0), ('cut', 0),
    ('steel', 1), ('dsteel', 1), ('chrome', 1),
    ('rust', 0), ('bagk', 0), ('bagw', 0), ('rub', 0),
    ('card', 0), ('card2', 0), ('paper', 0), ('asph', 0),
):
    M, b = principled(n)
    if b:
        b.inputs['Metallic'].default_value = met

for n in ('paint', 'paint2', 'yel', 'cut'):
    M, b = principled(n)
    if not b:
        continue
    b.inputs['Coat Weight'].default_value = 0.28 if n == 'cut' else 0.42
    b.inputs['Coat Roughness'].default_value = 0.16
    t = M.node_tree
    bev = t.nodes.new('ShaderNodeBevel')
    bev.inputs['Radius'].default_value = 0.022
    bev.samples = 5
    geo = t.nodes.new('ShaderNodeNewGeometry')
    dot = t.nodes.new('ShaderNodeVectorMath')
    dot.operation = 'DOT_PRODUCT'
    t.links.new(bev.outputs[0], dot.inputs[0])
    t.links.new(geo.outputs['Normal'], dot.inputs[1])
    roto = t.nodes.new('ShaderNodeTexNoise')
    roto.inputs['Scale'].default_value = 24
    roto.inputs['Detail'].default_value = 8
    t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'], roto.inputs['Vector'])
    canto = t.nodes.new('ShaderNodeMapRange')
    canto.inputs['From Min'].default_value = 0.998
    canto.inputs['From Max'].default_value = 0.92
    t.links.new(dot.outputs['Value'], canto.inputs['Value'])
    trozos = t.nodes.new('ShaderNodeMapRange')
    trozos.inputs['From Min'].default_value = 0.47
    trozos.inputs['From Max'].default_value = 0.56
    t.links.new(roto.outputs[0], trozos.inputs['Value'])
    mascara = t.nodes.new('ShaderNodeMath')
    mascara.operation = 'MULTIPLY'
    t.links.new(canto.outputs[0], mascara.inputs[0])
    t.links.new(trozos.outputs[0], mascara.inputs[1])
    previo = b.inputs['Base Color'].links[0].from_socket
    mix = t.nodes.new('ShaderNodeMixRGB')
    mix.inputs[2].default_value = (0.34, 0.32, 0.29, 1)
    t.links.new(mascara.outputs[0], mix.inputs[0])
    t.links.new(previo, mix.inputs[1])
    t.links.new(mix.outputs[0], b.inputs['Base Color'])

# Quitar bisel en bordes coplanares y desplazar ligeramente para eliminar triangulos negros
for n in ('cutt', 'cutb'):
    o = D.objects.get(n)
    if o:
        for m in [m for m in o.modifiers if m.name.startswith('mej')]:
            o.modifiers.remove(m)
        me = o.data
        if 'desfase' not in me:
            me['desfase'] = 1
            for i, v in enumerate(me.vertices):
                v.co.y -= (i // 8) * 0.00045
            me.update()

# Tapa oscura detras de las rendijas del suelo curvo de la tolva (ARC) para evitar rayas negras visibles
if 'tb' in D.objects:
    tb_obj = D.objects['tb']
    # Asegurar que el sol de escena no lave la zona de corte
sol = D.objects['sun']
sol.rotation_euler = (math.radians(48), 0, math.radians(-42))
sol.data.energy = 1.35
sol.data.color = (1.0, 0.90, 0.78)
sol.data.angle = math.radians(2.2)

for ln in ('mej_interior', 'mej_recorte', 'mej_bajos', 'mej_relleno', 'mej_tolva_calida'):
    lo = D.objects.get(ln)
    if lo:
        D.objects.remove(lo)

# Trio cinematico calido/frio (Mustard + CHARGE)
luz('interior', (1.1, -2.5, 3.6), (2.0, 0.25, 1.9), 240, 2.0, (1.0, 0.76, 0.46))
luz('tolva_calida', (-1.5, -2.5, 2.7), (-0.95, 0.15, 1.45), 210, 1.4, (1.0, 0.72, 0.40))
luz('recorte', (-3.2, 2.1, 4.7), (0.5, -0.2, 2.0), 280, 1.3, (0.48, 0.72, 1.0))
luz('bajos', (0.6, -3.5, 0.65), (0.8, 0.0, 0.85), 28, 1.8, (0.72, 0.84, 1.0))
luz('relleno', (3.6, -3.3, 2.2), (4.2, 0.5, 2.0), 65, 2.4, (0.78, 0.86, 1.0))

# --- Color AgX Punchy + DOF y Motion Blur
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Punchy'
S.view_settings.exposure = 0.25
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
S.render.use_motion_blur = os.environ.get('MB', '1') == '1'
S.render.motion_blur_shutter = 0.42

cam = S.camera
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 4.0
cam.data.dof.aperture_blades = 7

def set_frame_state(f):
    p = f / max(1, TOTAL - 1)
    # Ciclo completo 1 OPEN -> 2 DOWN -> inicio de 3 SWEEP (sin topar con suelo)
    q = 0.05 + 2.15 * (p ** 1.05)
    e = 2.65 + 0.14 * max(0.0, (p - 0.60) / 0.40)
    T.pose(q=q, e=e, hop=0.88)
    for o in T.pr:
        o.hide_render = True
    if hasattr(T, 'fill') and T.fill:
        T.fill.hide_render = True
    # Camara con mas aire vertical y arco 3/4 suave (nunca corta el borde superior)
    ep = p * p * (3 - 2 * p)
    loc = Vector((-4.15, -6.55, 2.55)).lerp(Vector((-3.10, -5.45, 2.26)), ep)
    tgt = Vector((0.35, 0.05, 1.96)).lerp(Vector((-0.25, 0.08, 1.78)), ep)
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 32.0 + 3.5 * ep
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

out_dir = os.path.abspath(os.environ.get('OUT', 'salida_v2'))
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
