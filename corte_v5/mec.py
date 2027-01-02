"""Mecanica del cargador trasero (fases del manual USIMECA ALPHA, p. 38). Solo numpy. Metros, plano XZ, Y = fondo."""
import numpy as np
TOTAL = 240
U = np.array([0.5, 0.8660254])            # direccion de la corredera
N = np.array([-0.8660254, 0.5])           # normal de la rampa, hacia la tolva
LIP = np.array([0.0, 1.30])
RB, RH = 0.75, 0.78                       # largo de pala y radio de tolva
T = LIP - 0.5 * U                         # fin del arco, inicio de la rampa
HL = T + RH * N                           # bisagra abajo = centro del arco
STROKE, SLIDE_LEN = 0.65, 1.25
TH_OPEN, TH_SHUT = np.radians(190), np.radians(330)
W = 2.3                                   # ancho interior
FL, ROOF = 1.30, 3.22

def ease(f, a, b):
    t = np.clip((f - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)

def pose(f):
    th = TH_SHUT + (TH_OPEN - TH_SHUT) * (ease(f, 10, 54) - ease(f, 96, 150))
    s = STROKE * (1 - ease(f, 54, 94) + ease(f, 150, 212))
    xe = 1.50 + 0.42 * ease(f, 146, 212)
    H = HL + s * U
    d = np.array([np.cos(th), np.sin(th)])
    return dict(th=th, s=s, xe=xe, H=H, d=d, tip=H + RB * d, top=H + SLIDE_LEN * U)

def ejector_pts(xe):
    return np.array([[xe, FL + .03], [xe, 2.15], [xe + .33, ROOF - .05]])

def segs(P):
    """Segmentos moviles (a, b, grosor)."""
    e = ejector_pts(P['xe'])
    return [(P['H'], P['tip'], .045), (P['H'], P['top'], .05), (e[0], e[1], .0), (e[1], e[2], .0)]

def closest(p, a, b):
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return a + t[:, None] * ab

def push_static(p, r):
    """p (n,2) fuera de suelo, rampa y arco, con holgura r."""
    for a, b, n in ((LIP, np.array([4.6, FL]), np.array([0., 1.])), (T, LIP, N)):
        q = closest(p, a, b); d = p - q; L = np.linalg.norm(d, axis=1) + 1e-9
        side = d @ n
        m = (L < r) | ((side < 0) & (L < .4))
        nn = np.where(side[:, None] > 0, d / L[:, None], n)
        p = np.where(m[:, None], q + nn * np.broadcast_to(r, L.shape)[:, None], p)
    v = p - HL; L = np.linalg.norm(v, axis=1) + 1e-9
    m = (L > RH - r) & (v @ U < 0) & (p[:, 0] < .0) & (p[:, 1] < HL[1] + .02)
    return np.where(m[:, None], HL + v / L[:, None] * (RH - np.broadcast_to(r, L.shape))[:, None], p)

def destinos(m):
    """Sitio final de cada bulto de la tolva en ejes de la pala (a lo largo, por delante)."""
    G = [(.27, .27), (.31, .69)] * ((m - 6) // 2) + [(.61, .16), (.61, .17), (.60, .44), (.62, .76), (.61, .16), (.61, .17)]
    return np.array(G)

def llevada(f, p0, r, G):
    """Recorrido continuo de la carga de la tolva: quieta, barrida por la pala y subida con la corredera."""
    P = pose(f); th = P['th'] if f > 90 else TH_OPEN; v = p0 - HL; rho0 = np.linalg.norm(v, axis=1); ph0 = np.arctan2(v[:, 1], v[:, 0]) % (2 * np.pi)
    u = np.clip((th - TH_OPEN) / (TH_SHUT - TH_OPEN), 0, 1); u2 = u * u * (3 - 2 * u); rf = np.linalg.norm(G, axis=1); df = np.arctan2(G[:, 1], G[:, 0])
    de = np.arcsin(np.clip((r + .06) / rho0, 0, .9)) * (1 - u2) + df * u2; w = .09
    de = np.where(df > .9, df, de)                            # los de delante los empuja la bolsa de detras
    ph = np.where(f > 90, w * np.logaddexp(ph0 / w, (th + de) / w), ph0); rho = rho0 + (rf - rho0) * np.where(rf < rho0, u2 ** .6, u2 ** 1.6)
    v = rho[:, None] * np.c_[np.cos(ph), np.sin(ph)]; c = -(v @ N); lim = RH - .8 * r; e = .015      # holgura suave con la rampa
    c2 = np.where(u > 0, -e * np.logaddexp(-c / e, -lim / e), c); v = v - (c2 - c)[:, None] * N
    return HL + v + (P['s'] * U if f > 94 else 0)

def simulate(seed=5):
    """K: 0 bolsa, 1 caja, 2 botella."""
    g = np.random.default_rng(seed); P, R, K = [], [], []
    def pon(x, y, z, r, k): P.append([x, y, z]); R.append(r); K.append(k)
    for z in np.arange(1.52, 2.95, .40):              # carga ya dentro
        for x in np.arange(.15, 1.45, .42):
            for y in np.arange(.24, W - .1, .43):
                k = int(g.random() < .17); pon(x + g.uniform(-.07, .07) + max(0, z - 2.2) * .25, y + g.uniform(-.06, .06), z, g.uniform(.17, .22) if k else g.uniform(.17, .285), k)
    for _ in range(34): pon(g.uniform(.35, 1.3), g.choice([.14, .5, .9, 1.4]), g.uniform(1.5, 2.8), g.uniform(.095, .135), int(g.choice([0, 1, 2], p=[.3, .3, .4])))
    nb = len(P)
    for j, y in enumerate(np.arange(.25, W - .1, .44)):   # carga en la tolva
        for i, x in enumerate((-1.22, -.72)): pon(x + g.uniform(-.04, .04), y + g.uniform(-.04, .04), .85, g.uniform(.19, .24), int((i + j) % 4 == 3))
    for x, y, k in ((-.97, .15, 1), (-.95, .62, 2), (-1.3, .92, 0), (-.6, .55, 2), (-1.0, 1.1, 1), (-.9, 1.6, 2)): pon(x, y, 1.08, .115, k)
    P, R, K = np.array(P), np.array(R), np.array(K); n = len(P)
    iu, ju = np.triu_indices(n, 1)
    out = np.zeros((TOTAL, n, 3))
    def step(pz, ref=None, barrido=False, fac=.86, kin=None):
        ini = P.copy()
        P[:, 2] -= .006
        for _ in range(6):
            d = P[ju] - P[iu]; L = np.linalg.norm(d, axis=1) + 1e-9
            pen = fac * (R[iu] + R[ju]) - L; k = pen > 0
            c = (d[k] / L[k, None]) * (pen[k, None] * .35)
            if kin is None: np.add.at(P, iu[k], -c); np.add.at(P, ju[k], c)
            else:                                     # la carga llevada no cede, aparta a la otra
                a_, b_ = iu[k] < nb, ju[k] < nb; np.add.at(P, iu[k][a_], -c[a_] * np.where(b_[a_], 1, 1.6)[:, None]); np.add.at(P, ju[k][b_], c[b_])
            xz = P[:, [0, 2]]
            for i, (a, b, th) in enumerate(segs(pz)):
                q = closest(xz, a, b); v = xz - q; LL = np.linalg.norm(v, axis=1) + 1e-9
                rr = R * .8 + th
                if i >= 2:                                # expulsor: siempre a su izquierda
                    t = b - a; nn = np.array([-t[1], t[0]]) / np.linalg.norm(t)
                    sd = (xz - a) @ nn; inside = (xz[:, 1] >= a[1] - .3) & (xz[:, 1] <= b[1] + .3)
                    xz = xz + np.where(inside & (sd < rr), rr - sd, 0)[:, None] * nn
                elif i == 0 and barrido:                  # la pala solo empuja por su cara de carga
                    t = (b - a) / RB; nn = np.array([-t[1], t[0]]); sd = (xz - a) @ nn; al = (xz - a) @ t
                    k_ = (al > -.02) & (al < RB + .14) & (sd < rr) & (sd > -.45)
                    xz = xz + np.where(k_, rr - sd, 0)[:, None] * nn
                else:
                    xz = np.where((LL < rr)[:, None], q + v / LL[:, None] * rr[:, None], xz)
            xz = push_static(xz, R * .8)
            xz[:, 1] = np.minimum(xz[:, 1], ROOF - R * .8)
            P[:, 0], P[:, 2] = xz[:, 0], xz[:, 1]
            P[:, 1] = np.clip(P[:, 1], R * .92, W - R * .8)
            if ref is not None:                       # carga ya prensada: no se desmorona
                P[:nb, 0] = np.maximum(P[:nb, 0], ref[:nb, 0] - .05); P[:nb, 2] = np.maximum(P[:nb, 2], ref[:nb, 2] - .04)
            if kin is not None: P[nb:, 0], P[nb:, 2], P[nb:, 1] = kin[:, 0], kin[:, 1], y0
        if kin is not None: mv = P[:nb] - ini[:nb]; L = np.linalg.norm(mv, axis=1)[:, None] + 1e-9; P[:nb] = ini[:nb] + mv * np.minimum(1, .012 / L)
    for _ in range(110): step(pose(0), None, True)
    ref = P.copy(); y0 = P[nb:, 1].copy(); p0 = P[nb:][:, [0, 2]].copy(); G = destinos(n - nb)
    for f in range(TOTAL):
        for k in range(4):
            a, b = pose(f - 1 + k / 4), pose(f - 1 + (k + 1) / 4); dx = b['xe'] - a['xe']        # la presion arrastra la carga con el expulsor
            m = dx * np.clip((P[:, 0] + .45) / (a['xe'] - .2 + .45), 0, 1) * (P[:, 2] > FL); pr = .32 * (ease(f - 1 + (k + 1) / 4, 110, 158) - ease(f - 1 + k / 4, 110, 158)) * np.clip((a['xe'] - .25 - P[:, 0]) / 1.5, 0, 1) * (P[:, 2] > FL)   # prensado contra el expulsor
            pr[nb:] = 0; m += pr; P[:, 0] += m; ref[:, 0] += m
            step(b, ref, f > 100 or f < 14, .86 - .20 * ease(f, 104, 160) + .03 * ease(f, 200, 232), llevada(f - 1 + (k + 1) / 4, p0, R[nb:], G))
        out[f] = P
    sm = out.copy()                                   # suavizado temporal corto
    for f in range(TOTAL): sm[f] = out[max(0, f - 2):f + 3].mean(0)
    return sm, R, nb, K

def icos(n):
    t = (1 + 5 ** .5) / 2
    V = [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    V = [np.array(v) / np.linalg.norm(v) for v in V]
    F = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        C = {}; G = []
        def mid(i, j):
            k = (min(i, j), max(i, j))
            if k not in C: v = V[i] + V[j]; V.append(v / np.linalg.norm(v)); C[k] = len(V) - 1
            return C[k]
        for a, b, c in F: x, y, z = mid(a, b), mid(b, c), mid(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G
    return np.array(V), np.array(F)

def ruido(p, s):
    "ruido de gradiente con tabla fija, igual en todas las maquinas"
    g = np.random.default_rng(s); G = g.normal(size=(4096, 3)); G /= np.linalg.norm(G, axis=1)[:, None]
    i = np.floor(p).astype(np.int64); f = p - i; u = f ** 3 * (f * (f * 6 - 15) + 10); o = np.zeros(len(p))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                q = i + [a, b, c]; h = ((q[:, 0] * 73856093) ^ (q[:, 1] * 19349663) ^ (q[:, 2] * 83492791)) & 4095
                w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2])
                o += w * (G[h] * (f - [a, b, c])).sum(1)
    return o * 1.5

def arrugas(d, k):
    """Bolsa: bultos suaves, pocos pliegues largos y fruncido solo cerca del nudo (+Z)."""
    w = d * 1.4 + np.array([k * 7.3, k * 3.1, -k * 5.7]); q = np.stack([ruido(w, 3 + j) for j in range(3)], 1) * .7
    sua = lambda x, e: np.sqrt(x * x + e * e)
    a = 1 - sua(ruido(d * 1.9 + q * 1.6 + k * 9.1, 7), .07) * 2.2; b = 1 - sua(ruido(d * 4.2 + q * 3 - k * 4.7, 8), .06) * 2.2
    tp = np.clip((d[:, 2] - .15) / .8, 0, 1); ph = np.arctan2(d[:, 1], d[:, 0])
    pl = (np.cos(9 * ph + 4 * q[:, 0] + k) + .5 * np.cos(17 * ph + 6 * q[:, 1])) * tp ** 1.6 * np.maximum(0, 1.01 - d[:, 2]) ** .4
    o = .050 * a + .020 * b * (.4 + tp) + .070 * pl + .15 * ruido(w, 2) + .05 * ruido(w * 2.1, 5)
    return o - o.mean()

def caja(n=22):
    """Cubo mallado: direcciones, radio, caras y material (0 carton, 1 cinta)."""
    s = np.linspace(-1, 1, n + 1); s = np.sign(s) * (1 - (1 - abs(s)) ** 1.5); V, F, M = [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            o = len(V)
            for a in s:
                for b in s: v = [0, 0, 0]; v[ax] = sg; v[(ax + 1) % 3] = a; v[(ax + 2) % 3] = b; V.append(v)
            for i in range(n):
                for j in range(n):
                    q = [o + i * (n + 1) + j, o + (i + 1) * (n + 1) + j, o + (i + 1) * (n + 1) + j + 1, o + i * (n + 1) + j + 1]; F.append(q if sg > 0 else q[::-1])
                    c = np.mean([V[k] for k in q], 0); M.append(int(abs(c[0]) < .16 and (ax == 2 or (ax == 1 and c[2] > .55))))
    V = np.array(V, float); ra = np.linalg.norm(V, axis=1)
    return V, F, M

def botella(d):
    """Radio hasta la superficie de una botella tumbada sobre su eje Z."""
    pz = np.array([-1.5, -1.47, -1.3, .55, .95, 1.25, 1.27, 1.48, 1.5]); pr = np.array([0, .42, .52, .52, .34, .19, .23, .23, 0])
    rr = np.linspace(1.6, .2, 500); o = np.full(len(d), .2); ok = np.zeros(len(d), bool); h = np.hypot(d[:, 0], d[:, 1])
    for x in rr:
        z = d[:, 2] * x; m = ~ok & (abs(z) < 1.5) & (h * x <= np.interp(z, pz, pr)); o[m] = x; ok |= m
    return o

class Formas:
    def __init__(s, Z):
        s.C, s.R, s.nb, s.K = Z['C'].astype(float), Z['R'], int(Z['nb']), Z['K']; s.Z = Z; g = np.random.default_rng(23); s.it = []
        V6, V5, A = Z['V'].astype(float), Z['V'][:10242].astype(float), Z['A'].astype(float); cv, s.cf, s.cm = caja(); bo = botella(V5)
        def rot(ax, a): ax = np.array(ax, float) / np.linalg.norm(ax); k = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3) + np.sin(a) * k + (1 - np.cos(a)) * k @ k
        for i, k in enumerate(s.K):
            peq = s.R[i] < .14
            if k == 1:
                h = g.uniform(.72, 1.0, 3); b = cv * h; ra = np.linalg.norm(b, axis=1); d = b / ra[:, None]
                w = .035 * ruido(d * 1.7 + i * 3.3, 4) - .035 * np.exp(-(cv[:, 0] / .03) ** 2) * (abs(cv[:, 2]) > .999)
                Q = rot([0, 0, 1], g.uniform(-.7, .7)) @ rot([0, 1, 0], g.uniform(-.4, .4)) @ rot([1, 0, 0], g.uniform(-.25, .25)); ra = ra * 1.02; pw = 22.
            elif k == 2:
                d = V5; ra = bo * 1.05; w = .03 * ruido(d * 3 + i, 4); Q = rot([0, 1, 0], g.uniform(-1.9, 1.9)) @ rot([1, 0, 0], g.uniform(-.5, .5)); pw = 16.
            else:
                d = V5 if peq else V6; sq = np.array([1, 1, 1]) + g.uniform(-.16, .20, 3); ra = np.linalg.norm(d * sq, axis=1) * 1.26 * (1 + .13 * np.maximum(0, d[:, 2]) ** 5)
                w = A[i % 8][:len(d)] * g.uniform(.65, 1.15); az = g.uniform(0, 6.28); ti = g.uniform(.1, 1.1)
                if s.C[0, i, 1] < .45: az = -np.pi / 2 + g.uniform(-.9, .9); ti = g.uniform(.5, 1.25)   # nudo a la vista
                Q = rot([-np.sin(az), np.cos(az), 0], ti) @ rot([0, 0, 1], g.uniform(0, 6.28)); pw = 7.
            s.it.append((d @ Q.T, ra, w, pw, Q))
    def forma(s, f, i, P, sg):
        dw, base, w, pw, Q = s.it[i]; c, R = s.C[f], s.R; ci = c[i]; r0 = R[i] * base; inv = np.zeros(len(dw))
        v = c - ci; dist = np.linalg.norm(v, axis=1); near = np.where((dist < (R[i] + R) * 1.5) & (dist > 1e-6))[0]
        pl = [(v[j] / dist[j], max(.05, (dist[j] ** 2 + R[i] ** 2 - R[j] ** 2) / (2 * dist[j]))) for j in near]; xz = ci[[0, 2]][None]
        for a, b, th in sg + [(LIP, np.array([4.6, FL]), .0), (T, LIP, .0)]:
            e_ = closest(xz, a, b)[0] - xz[0]; L = np.linalg.norm(e_)
            if 1e-4 < L < R[i] * 2.0: pl.append((np.array([e_[0] / L, 0, e_[1] / L]), max(.04, L - th - .006)))
        pl += [(np.array([0, -1., 0]), max(.05, ci[1] + .03)), (np.array([0, 1., 0]), max(.05, W - .1 - ci[1])), (np.array([0, 0, 1.]), max(.05, ROOF - ci[2]))]
        for nn, t_ in pl: inv += np.maximum(0, dw @ nn / t_) ** pw
        r = (r0 ** -pw + inv) ** (-1 / pw); free = np.clip(r / r0, .25, 1); p = ci + dw * (r * (1 + w * (.45 + .55 * free)) - .003)[:, None]
        q = p[:, [0, 2]]; vv = q - HL; L = np.linalg.norm(vv, axis=1); m = (L > RH - .006) & (vv @ U < 0) & (q[:, 0] < 0) & (q[:, 1] < HL[1] + .1)
        q = np.where(m[:, None], HL + vv / L[:, None] * (RH - .006), q)
        sd = (q - LIP) @ N; al = (q - LIP) @ U; m = (al < 0) & (al > -.5) & (sd < .006) & (sd > -.3); q = q + np.where(m, .006 - sd, 0)[:, None] * N
        m = q[:, 0] >= 0; q[m, 1] = np.maximum(q[m, 1], FL + .004)
        for (a, b, th), lo, hi in zip(sg, (-.05, -.05, -.1, -.0), (.06, .05, .0, .1)):   # la malla no cruza piezas
            t = (b - a) / np.linalg.norm(b - a); nn = np.array([-t[1], t[0]]); lado = np.sign((xz[0] - a) @ nn) or 1.; nn = nn * lado
            x = (q - a) @ t; sd = (q - a) @ nn; g_ = th + .008; m = (x > lo) & (x < np.linalg.norm(b - a) + hi) & (sd < g_) & (sd > -.22); q = q + np.where(m, g_ - sd, 0)[:, None] * nn
        p[:, 0], p[:, 2] = q[:, 0], q[:, 1]
        return p, free

def preparar():
    C, R, nb, K = simulate(); V, F = icos(6)
    np.savez_compressed('sim.npz', C=C.astype('f4'), R=R, nb=nb, K=K, V=V.astype('f4'), F=F.astype('i4'), F5=icos(5)[1].astype('i4'), A=np.array([arrugas(V, k) for k in range(8)]).astype('f4'))
    return C, R, nb

def pala_poly():
    t = np.linspace(0, 1, 14); top = [(.02 + .70 * a, .055 * (1 - a) + .012 - .045 * np.sin(np.pi * a)) for a in t]
    return np.array(top + [(.70 * a + .02, -.03 - .155 * np.sin(np.pi * min(1, a * .98 + .02)) ** .8 * (1 - a * .55)) for a in t[::-1]])

def cruces():
    """Vertices de basura dentro del perfil real de la pala: maximo por fotograma y hondura."""
    from matplotlib.path import Path
    fo = Formas(np.load('sim.npz')); pp = pala_poly(); ph = Path(pp); E = [(pp[i], pp[(i + 1) % len(pp)]) for i in range(len(pp))]; out = []
    for f in range(0, TOTAL, 6):
        P = pose(f); sg = segs(P); d = P['d']; nn = np.array([-d[1], d[0]]); hon = 0; cu = 0; qu = -1
        for i in range(len(fo.R)):
            if np.linalg.norm(fo.C[f, i, [0, 2]] - P['H'] - d * .37) > .9: continue
            p, _ = fo.forma(f, i, P, sg); p = p[(p[:, 1] > .035) & (p[:, 1] < W - .1)]; q = p[:, [0, 2]] - P['H']; l = np.c_[q @ d, q @ nn]; m = ph.contains_points(l)
            if m.any():
                h = np.min([np.linalg.norm(l[m] - closest(l[m], *e), axis=1) for e in E], 0).max()
                if h > hon: hon, qu = h, i
                cu += m.sum()
        out.append((f, int(cu), round(float(hon) * 1000), qu))
    return out

if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, time
    t = time.time(); C, R, nb = preparar(); K = np.load('sim.npz')['K']; print('bolsas', len(R), 'tolva', len(R) - nb, 'seg', round(time.time() - t, 1))
    fs = [0, 30, 60, 94, 115, 135, 150, 180, 239]; fig, ax = plt.subplots(3, 3, figsize=(15, 10))
    arc = np.linspace(np.radians(178), np.radians(330), 60)
    for a, f in zip(ax.flat, fs):
        p = pose(f); a.plot(HL[0] + RH * np.cos(arc), HL[1] + RH * np.sin(arc), 'k'); a.plot([T[0], 0, 4.6], [T[1], FL, FL], 'k')
        for s in segs(p): a.plot(*np.array(s[:2]).T, lw=4)
        for c, r, i in zip(C[f], R, range(len(R))): a.add_patch(plt.Circle((c[0], c[2]), r * .86, fc=('orange', 'red', 'blue')[K[i]] if i >= nb else ('grey', 'brown', 'cyan')[K[i]], alpha=.35, ec='k'))
        a.set(xlim=(-2, 2.6), ylim=(.3, 3.4), aspect='equal', title=f)
    plt.tight_layout(); plt.savefig('mec.png', dpi=60)
    tips = np.array([pose(f)['tip'] for f in range(TOTAL)]); dd = np.linalg.norm(tips - HL, axis=1)
    low = tips @ U < T @ U; print('holgura min pala-tolva', round(RH - dd[low & (tips[:,1] < HL[1])].max(), 3), 'pala-rampa', round(((tips - LIP) @ N)[~low].min(), 3))
    print('salto max por fotograma', np.abs(np.diff(C, axis=0)).max().round(3), 'metidas x final', C[-1, nb:, 0].round(2), 'caidas', (C[-1, :nb, 0] < -.5).sum())
    cr = cruces(); print('cruce pala (fotograma, puntos, mm, objeto):', [c for c in cr if c[1]] or 'ninguno')
