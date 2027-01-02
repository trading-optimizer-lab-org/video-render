import bpy, bmesh, math, os, sys, time, urllib.request
import numpy as np
from mathutils import Vector, Matrix, noise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mec
from mec import U, N, LIP, T, HL, RB, RH, W, FL, ROOF, pose
D = bpy.data
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene; COL = S.collection
E = os.environ.get
RES = [int(v) for v in E('RES', '1280x720').split('x')]; SPP = int(E('SPP', '48'))
OUT = os.path.abspath(E('OUT', 'salida')); os.makedirs(OUT, exist_ok=True)
fr = E('FRAMES', '0,110,180'); FR = list(range(*map(int, fr.split(':')))) if ':' in fr else [int(x) for x in fr.split(',')]

# ---------- materiales ----------
def tex(slug, kind):
    os.makedirs('tex', exist_ok=True); p = os.path.abspath(f'tex/{slug}_{kind}.jpg')
    if not os.path.exists(p):
        u = f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{slug}/{slug}_{kind}_2k.jpg'
        open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'video-scene'}), timeout=90).read())
    return p

def mat(name, col, metal=0., rough=.4, coat=0., wear=None, dirt=.35, scan=None, scale=.8, bump=.0):
    """Pintura o metal con rugosidad escaneada, suciedad por ruido y canto gastado (nodo Bevel)."""
    M = D.materials.new(name); M.use_nodes = True; nt = M.node_tree; L = nt.links.new
    def nd(t, **k):
        n = nt.nodes.new(t)
        for a, v in k.items(): setattr(n, a, v)
        return n
    b = nt.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .18
    tc = nd('ShaderNodeTexCoord'); geo = nd('ShaderNodeNewGeometry')
    n1 = nd('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.3; n1.inputs['Detail'].default_value = 7; n1.inputs['Roughness'].default_value = .62
    L(geo.outputs['Position'], n1.inputs['Vector'])
    ramp = nd('ShaderNodeMapRange'); ramp.inputs[1].default_value = .38; ramp.inputs[2].default_value = .72; ramp.inputs[4].default_value = dirt
    L(n1.outputs[0], ramp.inputs[0])
    mx = nd('ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*col, 1); mx.inputs[7].default_value = (*[c * .38 + .012 for c in col], 1)
    L(ramp.outputs[0], mx.inputs[0]); colout = mx.outputs[2]
    rg = nd('ShaderNodeMath', operation='MULTIPLY_ADD'); rg.inputs[1].default_value = .28; rg.inputs[2].default_value = rough - .1
    L(n1.outputs[0], rg.inputs[0])
    if scan:
        mp = nd('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3; L(geo.outputs['Position'], mp.inputs['Vector'])
        r = nd('ShaderNodeTexImage', projection='BOX', projection_blend=.3); r.image = D.images.load(tex(scan, 'rough'), check_existing=True); r.image.colorspace_settings.name = 'Non-Color'
        L(mp.outputs[0], r.inputs[0]); L(r.outputs[0], rg.inputs[0])
        bp = nd('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .004
        L(r.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    L(rg.outputs[0], b.inputs['Roughness'])
    if wear:
        bv = nd('ShaderNodeBevel', samples=4); bv.inputs['Radius'].default_value = .014
        dt = nd('ShaderNodeVectorMath', operation='DOT_PRODUCT'); L(bv.outputs[0], dt.inputs[0]); L(geo.outputs['Normal'], dt.inputs[1])
        n2 = nd('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 16; n2.inputs['Detail'].default_value = 5; L(geo.outputs['Position'], n2.inputs['Vector'])
        a = nd('ShaderNodeMath', operation='SUBTRACT'); a.inputs[0].default_value = 1; L(dt.outputs['Value'], a.inputs[1])
        m = nd('ShaderNodeMath', operation='MULTIPLY'); L(a.outputs[0], m.inputs[0]); L(n2.outputs[0], m.inputs[1])
        r2 = nd('ShaderNodeMapRange'); r2.inputs[1].default_value = .035; r2.inputs[2].default_value = .09; L(m.outputs[0], r2.inputs[0])
        mw = nd('ShaderNodeMix', data_type='RGBA'); mw.inputs[7].default_value = (*wear, 1); L(r2.outputs[0], mw.inputs[0]); L(colout, mw.inputs[6]); colout = mw.outputs[2]
    L(colout, b.inputs['Base Color'])
    return M

STEEL = (.55, .56, .57)
M_body = mat('pared', (.20, .205, .20), .25, .55, dirt=.75, scan='metal_plate', bump=.35)
M_tail = mat('porton', (.055, .10, .15), 0, .36, .35, wear=STEEL, dirt=.45)
M_cut = mat('corte', (.80, .76, .66), 0, .5, dirt=.10)
M_blade = mat('pala', (.50, .51, .52), .9, .34, wear=(.85, .85, .84), dirt=.55, scan='metal_plate', bump=.5)
M_edge = mat('filo', (.72, .72, .70), 1, .24, dirt=.25)
M_slide = mat('corredera', (.30, .31, .32), .55, .42, wear=STEEL, dirt=.5)
M_ej = mat('expulsor', (.86, .36, .022), 0, .34, .4, wear=STEEL, dirt=.40)
M_chrome = mat('cromo', (.82, .83, .84), 1, .13, dirt=.06)
M_cyl = mat('cilindro', (.055, .058, .062), .1, .33, .4, wear=STEEL, dirt=.3)
M_dark = mat('oscuro', (.022, .023, .025), .2, .5, wear=(.3, .3, .3), dirt=.3)
M_rub = mat('goma', (.016, .016, .017), 0, .68, dirt=.6, scan='asphalt_02', bump=.15)
M_rim = mat('llanta', (.50, .51, .52), .85, .32, wear=(.8, .8, .8), dirt=.45)
M_hose = mat('manguera', (.012, .012, .013), 0, .42, dirt=.2)
M_floor = mat('suelo', (.030, .034, .040), 0, .42, dirt=.3, scan='asphalt_02', scale=.35, bump=.5)
M_red = mat('piloto', (.5, .012, .008), 0, .2, .8, dirt=.05)
M_amb = mat('reflect', (.75, .70, .62), 0, .3, .3, dirt=.3)

def bagmat(name, col, rough, trans=0.):
    M = D.materials.new(name); M.use_nodes = True; nt = M.node_tree; L = nt.links.new; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Coat Weight'].default_value = .25; b.inputs['Coat Roughness'].default_value = .22
    b.inputs['Subsurface Weight'].default_value = trans; b.inputs['Subsurface Radius'].default_value = (.03, .03, .03)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'dir'
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 5; n.inputs['Detail'].default_value = 6; n.inputs['Distortion'].default_value = 1.6
    L(at.outputs['Vector'], n.inputs['Vector'])
    try: n.noise_type = 'RIDGED_MULTIFRACTAL'
    except Exception: pass
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .42; bp.inputs['Distance'].default_value = .012
    L(n.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value = rough - .07; mr.inputs[4].default_value = rough + .16; L(n.outputs[0], mr.inputs[0]); L(mr.outputs[0], b.inputs['Roughness'])
    return M
BM = [bagmat('b0', (.010, .010, .012), .27), bagmat('b1', (.014, .019, .026), .30), bagmat('b2', (.010, .030, .020), .30), bagmat('b3', (.62, .63, .60), .38, .25), bagmat('b4', (.03, .085, .17), .33)]
M_card = mat('carton', (.36, .215, .105), 0, .82, dirt=.35)

# ---------- geometria ----------
def add(name, me, m, bevel=0., seg=3, smooth=True, parent=None):
    o = D.objects.new(name, me); COL.objects.link(o); me.materials.append(m)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .6; b.harden_normals = True
    if parent: o.parent = parent
    return o
def prof(name, pts, y0, y1, m, bevel=.008, parent=None, seg=3):
    """Poligono XZ extruido en Y."""
    me = D.meshes.new(name); n = len(pts); pts = [tuple(p) for p in pts]
    v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [((i + 1) % n, i, n + i, n + (i + 1) % n) for i in range(n)]
    me.from_pydata(v, [], f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    return add(name, me, m, bevel, seg, True, parent)
def box(name, a, b, m, bevel=.008, parent=None): return prof(name, [(a[0], a[2]), (b[0], a[2]), (b[0], b[2]), (a[0], b[2])], a[1], b[1], m, bevel, parent)
def plate(name, a, b, t, y0, y1, m, bevel=.006, parent=None):
    a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * t / 2
    return prof(name, [a - n, b - n, b + n, a + n], y0, y1, m, bevel, parent)
def cyl(name, r, h, m, bevel=.006, parent=None, axis='Z', v=48):
    me = D.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r, depth=h)
    if axis == 'Y': bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(math.pi / 2, 3, 'X'))
    bm.to_mesh(me); bm.free(); return add(name, me, m, bevel, 2, True, parent)
def pin(x, y, z, r=.03, h=.05, m=None, parent=None):
    o = cyl('pin', r, h, m or M_edge, .005, parent, 'Y', 6 if r < .02 else 32); o.location = (x, y, z); return o
def tube(name, pts, r, m, parent=None):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; s.order_u = 4; o = D.objects.new(name, c); COL.objects.link(o); c.materials.append(m)
    if parent: o.parent = parent
    return o
class Ram:
    """Cilindro hidraulico entre dos puntos; las etapas se reparten el largo."""
    def __init__(s, y, radii, barrel): 
        s.y = y; s.bl = barrel; s.n = len(radii)
        s.o = [cyl('ram', r, 1, M_cyl if i == 0 else M_chrome, 0) for i, r in enumerate(radii)]
        s.c = [cyl('collar', r * 1.13, .05, M_cyl if i == 0 else M_rim, .006) for i, r in enumerate(radii[:-1])]
        s.e = [cyl('ojo', radii[0] * .95, .09, M_cyl, .01, None, 'Y') for _ in range(2)]
    def set(s, a, b):
        a, b = Vector((a[0], s.y, a[1])), Vector((b[0], s.y, b[1])); d = b - a; L = d.length; q = d.to_track_quat('Z', 'Y'); d.normalize()
        ends = [s.bl + (L - s.bl) * i / max(1, s.n - 1) for i in range(s.n)]
        for i, o in enumerate(s.o):
            st = 0 if i == 0 else ends[i - 1] - .06
            o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = a + d * (st + ends[i]) / 2; o.scale = (1, 1, ends[i] - st)
        for i, o in enumerate(s.c): o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = a + d * (ends[i] - .02)
        s.e[0].location, s.e[1].location = a, b

arc = lambda r, a, b, n=40: [HL + r * np.array([math.cos(t), math.sin(t)]) for t in np.linspace(math.radians(a), math.radians(b), n)]
B = np.array; X1 = 4.6
# caja
box('fondo_caja', (-.02, W, FL - .1), (X1, W + .05, ROOF + .1), M_body, .004)
for x in np.arange(.55, X1, .62): box('nervio', (x, W - .035, FL), (x + .07, W + .01, ROOF), M_body, .012)
box('carril', (.1, W - .09, 1.72), (X1, W - .02, 1.82), M_dark, .01)
def doble(a, b, y0=0.0):   # chapa doble cortada: dos pieles crema + alma oscura + tabiques
    a, b = B(a, float), B(b, float); d = (b - a) / np.linalg.norm(b - a); n = B([-d[1], d[0]])
    plate('piel', a + n * .009, b + n * .009, .018, y0, W, M_body, .003); plate('piel', a + n * .081, b + n * .081, .018, y0, W, M_body, .003)
    plate('pielc', a + n * .009, b + n * .009, .020, y0 - .012, y0 + .002, M_cut, .003); plate('pielc', a + n * .081, b + n * .081, .020, y0 - .012, y0 + .002, M_cut, .003)
    plate('alma', a + n * .045, b + n * .045, .05, y0 + .05, W, M_dark, 0)
    L = np.linalg.norm(b - a); k = max(2, round(L / .42))
    for i in range(k + 1):
        q = a + d * (L * i / k); plate('tab', q + n * .012, q + n * .078, .018, y0 - .012, y0 + .2, M_cut, .003)
doble((X1, FL - .001), (0.0, FL - .001)); doble((-.0, ROOF), (X1, ROOF))
# tolva
r1, r2 = RH, RH + .09
outer, inner = arc(r1 + .018, 178, 330), arc(r1, 178, 330)
S2 = LIP - N * 0
def shell(o, i, y0, y1, m, bv): prof('tolva', list(o) + list(i)[::-1], y0, y1, m, bv)
p_in, p_mid, p_o1, p_o2 = [arc(r, 178, 330) + [LIP - N * (r - RH)] for r in (RH, RH + .018, RH + .072, RH + .09)]
shell(p_mid, p_in, 0, W, M_slide, .003); shell(p_mid, p_in, -.012, .002, M_cut, .003); shell(p_o2, p_o1, 0, W, M_tail, .003); shell(p_o2, p_o1, -.012, .002, M_cut, .003); shell(p_o1, p_mid, .05, W, M_dark, 0)
for t in np.linspace(182, 326, 9):
    d = B([math.cos(math.radians(t)), math.sin(math.radians(t))]); plate('tabt', HL + d * (RH + .006), HL + d * (RH + .084), .018, -.012, .2, M_cut, .003)
# porton: lateral del fondo, techo, trasera alta y pico de la boca
lat = [(0.02, 3.34), (-.98, 3.30), (-1.62, 2.72), (-1.80, 2.30), (-1.80, 1.2)] + [tuple(p) for p in arc(RH + .09, 182, 330)] + [(0.02, 1.2)]
prof('lateral', lat, W, W + .05, M_tail, .01)
for a, b in (((-1.66, 2.35), (-.25, 2.35)),): plate('refuerzo', a, b, .09, W - .045, W + .01, M_tail, .014)
for a, b in (((.02, 3.325), (-.98, 3.285)), ((-.98, 3.285), (-1.60, 2.72)), ((-1.60, 2.72), (-1.72, 2.36))):
    plate('techo', a, b, .035, 0, W, M_tail, .004); plate('techoc', a, b, .037, -.012, .002, M_cut, .004)
plate('canto', (-1.72, 2.36), (-1.66, 2.36), .09, 0, W, M_slide, .02)
RE = HL + B([math.cos(math.radians(178)), math.sin(math.radians(178))]) * (RH + .045)
box('boca', (RE[0] - .07, -.0, RE[1] - .04), (RE[0] + .06, W, RE[1] + .035), M_slide, .02); box('bocac', (RE[0] - .07, -.014, RE[1] - .04), (RE[0] + .06, .002, RE[1] + .035), M_cut, .02)
# elevador de contenedores + estribo
plate('elev', RE + B([-.12, -.02]), RE + B([-.17, -.52]), .05, .12, W - .1, M_slide, .012)
for y in np.arange(.25, W, .3): box('peine', (RE[0] - .24, y, RE[1] - .1), (RE[0] - .1, y + .06, RE[1] + .01), M_edge, .012)
o = cyl('eje', .035, W - .15, M_chrome, .004, None, 'Y'); o.location = (RE[0] - .11, W / 2, RE[1] - .3)
box('estribo', (-1.95, .1, .47), (-1.60, .62, .50), M_dark, .008); plate('sop', (-1.62, .49), (-1.45, .72), .04, .3, .36, M_dark)
for z in (1.35, 1.55, 1.75): box('piloto', (-1.79, W - .012, z), (-1.70, W + .0, z + .13), M_red, .012)
tube('asa', [(-1.55, W - .0, 1.5), (-1.55, W - .14, 1.5), (-1.55, W - .14, 1.6), (-1.55, W - .14, 2.1), (-1.55, W - .14, 2.2), (-1.55, W, 2.2)], .016, M_amb)
# guia de la corredera en el lateral del fondo
g0, g1 = HL - U * .12 + N * .0, HL + U * 2.05
plate('guia', g0, g1, .20, W - .06, W - .004, M_dark, .006)
for s in (-1, 1): plate('guia_l', g0 + N * .115 * s, g1 + N * .115 * s, .03, W - .085, W, M_slide, .006)
for k in np.linspace(.05, 2.0, 11):
    for s in (-1, 1): q = HL + U * k + N * .165 * s; pin(q[0], W - .012, q[1], .014, .03)
# chasis y ruedas
for y in (.34, W - .5): box('larguero', (-.1, y, .93), (X1 + 1, y + .09, 1.17), M_dark, .014)
for x in np.arange(.2, X1, .7): box('travesano', (x, .1, 1.16), (x + .09, W, 1.205), M_dark, .01)
def rueda(x, y):
    R = .50; pf = [(.27, -.13), (.30, -.145), (.44, -.15), (.485, -.135), (R, -.10), (R, .10), (.485, .135), (.44, .15), (.27, .13)]
    me = D.meshes.new('neum'); bm = bmesh.new(); vs = [bm.verts.new((a, b, 0)) for a, b in pf]; es = [bm.edges.new(p) for p in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 1, 0), angle=2 * math.pi, steps=96, use_duplicate=False); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); o = add('neum', me, M_rub, .008, 2); o.location = (x, y, R)
    for i in range(60):
        a = 2 * math.pi * i / 60; k = box('taco', (-.016, -.12, -.008), (.016, -.012, .012), M_rub, .003); k.location = (x + (R) * math.cos(a), y, R + (R) * math.sin(a)); k.rotation_euler = (0, math.pi / 2 - a, .0); k2 = k.copy(); COL.objects.link(k2); k2.location.y += .13
    for r, h, yy, m in ((.285, .24, 0, M_rim), (.235, .02, -.115, M_dark), (.215, .05, -.10, M_rim), (.10, .12, -.12, M_rim), (.065, .05, -.19, M_dark)): c = cyl('ll', r, h, m, .014, None, 'Y', 64); c.location = (x, y + yy, R)
    for i in range(10):
        a = 2 * math.pi * i / 10; pin(x + .145 * math.cos(a), y - .135, R + .145 * math.sin(a), .0165, .045)
        h = cyl('agujero', .026, .012, M_dark, .004, None, 'Y', 24); h.location = (x + .188 * math.cos(a + .31), y - .126, R + .188 * math.sin(a + .31))
for x in (1.12, 2.46):
    rueda(x, .22); rueda(x, W - .2)
    gm = [B([x, .5]) + r * B([math.cos(t), math.sin(t)]) for r, rg in ((.60, np.linspace(.25, math.pi - .25, 30)), (.575, np.linspace(math.pi - .25, .25, 30))) for t in rg]
    prof('guardabarros', gm, .03, .46, M_dark, .006)
for z in (.62, .82): box('antiempotre', (3.2, .02, z), (X1 + .8, .07, z + .10), M_rim, .014)
c = cyl('calderin', .17, .9, M_rim, .04, None, 'Z'); c.rotation_euler = (0, math.pi / 2, 0); c.location = (3.95, .45, .80)
for k in range(3): tube('mang', [(-.0, W - .10 - k * .05, 3.18), (-.2, W - .12 - k * .05, 3.22), (-.5, W - .2 - k * .05, 3.0), (-.62, W - .1 - k * .04, 2.75), (-.95, W - .05, 2.62 - k * .05), (-1.3, W - .03, 2.5 - k * .05)], .017, M_hose)

# ---------- piezas moviles ----------
def emp(n): o = D.objects.new(n, None); COL.objects.link(o); return o
SL, BL, EJ = emp('SL'), emp('BL'), emp('EJ')
# corredera en coordenadas locales: origen = bisagra, sin girar
plate('cor', U * .10, U * mec.SLIDE_LEN, .05, .05, W - .1, M_slide, .01, SL)
for k in (.28, .62, .96, 1.2): plate('cor_r', U * k + N * .02, U * k + N * .10, .05, .05, W - .1, M_slide, .01, SL)
for y in (.02, W - .16): plate('cor_l', U * -.06 + N * .05, U * mec.SLIDE_LEN + N * .05, .16, y, y + .05, M_slide, .018, SL)
for k in (.02, .55, 1.1):
    q = U * k + N * .05; pin(q[0], .012, q[1], .018 if k else .05, .03, M_edge, SL)
plate('patin', U * .25 + N * .05, U * .62 + N * .05, .10, .0, .022, M_edge, .008, SL)
# pala en local: +X hacia el filo, +Z = lado que empuja
t = np.linspace(0, 1, 14); top = [(.02 + .70 * a, .055 * (1 - a) + .012 - .045 * math.sin(math.pi * a)) for a in t]; bot = [(.70 * a + .02, -.03 - .155 * math.sin(math.pi * min(1, a * .98 + .02)) ** .8 * (1 - a * .55)) for a in t[::-1]]
prof('pala', top + bot, .05, W - .1, M_blade, .010, BL)
prof('pala_c', [(.05 + (x - .05) * .97, z * .9) for x, z in top + bot], .035, .052, M_blade, .010, BL)
prof('filo', [(.655, .012), (.715, .010), (RB, -.008), (.725, -.045), (.65, -.062)], .03, W - .09, M_edge, .004, BL)
for y in np.arange(.14, W - .1, .22): pin(.69, y, .014, .014, .02, M_dark, BL).rotation_euler.x = math.pi / 2
o = cyl('buje', .072, W - .1, M_slide, .01, BL, 'Y'); o.location = (0, W / 2, 0)
o = cyl('bulon', .042, .06, M_edge, .008, BL, 'Y'); o.location = (0, .0, 0)
HA = math.radians(-110); HR = .21; ho = B([math.cos(HA), math.sin(HA)]) * HR
for y in (.10, .24, W - .4): prof('oreja', [(-.07, .03), (.10, -.02), (ho[0] + .05, ho[1] - .03), (ho[0] - .05, ho[1] - .03)], y, y + .03, M_slide, .01, BL)
# expulsor
e = mec.ejector_pts(0.0)
plate('ej1', e[0] + [.03, 0], e[1] + [.03, 0], .05, .03, W - .1, M_ej, .01, EJ); plate('ej2', e[1] + [.03, -.01], e[2] + [.03, 0], .05, .03, W - .1, M_ej, .01, EJ)
for y in (.03, .8, W - .2):
    fr_ = [((.05, FL + .07), (.62, FL + .07)), ((.60, FL + .06), (.42, ROOF - .12)), ((.05, 2.15), (.55, 2.15)), ((.07, FL + .1), (.56, 2.12))]
    for a, b in fr_: plate('ej_m', a, b, .085, y, y + .07, M_ej, .016, EJ)
    for x, z in ((.06, 2.15), (.56, 2.15), (.60, FL + .08)): pin(x, y - .004, z, .016, .02, M_edge, EJ)
for z in (1.7, 2.4, 2.8): box('ej_t', (.07 if z < 2.1 else .07 + (z - 2.15) * .35, .05, z), (.15 if z < 2.1 else .16 + (z - 2.15) * .35, W - .12, z + .07), M_ej, .012, EJ)
box('ej_p', (.04, .0, FL + .005), (.74, .14, FL + .055), M_dark, .012, EJ)
ram_e = Ram(.55, [.095, .078, .062, .046], .95); ram_s = [Ram(y, [.055, .034], .74) for y in (.17, W - .3)]; ram_b = [Ram(y, [.048, .030], .50) for y in (.32, W - .5)]
fix = HL + U * 2.02 + N * .24
box('ancla', (fix[0] - .07, .1, fix[1] - .05), (fix[0] + .09, W, fix[1] + .07), M_slide, .016); box('ancla_e', (X1 - .22, .42, FL), (X1 - .0, .68, FL + .32), M_slide, .02)

# ---------- basura ----------
C, R, nb = mec.simulate(); g = np.random.default_rng(11); n = len(R)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1); bm.verts.ensure_lookup_table()
DIR = np.array([v.co[:] for v in bm.verts]); FACES = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
def wrinkle(k):
    o = np.zeros(len(DIR)); off = Vector((k * 7.3, k * 3.1, -k * 5.7))
    for i, d in enumerate(DIR):
        v = Vector(d); w = v * 1.5 + off; q = noise.noise_vector(w) * .55
        a = 1 - abs(noise.noise(v * 2.6 + q * 2 + off)) * 2.2; b = 1 - abs(noise.noise(v * 6 + q * 4 - off)) * 2.2
        pl = math.cos(13 * math.atan2(d[1], d[0]) + 5 * q.x + k) * max(0, d[2] - .25) ** 1.2 * max(0., 1.02 - d[2]) ** .35
        o[i] = .060 * a + .028 * b + .085 * pl + .10 * noise.noise(w)
    return o - o.mean()
WR = [wrinkle(k) for k in range(6)]
bags = []
def rotm(i):
    ax = Vector(g.normal(size=3)).normalized(); return np.array((Matrix.Rotation(g.uniform(0, 1.15), 3, ax) @ Matrix.Rotation(g.uniform(0, 6.28), 3, 'Z')))
kn = D.meshes.new('nudo'); kv, kf = [], []; K = 36
for j, (r, z) in enumerate(((.30, -.10), (.16, .0), (.085, .07), (.075, .11), (.15, .19), (.27, .28), (.34, .31))):
    for i in range(K):
        a = 2 * math.pi * i / K; f_ = 1 + (.30 * math.cos(5 * a + j * .2) + .14 * math.cos(11 * a)) * min(1, j / 5 + .15); kv.append((r * f_ * math.cos(a), r * f_ * math.sin(a), z + (.08 * math.cos(4 * a + 1) if j > 4 else 0)))
    if j: kf += [((j - 1) * K + i, (j - 1) * K + (i + 1) % K, j * K + (i + 1) % K, j * K + i) for i in range(K)]
kn.from_pydata(kv, [], kf); [setattr(p, 'use_smooth', True) for p in kn.polygons]
for i in range(n):
    carton = g.random() < .09; me = D.meshes.new(f'bolsa{i}'); me.from_pydata(DIR.tolist(), [], FACES)
    at = me.attributes.new('dir', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', (DIR + i * 3.7).astype('f').ravel())
    m = M_card if carton else BM[g.choice(5, p=[.46, .26, .15, .08, .05])]; o = add(f'bolsa{i}', me, m); Q = rotm(i); d = DIR
    if carton:
        h = g.uniform(.6, .95, 3); base = (1 / (((np.abs(d) / h) ** 9).sum(1) ** (1 / 9))) * .85; w = WR[i % 6] * .12
    else:
        sq = 1 + g.uniform(-.1, .12, 3); base = np.linalg.norm(d * sq, axis=1) * 1.10 * (1 + .10 * np.maximum(0, d[:, 2]) ** 6); w = WR[i % 6]
    k = None
    if not carton:
        k2 = kn.copy(); k2.materials.append(m); k = D.objects.new('nudo', k2); COL.objects.link(k); s_ = k.modifiers.new('s', 'SUBSURF'); s_.levels = s_.render_levels = 1
    bags.append((o, d @ Q.T, base, w, k, Q))
def bolsas(f, P):
    c = C[f]; sg = mec.segs(P)
    for i, (o, dw, base, w, k, Q) in enumerate(bags):
        ci = c[i]; r0 = R[i] * base; inv = np.zeros(len(dw)); pw = 10.
        v = c - ci; dist = np.linalg.norm(v, axis=1); near = np.where((dist < (R[i] + R) * 1.3) & (dist > 1e-6))[0]
        pl = [(v[j] / dist[j], max(.05, (dist[j] ** 2 + R[i] ** 2 - R[j] ** 2) / (2 * dist[j]))) for j in near]
        xz = ci[[0, 2]][None]
        st = [(LIP, B([4.6, FL]), .0), (T, LIP, .0)]
        for a, b, th in sg + st:
            q = mec.closest(xz, B(a), B(b))[0]; e_ = q - xz[0]; L = np.linalg.norm(e_)
            if 1e-4 < L < R[i] * 1.8: pl.append((B([e_[0] / L, 0, e_[1] / L]), max(.04, L - th - .006)))
        pl += [(B([0, -1, 0]), max(.05, ci[1] - .015)), (B([0, 1, 0]), max(.05, W - .1 - ci[1])), (B([0, 0, 1]), max(.05, ROOF - ci[2]))]
        for nn, t_ in pl:
            inv += np.maximum(0, dw @ nn / t_) ** pw
        r = (r0 ** -pw + inv) ** (-1 / pw); free = np.clip(r / r0, .25, 1)
        p = ci + dw * (r * (1 + w * (.55 + .45 * free)) - .003)[:, None]
        q = p[:, [0, 2]]; vv = q - HL; L = np.linalg.norm(vv, axis=1); m = (L > RH - .006) & (vv @ U < 0) & (q[:, 0] < 0) & (q[:, 1] < HL[1] + .1)
        q = np.where(m[:, None], HL + vv / L[:, None] * (RH - .006), q)
        sd = (q - LIP) @ N; al = (q - LIP) @ U; m = (al < 0) & (al > -.5) & (sd < .006) & (sd > -.3); q = q + np.where(m, .006 - sd, 0)[:, None] * N
        m = (q[:, 0] >= 0); q[m, 1] = np.maximum(q[m, 1], FL + .004)
        p[:, 0], p[:, 2] = q[:, 0], q[:, 1]
        o.data.vertices.foreach_set('co', p.astype('f').ravel()); o.data.update()
        if k:
            z = Q @ B([0, 0, 1.]); ip = int(np.argmax(dw @ z)); ok = free[ip] > .93 and ci[1] + z[1] * R[i] > .1
            k.hide_render = not ok
            k.location = p[ip] - z * .012; k.rotation_euler = Vector(z).to_track_quat('Z', 'Y').to_euler(); k.scale = (R[i] * .62,) * 3

def colocar(f):
    P = pose(f); H, th = P['H'], P['th']
    SL.location = (H[0], 0, H[1]); BL.location = (H[0], 0, H[1]); BL.rotation_euler = (0, -th, 0); EJ.location = (P['xe'], 0, 0)
    horn = H + HR * B([math.cos(th + HA), math.sin(th + HA)])
    for r in ram_s: r.set(fix, H + U * .30 + N * .19)
    for r in ram_b: r.set(H + U * 1.12 + N * .17, horn)
    ram_e.set((P['xe'] + .36, 2.52), (X1 - .13, FL + .26)); bolsas(f, P)
    k = f / (mec.TOTAL - 1); k = k * k * (3 - 2 * k); cam.location = (-.15 + .55 * k, -7.3 + .5 * k, 2.55 - .1 * k)
    cam.rotation_euler = (Vector((.28 + .12 * k, 1.0, 1.80)) - cam.location).to_track_quat('-Z', 'Y').to_euler()

# ---------- luz, camara, render ----------
box('suelo', (-30, -12, -.05), (30, 30, 0), M_floor, 0)
W_ = D.worlds.new('w'); S.world = W_; W_.use_nodes = True; W_.node_tree.nodes['Background'].inputs[0].default_value = (.022, .030, .042, 1); W_.node_tree.nodes['Background'].inputs[1].default_value = .8
def area(loc, tgt, sx, sy, e, col):
    l = D.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y, l.energy, l.color = sx, sy, e, col; o = D.objects.new('a', l); COL.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
area((-3.2, -5.2, 5.2), (0, .6, 1.6), 3.0, 2.0, 520, (1, .94, .86)); area((4.6, -4.5, 3.2), (1.2, .8, 1.7), .8, 3.0, 170, (.72, .85, 1)); area((.5, -6, .5), (.5, .5, 1.0), 5, .5, 60, (.8, .88, 1))
area((-3.6, 3.5, 3.6), (-1, 1, 1.6), 1, 3, 260, (.65, .82, 1)); area((2.3, 1.1, ROOF - .03), (2.3, 1.1, 0), 4.0, .25, 46, (1, .86, .68)); area((-.75, 1.1, 3.1), (-.9, 1.1, .6), .7, 1.6, 42, (1, .90, .76))
area((1, 9, 4.5), (1, 14, 2.5), 9, 2, 420, (.30, .48, .72)); box('telon', (-30, 15, 0), (30, 15.1, 16), M_floor, 0)
cd = D.cameras.new('c'); cam = D.objects.new('c', cd); COL.objects.link(cam); S.camera = cam; cd.lens = 50; cd.dof.use_dof = True; cd.dof.focus_distance = 7.5; cd.dof.aperture_fstop = 5.6
S.render.engine = 'CYCLES'; c = S.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.seed = 7; c.max_bounces = 7; c.transmission_bounces = 2; c.sample_clamp_indirect = 4; c.use_light_tree = True
S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = RES; S.render.image_settings.file_format = 'PNG'
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = float(E('EXPO', '0.35'))
print('LISTO objetos', len(D.objects), 'bolsas', n, flush=True)
for f in FR:
    t0 = time.time(); colocar(f); S.render.filepath = f'{OUT}/f_{f:04d}.png'; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
