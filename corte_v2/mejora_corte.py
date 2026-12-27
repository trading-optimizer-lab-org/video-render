# Mejora del plano de corte lateral. Se aplica sobre la escena ya montada y se puede repetir.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, noise

D = bpy.data; S = bpy.context.scene
RAIZ = D.objects['body'].parent

# --- limpieza de la pasada anterior
C = D.collections.get('MEJORA') or D.collections.new('MEJORA')
if C.name not in S.collection.children:
    S.collection.children.link(C)
for o in list(C.objects):
    D.objects.remove(o)
for o in D.objects:
    for m in [m for m in getattr(o, 'modifiers', []) if m.name.startswith('mej')]:
        o.modifiers.remove(m)


# --- materiales con variacion, suciedad en huecos, barro bajo y aranazos
def material(nombre, color=None, rugoso=.45, metal=0.0, barro=0.0, rayas=.0, grano=.04, escala=18, sucio=.55, ondas=0.0):
    M = D.materials.get(nombre)
    if not M:
        return
    if 'base' not in M:
        p = M.node_tree.nodes.get('Principled BSDF')
        M['base'] = list(p.inputs['Base Color'].default_value)[:3]
    c = Vector(color or M['base'])
    t = M.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new
    out = N('ShaderNodeOutputMaterial'); b = N('ShaderNodeBsdfPrincipled'); L(b.outputs[0], out.inputs[0])
    co = N('ShaderNodeTexCoord').outputs['Object']

    def ruido(esc, det=6.0, estira=(1, 1, 1)):
        mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = estira; L(co, mp.inputs[0])
        n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = esc; n.inputs['Detail'].default_value = det
        L(mp.outputs[0], n.inputs['Vector'])
        return n.outputs[0]

    def rango(v, a, z, x=0.0, y=1.0):
        r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = a; r.inputs['From Max'].default_value = z
        r.inputs['To Min'].default_value = x; r.inputs['To Max'].default_value = y; L(v, r.inputs['Value'])
        return r.outputs[0]

    def mezcla(f, a, z, modo='MIX'):
        m = N('ShaderNodeMixRGB'); m.blend_type = modo
        for i, v in ((0, f), (1, a), (2, z)):
            if isinstance(v, (int, float)):
                m.inputs[i].default_value = v
            elif isinstance(v, tuple):
                m.inputs[i].default_value = (*v, 1)
            else:
                L(v, m.inputs[i])
        return m.outputs[0]

    col = mezcla(rango(ruido(1.7), .35, .65), tuple(c * .82), tuple(c * 1.12))
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .22
    hueco = rango(ao.outputs['AO'], .35, .95, sucio, 0)
    col = mezcla(hueco, col, (.035, .024, .015))
    if barro:
        z = N('ShaderNodeSeparateXYZ'); L(co, z.inputs[0])
        suma = N('ShaderNodeMath'); L(z.outputs[2], suma.inputs[0]); L(rango(ruido(3.5, 9), .3, .7, -.45, .45), suma.inputs[1])
        col = mezcla(rango(suma.outputs[0], 1.05, 2.0, barro, 0), col, (.11, .078, .048))
    alto = ruido(escala, 8)
    if rayas:
        r = rango(ruido(9, 3, (.35, 6, 6)), .66, .70, 0, rayas)
        col = mezcla(r, col, tuple(c * 1.9 + Vector((.05, .05, .05))))
    L(col, b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = metal
    L(rango(ruido(4.0, 7), .3, .7, max(.05, rugoso - .14), min(1, rugoso + .2)), b.inputs['Roughness'])
    bm_ = N('ShaderNodeBump'); bm_.inputs['Strength'].default_value = min(1, grano * 8); bm_.inputs['Distance'].default_value = .012
    L(alto, bm_.inputs['Height'])
    normal = bm_.outputs[0]
    if ondas:
        w = N('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 14; L(co, w.inputs['Vector'])
        b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = ondas; b2.inputs['Distance'].default_value = .008
        L(w.outputs[0], b2.inputs['Height']); L(normal, b2.inputs['Normal']); normal = b2.outputs[0]
    L(normal, b.inputs['Normal'])


material('paint', rugoso=.34, metal=.35, barro=.45, rayas=.12)
material('paint2', rugoso=.4, metal=.35, barro=.45, rayas=.1)
material('steel', (.30, .31, .32), rugoso=.42, metal=.85, rayas=.25, sucio=.8, escala=30)
material('dsteel', (.075, .08, .09), rugoso=.45, metal=.7, barro=.3, rayas=.25)
material('chrome', rugoso=.14, metal=1, sucio=.5)
material('rust', (.17, .15, .13), rugoso=.62, metal=.55, rayas=.2, grano=.09, sucio=.85)
material('yel', (.80, .42, .015), rugoso=.42, metal=.25, barro=.5, rayas=.55, sucio=.75)
material('wht', rugoso=.38, barro=.55, rayas=.2)
material('rub', (.016, .016, .018), rugoso=.82, barro=.1, grano=.08, escala=60)
material('card', rugoso=.85, ondas=.35, grano=.06, escala=40)
material('card2', rugoso=.82, ondas=.25, grano=.06, escala=40)
material('paper', rugoso=.7, grano=.05)
material('bagk', (.014, .016, .02), rugoso=.33, grano=.022, escala=9, sucio=.3)
material('bagw', (.55, .56, .57), rugoso=.36, grano=.022, escala=9)
material('cut', (.82, .13, .008), rugoso=.35, metal=.2, sucio=.25, grano=.01)
material('asph', rugoso=.7, grano=.12, escala=70)


# --- piezas nuevas
def nuevo(nombre, me, mat=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = D.objects.new('mej_' + nombre, me); C.objects.link(o)
    o.parent = RAIZ; o.location = loc; o.rotation_euler = rot
    if mat:
        o.data.materials.clear(); o.data.materials.append(D.materials[mat])
    return o


def malla(bm, suave=False):
    me = D.meshes.new('mej'); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = suave
    return me


def bisel(o, ancho, seg=2):
    m = o.modifiers.new('mej_bisel', 'BEVEL'); m.width = ancho; m.segments = seg; m.limit_method = 'ANGLE'


def caja(tam, loc, mat, b=.012, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.transform(Matrix.Diagonal((*tam, 1)))
    o = nuevo('caja', malla(bm), mat, loc, rot); bisel(o, min(b, min(tam) * .4))
    return o


def cil(r, h, loc, mat, rot=(0, 0, 0), seg=20):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h)
    o = nuevo('cil', malla(bm), mat, loc, rot); bisel(o, min(r, h) * .18)
    return o


DE_LADO = (math.pi / 2, 0, 0)
# costillas y largueros de la pared interior
for x in (.45, 1.25, 2.05, 2.85, 3.65, 4.45, 5.25):
    caja((.13, .07, 2.18), (x, 1.085, 2.31), 'steel', .025)
    for z in (1.34, 1.9, 2.5, 3.1, 3.33):
        cil(.02, .02, (x, 1.042, z), 'chrome', DE_LADO, 8)
for z in (1.27, 3.36):
    caja((5.85, .09, .1), (3.02, 1.07, z), 'dsteel', .02)
# forro de acero: pared delantera y techo
caja((.03, 2.22, 2.22), (5.985, 0, 2.31), 'rust', .004)
for y in (-.75, 0, .75):
    caja((.06, .1, 2.2), (5.94, y, 2.31), 'steel', .02)
caja((5.95, 2.2, .025), (3.02, 0, 3.405), 'steel', .004)
for x in (.9, 2.0, 3.1, 4.2, 5.3):
    caja((.09, 2.2, .045), (x, 0, 3.375), 'dsteel', .012)
# chapas de desgaste del suelo
for i in range(7):
    caja((.8, 2.1, .022), (.45 + i * .82, 0, 1.212), 'rust' if i % 2 else 'steel', .006)
# tornilleria del borde cortado
for i in range(21):
    for z in (1.17, 3.45):
        cil(.017, .03, (.2 + i * .29, -1.236, z), 'chrome', DE_LADO, 6)
for i in range(9):
    cil(.017, .03, (6.05, -1.236, 1.35 + i * .24), 'chrome', DE_LADO, 6)
# guias del empujador
for y in (-1.06, 1.06):
    if y > 0:
        caja((5.7, .07, .09), (3.05, y, 1.27), 'chrome', .02)
# latiguillos hidraulicos
for k, (y, pts) in enumerate((
        (1.02, [(-.55, 3.3), (.2, 3.36), (1.4, 3.27), (3.0, 3.34), (4.7, 3.24), (5.9, 2.5), (5.95, 2.05)]),
        (.94, [(-.5, 3.22), (.3, 3.24), (1.9, 3.17), (3.6, 3.23), (5.0, 3.1), (5.75, 2.3), (5.95, 1.85)]))):
    cu = D.curves.new('mej_h', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .024; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.bezier_points, pts):
        p.co = (x, y, z); p.handle_left_type = p.handle_right_type = 'AUTO'
    nuevo('latiguillo', cu, 'rub')
    for x, z in pts[1:-2]:
        caja((.06, .09, .06), (x, y + .03, z), 'dsteel')
# guardabarros y faldillas
for y in (-1.02, 1.02):
    for x0, x1 in ((.32, 3.03),):
        caja((x1 - x0, .46, .04), ((x0 + x1) / 2, y, 1.085), 'dsteel', .015)
        caja((.035, .46, .5), (x0, y, .8), 'rub', .008)

# --- bolsas con pliegues y nudo
for n, me in enumerate(m for m in D.meshes if m.name.split('.')[0] == 'bag'):
    mat = me.materials[0]
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=.24)
    for v in bm.verts:
        d = v.co.normalized()
        gordo = noise.noise(d * 1.3 + Vector((n * 7, 0, 0)))
        pliegue = 1 - abs(noise.noise(d * 2.3 + Vector((0, n * 5, 0))))
        cima = max(0, d.z - .5) / .5
        estria = math.sin(math.atan2(d.y, d.x) * 7 + gordo * 3) * .07 * cima
        v.co = d * .24 * (1 + .17 * gordo - .055 * pliegue ** 5 + estria + .32 * cima ** 3)
        v.co.x *= 1.08; v.co.y *= .93; v.co.z *= .78 if d.z > -.3 else .66
    for s_ in (-1, 1):
        oreja = bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=.018, radius2=.062, depth=.11)['verts']
        bmesh.ops.transform(bm, verts=oreja, matrix=Matrix.Translation((s_ * .035, 0, .235)) @ Matrix.Rotation(s_ * .65, 4, 'Y') @ Matrix.Diagonal((1, .35, 1, 1)))
    for f in bm.faces:
        f.smooth = True
    me.clear_geometry(); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(mat)


# --- ruedas: neumatico de perfil redondo con dibujo y llanta
def torno(perfil, seg=72):
    bm = bmesh.new()
    anillos = [[bm.verts.new((r * math.cos(a), y, r * math.sin(a))) for a in (i * 2 * math.pi / seg for i in range(seg))] for r, y in perfil]
    for a, b in zip(anillos, anillos[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


goma = [(.31, -.13), (.37, -.165), (.45, -.17), (.50, -.15), (.522, -.11), (.522, -.075), (.497, -.065), (.497, -.04), (.522, -.03),
        (.522, .03), (.497, .04), (.497, .065), (.522, .075), (.522, .11), (.50, .15), (.45, .17), (.37, .165), (.31, .13)]
llanta = [(.001, -.07), (.09, -.085), (.11, -.05), (.19, -.045), (.245, -.085), (.29, -.14), (.315, -.135), (.315, .135), (.29, .14), (.245, .085), (.001, .07)]
rueda_g = malla(torno(goma), True); rueda_g.materials.append(D.materials['rub'])
rueda_l = malla(torno(llanta), True); rueda_l.materials.append(D.materials['steel'])
for o in [o for o in D.objects if o.type == 'MESH' and o.data.name.startswith('wheel') and o.parent == RAIZ]:
    o.hide_render = o.hide_viewport = True
    g = nuevo('goma', rueda_g, loc=o.location, rot=o.rotation_euler)
    ll = nuevo('llanta', rueda_l, loc=o.location, rot=o.rotation_euler)
    for x in (g, ll):
        m = x.modifiers.new('mej_borde', 'EDGE_SPLIT'); m.split_angle = math.radians(38)
    fuera = -1 if o.location.y < 0 else 1
    for i in range(10):
        a = i * math.pi / 5
        cil(.021, .05, (o.location.x + .15 * math.cos(a), o.location.y + fuera * .065, o.location.z + .15 * math.sin(a)), 'chrome', DE_LADO, 6)
    cil(.065, .07, (o.location.x, o.location.y + fuera * .09, o.location.z), 'dsteel', DE_LADO, 16)

# --- aristas redondeadas en el camion
for n in ('body', 'cab', 'cutb', 'cutt', 'tb', 'slide', 'blade', 'wall', 'tanks', 'cover'):
    o = D.objects.get(n)
    if o:
        bisel(o, .012)
for o in D.objects:
    if o.type == 'MESH' and o.data.name.split('.')[0] in ('box', 'barrel', 'rod'):
        bisel(o, .006, 1)

# --- luz: sol calido lateral, menos cielo plano y apoyo dentro de la caja
sol = D.objects['sun']
sol.rotation_euler = (math.radians(50), 0, math.radians(-32))
sol.data.energy = 3.6; sol.data.color = (1, .84, .62); sol.data.angle = math.radians(1.5)
S.world.node_tree.nodes['Background'].inputs[1].default_value = .72


def luz(nombre, loc, mira, w, tam, color):
    l = D.lights.new('mej_' + nombre, 'AREA'); l.energy = w; l.size = tam; l.color = color
    o = D.objects.new('mej_' + nombre, l); C.objects.link(o); o.parent = RAIZ; o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


luz('interior', (1.6, -2.3, 4.1), (2.8, .4, 1.9), 150, 1.8, (1, .9, .76))
luz('recorte', (-2.8, 1.8, 4.8), (1.5, -.2, 2.0), 160, 1.2, (.62, .76, 1))
luz('bajos', (2.0, -3.0, .5), (2.0, 0, .9), 14, 1.5, (.86, .9, 1))

# --- calidad de imagen
e = S.eevee
for k, v in (('use_raytracing', True), ('taa_render_samples', 48), ('use_shadows', True), ('shadow_ray_count', 2), ('shadow_step_count', 8)):
    if hasattr(e, k):
        setattr(e, k, v)
S.view_settings.exposure = .55
S.camera.data.dof.aperture_fstop = 1.6
print('MEJORA aplicada', len(C.objects), 'piezas')

# --- basura prensada: cajas dobladas, envases abollados, bolsas flojas, restos en los huecos
q = random.Random(11)
for n in ('pgreen', 'pblue', 'pred', 'ppink', 'food'):
    material(n, rugoso=.3, grano=.03, escala=30, sucio=.75, rayas=.2)
material('card', (.36, .23, .12), rugoso=.85, ondas=.18, grano=.09, escala=22, sucio=.8, rayas=.2)
material('card2', (.27, .18, .10), rugoso=.8, ondas=.12, grano=.09, escala=22, sucio=.8, rayas=.2)
material('paper', (.55, .52, .45), rugoso=.75, grano=.08, sucio=.8)
material('bagk', (.014, .016, .02), rugoso=.26, grano=.045, escala=16, sucio=.3)
material('bagw', (.46, .47, .46), rugoso=.3, grano=.05, escala=16, sucio=.75)

for i, me in enumerate(m for m in D.meshes if m.name.split('.')[0] == 'box'):
    if 'dim' not in me:
        me['dim'] = [max(v.co[k] for v in me.vertices) - min(v.co[k] for v in me.vertices) for k in range(3)]
    dim = Vector(me['dim']); mats = list(me.materials)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=9, use_grid_fill=True)
    for v in bm.verts:
        u = v.co.copy()
        v.co = Vector((u.x * dim.x, u.y * dim.y, u.z * dim.z))
        hundido = noise.noise(u * 2.7 + Vector((i * 3.1, 0, 0)))
        v.co *= 1 - .28 * max(0, hundido)
        v.co.z += abs(u.x - .15) * dim.x * .28 - dim.x * .07
        v.co += Vector((noise.noise(u * 7 + Vector((i, 0, 0))), noise.noise(u * 7 + Vector((0, i, 0))), noise.noise(u * 7 + Vector((0, 0, i))))) * .022
    me.clear_geometry(); bm.to_mesh(me); bm.free()
    me.materials.clear()
    for m in mats:
        me.materials.append(m)
    if len(mats) > 1:
        for p in me.polygons:
            p.material_index = 1 if abs(p.center.y) < dim.y * .08 else 0

for i, me in enumerate(m for m in D.meshes if m.name.split('.')[0] in ('bot', 'can', 'bag', 'ball', 'food')):
    if me.name.startswith('bag'):
        co = [v.co.copy() for v in me.vertices]
        for v, c in zip(me.vertices, co):
            d = c.normalized()
            arruga = abs(noise.noise(d * 5.5 + Vector((i * 2.3, 0, 0))))
            v.co = c * (1 - .09 * (1 - min(1, arruga * 3.5)) + .11 * noise.noise(d * 2.1 + Vector((0, i, 0))))
    else:
        if 'co0' not in me:
            me['co0'] = [k for v in me.vertices for k in v.co]
        a = me['co0']
        for j, v in enumerate(me.vertices):
            c = Vector(a[3 * j:3 * j + 3])
            v.co = c * (1 - .38 * max(0, noise.noise(c * 14 + Vector((i, 0, 0)))))
            v.co.x += c.z * .25 * noise.noise(Vector((c.z * 9, i, 0)))
    me.update()

BASURA = [o for o in D.objects if o.type == 'MESH' and o.parent == RAIZ and o.data.name.split('.')[0] in ('bag', 'box', 'bot', 'can', 'ball', 'toy', 'pizza', 'food')]
for o in BASURA:
    if 'e0' not in o:
        o['e0'] = list(o.scale)
    e0 = o['e0']; r = random.Random(o.name)
    o.scale = (e0[0] * r.uniform(.85, 1.0), e0[1] * r.uniform(1.0, 1.18), e0[2] * r.uniform(.85, 1.15))

restos = []
for k, m in enumerate(('paper', 'card', 'bagw', 'bagk', 'card2', 'paper', 'pblue', 'bagk')):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=6, y_segments=6, size=.1 + .02 * (k % 3))
    for v in bm.verts:
        v.co.z = .06 * noise.noise(v.co * 17 + Vector((k * 4, 0, 0))) + .03 * noise.noise(v.co * 40)
        v.co.x *= q.uniform(.6, 1.2)
    me = malla(bm, True); me.materials.append(D.materials[m]); restos.append(me)
visibles = [o for o in BASURA if o.location.z > 0]
for o in visibles:
    for _ in range(0):
        x = o.location.x + q.uniform(-.16, .16); y = max(-1.02, min(1.0, o.location.y + q.uniform(-.14, .2))); z = max(1.25, o.location.z + q.uniform(-.2, .14))
        r = nuevo('resto', q.choice(restos), loc=(x, y, z), rot=(q.uniform(0, 6), q.uniform(0, 6), q.uniform(0, 6)))
        e = q.uniform(.45, 1.05); r.scale = (e, e, e)
print('BASURA', len(visibles), 'objetos,', len(C.objects), 'piezas nuevas')
