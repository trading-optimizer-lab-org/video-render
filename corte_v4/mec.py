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
    xe = 1.50 + 0.34 * ease(f, 172, 214)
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

def simulate(seed=5):
    g = np.random.default_rng(seed)
    P, R = [], []
    for z in np.arange(1.52, 2.95, .40):              # carga ya dentro
        for x in np.arange(.15, 1.45, .42):
            for y in np.arange(.22, W - .1, .43):
                P.append([x + g.uniform(-.06, .06) + max(0, z - 2.2) * .25, y + g.uniform(-.07, .07), z]); R.append(g.uniform(.20, .27))
    nb = len(P)
    for y in np.arange(.24, W - .1, .44):             # carga en la tolva
        for x in (-1.22, -.72):
            P.append([x + g.uniform(-.04, .04), y + g.uniform(-.05, .05), .85]); R.append(g.uniform(.20, .235))
    P, R = np.array(P), np.array(R); n = len(P)
    iu, ju = np.triu_indices(n, 1)
    out = np.zeros((TOTAL, n, 3))
    def step(pz, ref=None):
        P[:, 2] -= .006
        for _ in range(6):
            d = P[ju] - P[iu]; L = np.linalg.norm(d, axis=1) + 1e-9
            pen = .86 * (R[iu] + R[ju]) - L; k = pen > 0
            c = (d[k] / L[k, None]) * (pen[k, None] * .35)
            np.add.at(P, iu[k], -c); np.add.at(P, ju[k], c)
            xz = P[:, [0, 2]]
            for i, (a, b, th) in enumerate(segs(pz)):
                q = closest(xz, a, b); v = xz - q; LL = np.linalg.norm(v, axis=1) + 1e-9
                rr = R * .8 + th
                if i >= 2:                                # expulsor: siempre a su izquierda
                    t = b - a; nn = np.array([-t[1], t[0]]) / np.linalg.norm(t)
                    sd = (xz - a) @ nn; inside = (xz[:, 1] >= a[1] - .3) & (xz[:, 1] <= b[1] + .3)
                    xz = xz + np.where(inside & (sd < rr), rr - sd, 0)[:, None] * nn
                else:
                    xz = np.where((LL < rr)[:, None], q + v / LL[:, None] * rr[:, None], xz)
            xz = push_static(xz, R * .8)
            xz[:, 1] = np.minimum(xz[:, 1], ROOF - R * .8)
            P[:, 0], P[:, 2] = xz[:, 0], xz[:, 1]
            P[:, 1] = np.clip(P[:, 1], R * .72, W - R * .8)
            if ref is not None:                       # carga ya prensada: no se desmorona
                P[:nb, 0] = np.maximum(P[:nb, 0], ref[:nb, 0] - .05); P[:nb, 2] = np.maximum(P[:nb, 2], ref[:nb, 2] - .04)
    for _ in range(110): step(pose(0))
    ref = P.copy()
    for f in range(TOTAL):
        for k in range(4): step(pose(f - 1 + (k + 1) / 4), ref)
        out[f] = P
    sm = out.copy()                                   # suavizado temporal corto
    for f in range(TOTAL): sm[f] = out[max(0, f - 2):f + 3].mean(0)
    return sm, R, nb

if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, time
    t = time.time(); C, R, nb = simulate(); print('bolsas', len(R), 'tolva', len(R) - nb, 'seg', round(time.time() - t, 1))
    fs = [0, 30, 60, 94, 115, 135, 150, 180, 239]; fig, ax = plt.subplots(3, 3, figsize=(15, 10))
    arc = np.linspace(np.radians(178), np.radians(330), 60)
    for a, f in zip(ax.flat, fs):
        p = pose(f); a.plot(HL[0] + RH * np.cos(arc), HL[1] + RH * np.sin(arc), 'k'); a.plot([T[0], 0, 4.6], [T[1], FL, FL], 'k')
        for s in segs(p): a.plot(*np.array(s[:2]).T, lw=4)
        for c, r, i in zip(C[f], R, range(len(R))): a.add_patch(plt.Circle((c[0], c[2]), r * .86, fc='orange' if i >= nb else 'grey', alpha=.35, ec='k'))
        a.set(xlim=(-2, 2.6), ylim=(.3, 3.4), aspect='equal', title=f)
    plt.tight_layout(); plt.savefig('mec.png', dpi=60)
    tips = np.array([pose(f)['tip'] for f in range(TOTAL)]); dd = np.linalg.norm(tips - HL, axis=1)
    low = tips @ U < T @ U; print('holgura min pala-tolva', round(RH - dd[low & (tips[:,1] < HL[1])].max(), 3), 'pala-rampa', round(((tips - LIP) @ N)[~low].min(), 3))
    print('salto max por fotograma', np.abs(np.diff(C, axis=0)).max().round(3), 'metidas x final', C[-1, nb:, 0].round(2), 'caidas', (C[-1, :nb, 0] < -.5).sum())
