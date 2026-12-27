# Carga camion/escena.py en modo corte lateral (c_m1..c_m2 en movimiento),
# aplica todas las mejoras del estudio 3D (2026-12-27) y renderiza preview o tramo en Cycles CPU.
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
SH = g['SH']
RAIZ = D.objects['body'].parent
FPS = 24
TOTAL = 192  # 8.0 segundos exactos a 24 fps

# Preparar visibilidad: calle con luz real + camion cortado, sin etiquetas flotantes primitivas
HIDE_ALL = list(COL.values())
for c in HIDE_ALL:
    c.hide_render = True
for gr_name in ('CALLE', 'L_day', 'T', 'T_cov', 'COCHES', 'BINS', 'T_cut'):
    if gr_name in COL:
        COL[gr_name].hide_render = False
T.cut_(True)
COL['T_near'].hide_render = True
if 'FX' in COL:
    COL['FX'].hide_render = True
if 'CERCA' in COL:
    COL['CERCA'].hide_render = True
g['env']('day')
g['nofire']()
g['tags_off']()
T.root.location = (0, 0, 0)
T.root.rotation_euler = (0, 0, 0)
for o in T.pr:
    o.hide_render = True

# --- Pose inicial y ejecucion de mejora geometrica/material (una sola vez)
T.pose(q=0.05, e=2.65, hop=0.88)

MEJ_DIR = os.path.abspath('corte_v2')
mej_src = open(os.path.join(MEJ_DIR, 'mejora_corte.py'), encoding='utf-8').read()
exec(compile(mej_src, 'mejora_corte.py', 'exec'), globals())

# --- Reglas de oro del estudio 3D (2026-12-27): HDRI calle atenuado + contraste calido/frio Mustard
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
mp_w.inputs['Rotation'].default_value = (0, 0, math.radians(105))
env_w = tw.nodes.new('ShaderNodeTexEnvironment')
env_w.image = D.images.load(hdri_path, check_existing=True)
bg_w = tw.nodes.new('ShaderNodeBackground')
bg_w.inputs[1].default_value = 0.42  # exterior mas sobrio para que el corte calido destaque (Mustard)
ow_w = tw.nodes.new('ShaderNodeOutputWorld')
tw.links.new(co_w.outputs['Generated'], mp_w.inputs[0])
tw.links.new(mp_w.outputs[0], env_w.inputs[0])
tw.links.new(env_w.outputs[0], bg_w.inputs[0])
tw.links.new(bg_w.outputs[0], ow_w.inputs[0])
S.world = W

# --- PBR estricto: metal 0 o 1, barniz Clearcoat y desgaste realista en cantos
def principled(n):
    M = D.materials.get(n)
    return (M, next((x for x in M.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None)) if M else (None, None)

for n, met in (
    ('paint', 0), ('paint2', 0), ('yel', 0), ('cut', 0),
    ('steel', 1), ('dsteel', 1), ('chrome', 1),
    ('rust', 0), ('bagk', 0), ('bagw', 0), ('rub', 0),
    ('card', 0), ('card2', 0), ('paper', 0),
):
    M, b = principled(n)
    if b:
        b.inputs['Metallic'].default_value = met

# Desgaste en cantos (ShaderNodeBevel dot product) + barniz en chapa pintada
for n in ('paint', 'paint2', 'yel', 'cut'):
    M, b = principled(n)
    if not b:
        continue
    b.inputs['Coat Weight'].default_value = 0.45
    b.inputs['Coat Roughness'].default_value = 0.14
    t = M.node_tree
    bev = t.nodes.new('ShaderNodeBevel')
    bev.inputs['Radius'].default_value = 0.022
    bev.samples = 6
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
    mix.inputs[2].default_value = (0.38, 0.36, 0.33, 1)
    t.links.new(mascara.outputs[0], mix.inputs[0])
    t.links.new(previo, mix.inputs[1])
    t.links.new(mix.outputs[0], b.inputs['Base Color'])

# Bolsas humedas con brillo real y sin negros puros
material('bagk', (0.015, 0.016, 0.020), rugoso=0.25, grano=0.05, escala=16, sucio=0.35)
material('blk', (0.032, 0.032, 0.036), rugoso=0.48, sucio=0.3)

# --- Quitar bisel en caras del borde y desplazar para eliminar triangulos negros coplanares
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

# --- Iluminacion cinematografica calida/fria (Mustard + CHARGE)
sol = D.objects['sun']
sol.rotation_euler = (math.radians(52), 0, math.radians(-38))
sol.data.energy = 2.4
sol.data.color = (1.0, 0.90, 0.78)
sol.data.angle = math.radians(1.8)

# Quitar luces previas de mejora_corte y poner trio calido/frio afinado al corte en movimiento
for ln in ('mej_interior', 'mej_recorte', 'mej_bajos', 'mej_relleno', 'mej_tolva_calida'):
    lo = D.objects.get(ln)
    if lo:
        D.objects.remove(lo)

# Interior calido ambar focalizado en tolva/pala y carga prensada
luz('interior', (1.2, -2.5, 3.6), (2.2, 0.25, 1.9), 260, 2.2, (1.0, 0.80, 0.56))
luz('tolva_calida', (-1.5, -2.4, 2.7), (-0.9, 0.2, 1.5), 180, 1.5, (1.0, 0.76, 0.48))
# Recorte frio azulado desde atras para despegar silueta metalica
luz('recorte', (-3.2, 1.9, 4.6), (0.8, -0.2, 2.0), 210, 1.4, (0.56, 0.74, 1.0))
# Relleno suave en chasis/ruedas para que no se empasten los bajos
luz('bajos', (0.6, -3.3, 0.65), (0.8, 0.0, 0.85), 34, 1.8, (0.82, 0.88, 1.0))
luz('relleno', (3.4, -3.1, 2.1), (4.0, 0.5, 2.0), 75, 2.4, (0.86, 0.90, 1.0))

# --- Color AgX Punchy + desenfoque de movimiento y profundidad de campo real
S.view_settings.view_transform = 'AgX'
S.view_settings.look = 'AgX - Punchy'
S.view_settings.exposure = 0.45
S.render.engine = 'CYCLES'
c = S.cycles
c.device = 'CPU'
c.use_adaptive_sampling = True
c.use_denoising = True
c.max_bounces = 8
c.diffuse_bounces = 4
c.glossy_bounces = 4
c.transmission_bounces = 4
c.sample_clamp_indirect = 8
S.render.use_motion_blur = os.environ.get('MB', '1') == '1'
S.render.motion_blur_shutter = 0.42

cam = S.camera
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 3.6
cam.data.dof.aperture_blades = 7

# Asegurar que el objeto de enfoque sigue a la pala
def set_frame_state(f):
    p = f / max(1, TOTAL - 1)
    # Movimiento mecanico real: 1 OPEN -> 2 DOWN -> inicio de 3 SWEEP (q: 0.05 -> 2.35)
    q = 0.05 + 2.30 * (p ** 1.05)
    e = 2.65 + 0.14 * max(0.0, (p - 0.62) / 0.38)
    T.pose(q=q, e=e, hop=0.88)
    # Mantener residuos visibles y sin recortar por caja cerrada
    for o in T.pr:
        o.hide_render = True
    # Camara cinematografica: arco suave 3/4 lateral con acercamiento progresivo hacia la pala
    ep = p * p * (3 - 2 * p)  # smoothstep
    loc = Vector((-3.55, -5.65, 2.38)).lerp(Vector((-2.65, -4.65, 2.08)), ep)
    tgt = Vector((-0.20, 0.05, 1.85)).lerp(Vector((-0.55, 0.10, 1.62)), ep)
    cam.location = loc
    cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 34.0 + 4.5 * ep
    cam.data.dof.focus_distance = (tgt - loc).length

# Modo de ejecucion: PREVIEW (3 fotogramas) o RANGE (a:b en PNG)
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
