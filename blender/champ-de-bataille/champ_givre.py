"""
Champ givré après le passage d'une armée — scène Blender procédurale.

Herbe couverte de givre (vraie géométrie, système de poils), chemin à deux
ornières qui file vers l'horizon, traînées de boue piétinée en éventail avec
flaques, empreintes de bottes et de sabots, brume d'hiver.

Usage : blender -b -P champ_givre.py -- [--preview] [--no-render]
"""
import sys

import bpy  # doit précéder bmesh avec le module pip
import math
import os
import time

import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in ARGS
NO_RENDER = "--no-render" in ARGS
OUT = os.path.dirname(os.path.abspath(__file__))
F32 = np.float32
T0 = time.time()
rng = np.random.default_rng(1214)


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------------------
# Bruit
# ---------------------------------------------------------------------------
_L = {}


def vnoise(X, Y, f, seed):
    if seed not in _L:
        r = np.random.default_rng(seed)
        _L[seed] = (r.random((512, 512)).astype(F32), r.random(2) * 512, r.uniform(0, np.pi))
    G, off, a = _L[seed]
    ca, sa = math.cos(a), math.sin(a)
    x = (X * ca - Y * sa) * f + off[0]
    y = (X * sa + Y * ca) * f + off[1]
    xi = np.floor(x)
    yi = np.floor(y)
    xf = (x - xi).astype(F32)
    yf = (y - yi).astype(F32)
    xi = xi.astype(np.int64) & 511
    yi = yi.astype(np.int64) & 511
    x1 = (xi + 1) & 511
    y1 = (yi + 1) & 511
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    a0 = G[yi, xi] + (G[yi, x1] - G[yi, xi]) * u
    b0 = G[y1, xi] + (G[y1, x1] - G[y1, xi]) * u
    return ((a0 + (b0 - a0) * v) * 2 - 1).astype(F32)


def fbm(X, Y, f, octaves, seed, gain=0.5):
    out = np.zeros(X.shape, F32)
    amp = norm = 0.0
    amp = 1.0
    for o in range(octaves):
        out += amp * vnoise(X, Y, f * 2.07 ** o, seed + o * 13)
        norm += amp
        amp *= gain
    return out / norm


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return (t * t * (3 - 2 * t)).astype(F32)


# ---------------------------------------------------------------------------
# Champs analytiques : chemin, traînées de boue, flaques
# ---------------------------------------------------------------------------
def track_x(Y):
    return 0.18 * np.sin(Y * 0.045 + 0.4) + 0.05 * np.sin(Y * 0.21)


TRAILS = []
for side in (-1, 1):
    for k in range(12):
        y0 = 1.0 + 70 * rng.random() ** 2.2
        ang = math.radians(rng.uniform(5, 24)) * side
        TRAILS.append((track_x(np.array([y0]))[0] + side * rng.uniform(0.9, 2.2), y0, ang,
                       rng.uniform(8, 40), rng.uniform(0.7, 1.9), rng.integers(1000)))


def fields(X, Y):
    """Renvoie (masque boue, masque flaques, ornières, eau d'ornière) pour des points quelconques."""
    xc = track_x(Y)
    dx = X - xc
    # bande du chemin : ornières + milieu piétiné
    # deux ornières étroites, bande givrée au milieu, bords piétinés irréguliers
    ruts_m = np.maximum(np.exp(-((np.abs(dx) - 0.62) / 0.24) ** 2), 0)
    middle = sstep(0.45, 0.2, np.abs(dx)) * sstep(0.1, 0.45, fbm(X, Y, 0.5, 3, 5))
    track = np.clip(ruts_m * 1.1 + middle * 0.7, 0, 1)
    # traînées en éventail
    trail = np.zeros(X.shape, F32)
    for (x0, y0, ang, L, w, sd) in TRAILS:
        dxv, dyv = math.sin(ang), math.cos(ang)
        px, py = X - x0, Y - y0
        t = px * dxv + py * dyv
        d = np.abs(px * dyv - py * dxv)
        along = sstep(-0.5, 1.0, t) * sstep(L, L * 0.75, t)
        ww = w * (0.75 + 0.5 * fbm(X, Y, 0.25, 2, sd))
        patch = sstep(-0.3, 0.25, fbm(X, Y, 0.3, 4, sd + 7))
        trail = np.maximum(trail, sstep(1.0, 0.55, d / ww) * along * patch)
    raw = np.maximum(track, trail)
    edge = fbm(X, Y, 1.6, 4, 17) * 0.3 + fbm(X, Y, 9.0, 3, 19) * 0.2
    M = sstep(0.42, 0.52, raw + edge)
    # flaques : creux dans les zones piétinées
    P = M * sstep(0.12, 0.3, fbm(X, Y, 0.7, 3, 23) + 0.25 * trail) * sstep(0.3, 0.65, trail)
    # ornières
    rut = np.zeros(X.shape, F32)
    for s in (-0.62, 0.62):
        d = dx - s + fbm(X, Y, 1.2, 2, 29) * 0.03
        rut = np.maximum(rut, np.exp(-(d / 0.11) ** 2))
    rut_water = rut * sstep(-0.05, 0.15, fbm(X, Y, 0.6, 3, 31))
    return M, P, rut, rut_water


# ---------------------------------------------------------------------------
# Maillage en perspective (densité constante à l'écran)
# ---------------------------------------------------------------------------
NU = 700 if PREVIEW else 1500
NV = 1400 if PREVIEW else 3200
Y0, Y1 = 0.9, 320.0
v = np.linspace(0, 1, NV, dtype=np.float64)
ys = Y0 * (Y1 / Y0) ** v
u = np.linspace(-1, 1, NU, dtype=np.float64)
YY, UU = np.meshgrid(ys, u, indexing="ij")
XX = UU * (1.2 + 0.95 * YY)
X = XX.astype(F32)
Y = YY.astype(F32)
log(f"maillage {NU} x {NV} = {NU * NV / 1e6:.1f} M sommets")

log("champs")
M, P, RUT, RUTW = fields(X, Y)
Hs = fbm(X, Y, 0.02, 3, 41) * 0.6 + fbm(X, Y, 0.2, 3, 43) * 0.06 + fbm(X, Y, 1.2, 3, 45) * 0.012
xc = track_x(Y)
Hs += 0.02 * np.exp(-((X - xc) / 0.35) ** 2)                      # bombement central
var = 0.7 + 0.5 * fbm(X, Y, 0.3, 2, 47)
H_surf = Hs - 0.022 * M - 0.035 * P - 0.075 * RUT * var
churn = (1 - np.abs(fbm(X, Y, 3.5, 3, 51))) ** 3 * 0.03 + fbm(X, Y, 10.0, 3, 53) * 0.006
H = H_surf + churn * np.maximum(M, RUT)
H += (fbm(X, Y, 2.5, 3, 57) * 0.008 + np.maximum(fbm(X, Y, 0.9, 2, 59), 0) * 0.02) * (1 - M)  # touradons

# ---------------------------------------------------------------------------
# Grille de détail au premier plan : empreintes, mottes, miettes (6 mm)
# ---------------------------------------------------------------------------
DPX = 0.012 if PREVIEW else 0.006
DX0, DX1, DY0, DY1 = -8.0, 8.0, 0.8, 21.0
gx = np.arange(DX0, DX1, DPX, dtype=F32)
gy = np.arange(DY0, DY1, DPX, dtype=F32)
GX, GY = np.meshgrid(gx, gy)
log(f"grille de détail {GX.shape[1]} x {GX.shape[0]}")
GM, GP, GR, _ = fields(GX, GY)
D = (np.maximum(fbm(GX, GY, 25.0, 3, 61), 0) ** 1.5 * 0.006 + fbm(GX, GY, 70.0, 2, 63) * 0.0012) * np.maximum(GM, GR)
FLOORM = np.zeros_like(D)


def tile_noise(LX, LY, s, seed):
    return vnoise(LX, LY, s, seed)


def stamp(cx, cy, ang, kind, depth, sc, seed):
    rad = (0.2 if kind == "boot" else 0.11) * sc
    i0 = int((cx - rad - DX0) / DPX)
    j0 = int((cy - rad - DY0) / DPX)
    n = int(2 * rad / DPX) + 2
    if i0 < 0 or j0 < 0 or i0 + n >= GX.shape[1] or j0 + n >= GX.shape[0]:
        return
    sl = (slice(j0, j0 + n), slice(i0, i0 + n))
    LX = GX[sl] - cx
    LY = GY[sl] - cy
    LX = LX + tile_noise(LX, LY, 25, seed) * 0.01 * sc
    LY = LY + tile_noise(LX, LY, 25, seed + 1) * 0.01 * sc
    ca, sa = math.cos(ang), math.sin(ang)
    uu = LX * ca + LY * sa
    vv = -LX * sa + LY * ca
    if kind == "boot":
        L = 0.135 * sc
        t = np.clip(uu / L * 0.5 + 0.5, 0, 1)
        w = (0.031 + 0.018 * sstep(0.25, 0.72, t)) * sc
        r = ((np.abs(uu) / L) ** 2.6 + (np.abs(vv) / w) ** 2.6) ** (1 / 2.6)
        press = np.clip(0.65 + math.sin(seed * 12.99) * 1.4 * (t - 0.5), 0.15, 1)
    else:
        r = np.sqrt((uu / (0.066 * sc)) ** 2 + (vv / (0.06 * sc)) ** 2)
        theta = np.arctan2(vv, uu)
        shoe = sstep(0.62, 0.7, r) * (1 - sstep(0.92, 0.98, r)) * (1 - sstep(2.5, 2.8, np.abs(theta)))
        press = 1 - 0.4 * np.exp(-(((uu + 0.02 * sc) / (0.03 * sc)) ** 2 + (vv / (0.016 * sc)) ** 2)) + 0.35 * shoe
    inside = 1 - sstep(0.6, 1.05, r)
    rim_n = 0.5 + 0.9 * np.clip(tile_noise(LX, LY, 40, seed + 2) + 0.5, 0, 1.4)
    d = -depth * inside * press * (0.8 + 0.4 * tile_noise(LX, LY, 30, seed + 3))
    rim = depth * 0.33 * np.exp(-((r - 1.12) / 0.2) ** 2) * rim_n
    D[sl] = np.minimum(D[sl], D[sl] * (1 - inside * 0.6) + d) + rim * (1 - inside)
    FLOORM[sl] = np.maximum(FLOORM[sl], inside * 0.8)


log("empreintes")
n_pr = 0
attempts = 0
target = 900 if PREVIEW else 2600
while n_pr < target and attempts < target * 20:
    attempts += 1
    cx = rng.uniform(DX0 + 0.3, DX1 - 0.3)
    cy = DY0 + (DY1 - DY0) * rng.random() ** 1.6
    j = int((cy - DY0) / DPX)
    i = int((cx - DX0) / DPX)
    mm = max(GM[j, i], GR[j, i] * 0.9)
    if rng.random() > mm:
        continue
    near_track = abs(cx - float(track_x(np.array([cy]))[0])) < 1.0
    kind = "hoof" if (near_track and rng.random() < 0.6) or rng.random() < 0.2 else "boot"
    stamp(cx, cy, rng.uniform(0, 2 * math.pi) if not near_track else math.pi / 2 + rng.normal(0, 0.4) + (math.pi if rng.random() < 0.5 else 0),
          kind, rng.uniform(0.012, 0.035), rng.uniform(0.9, 1.1), n_pr * 7 + 3)
    n_pr += 1
log(f"{n_pr} empreintes")

# échantillonnage bilinéaire de la grille de détail vers les sommets
inreg = (X > DX0 + 0.1) & (X < DX1 - 0.1) & (Y > DY0 + 0.1) & (Y < DY1 - 0.1)
fx = (X[inreg] - DX0) / DPX
fy = (Y[inreg] - DY0) / DPX
i0 = np.floor(fx).astype(np.int64)
j0 = np.floor(fy).astype(np.int64)
tx = (fx - i0).astype(F32)
ty = (fy - j0).astype(F32)


def sample(A):
    a = A[j0, i0] * (1 - tx) + A[j0, i0 + 1] * tx
    b = A[j0 + 1, i0] * (1 - tx) + A[j0 + 1, i0 + 1] * tx
    return a * (1 - ty) + b * ty


fade = (sstep(DX0 + 0.1, DX0 + 1.5, X) * sstep(DX1 - 0.1, DX1 - 1.5, X) * sstep(DY1 - 0.1, DY1 - 4, Y))[inreg]
H[inreg] += sample(D) * fade
FLOOR = np.zeros_like(H)
FLOOR[inreg] = sample(FLOORM) * fade
DET = np.zeros_like(H)
DET[inreg] = sample(D) * fade
del GX, GY, GM, GP, GR, D, FLOORM

# ---------------------------------------------------------------------------
# Eau
# ---------------------------------------------------------------------------
log("eau")
level = Hs - 0.022 * M - 0.012 * P
WATER = sstep(0.0, 0.002, (level - H)) * sstep(0.15, 0.35, P)
level_r = Hs - 0.045 * var
WATER = np.maximum(WATER, sstep(0.0, 0.002, level_r - H) * sstep(0.3, 0.6, RUTW))
lvl = np.where(sstep(0.15, 0.35, P) > 0.5, level, level_r)
H = np.where((WATER > 0) & (H < lvl), lvl, H)
FROSTM = np.clip(sstep(0.002, 0.012, churn * M + DET) * 0.8 + 0.25 * (1 - M), 0, 1) * (1 - WATER)

# ---------------------------------------------------------------------------
# Construction du maillage
# ---------------------------------------------------------------------------
log("mesh")
verts = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1).astype(F32)
idx = np.arange(NU * NV).reshape(NV, NU)
quads = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
me = bpy.data.meshes.new("Champ")
me.vertices.add(len(verts))
me.vertices.foreach_set("co", verts.ravel())
nq = len(quads)
me.loops.add(nq * 4)
me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
me.polygons.add(nq)
me.polygons.foreach_set("loop_start", (np.arange(nq) * 4).astype(np.int32))
me.update(calc_edges=True)
me.polygons.foreach_set("use_smooth", np.ones(nq, bool))
for name, arr in (("mud", M), ("water", WATER), ("rut", RUT), ("frostm", FROSTM), ("floor", FLOOR), ("puddle", P)):
    at = me.attributes.new(name, "FLOAT", "POINT")
    at.data.foreach_set("value", arr.ravel().astype(F32))
ground = bpy.data.objects.new("Champ", me)
scene.collection.objects.link(ground)

# densité d'herbe : hors boue, décroît avec la distance (le sol givré prend le relais au loin)
dist = np.sqrt(X ** 2 + Y ** 2)
gw = (1 - sstep(0.1, 0.75, M + fbm(X, Y, 6.0, 3, 77) * 0.4)) * (1 - WATER) * np.clip((5.0 / np.maximum(dist, 1e-3)) ** 1.6, 0, 1)
gw *= sstep(45, 25, dist)
gl = np.clip(0.55 + 0.45 * fbm(X, Y, 1.5, 3, 71) + 0.3 * (1 - sstep(0.0, 0.3, M)) - 0.35 * sstep(0.0, 0.4, M), 0.15, 1)
for vgname, w in (("herbe_densite", gw), ("herbe_longueur", gl)):
    vg = ground.vertex_groups.new(name=vgname)
    q = np.round(w.ravel() * 63).astype(np.int32)
    flat = np.arange(q.size)
    order = np.argsort(q, kind="stable")
    qs = q[order]
    bounds = np.searchsorted(qs, np.arange(65))
    for lvl_i in range(1, 64 + 1):
        ids = order[bounds[lvl_i - 1]:bounds[lvl_i]] if lvl_i <= 64 else []
        if lvl_i - 1 == 0 or len(ids) == 0:
            continue
        vg.add(ids.tolist(), (lvl_i - 1) / 63.0, "REPLACE")
# aire pondérée pour fixer le nombre de brins
cell = np.abs(np.gradient(X, axis=1)) * np.abs(np.gradient(Y, axis=0))
w_area = float((gw * cell).sum())
log(f"aire d'herbe pondérée : {w_area:.1f} m²")
del verts, quads, idx

# ---------------------------------------------------------------------------
# Matériaux
# ---------------------------------------------------------------------------
def nn(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n


def lk(nt, a, b):
    nt.links.new(a, b)


def att(nt, name):
    return nn(nt, "ShaderNodeAttribute", attribute_name=name, attribute_type="GEOMETRY").outputs["Fac"]


def mixc(nt, f, a, b, blend="MIX"):
    m = nn(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for key, val in (("Factor_Float", f), ("A_Color", a), ("B_Color", b)):
        s = next(x for x in m.inputs if x.identifier == key)
        if isinstance(val, bpy.types.NodeSocket):
            lk(nt, val, s)
        else:
            s.default_value = val if isinstance(val, float) or len(val) == 4 else (*val, 1)
    return next(x for x in m.outputs if x.identifier == "Result_Color")


def mixf(nt, f, a, b):
    m = nn(nt, "ShaderNodeMix", data_type="FLOAT")
    for key, val in (("Factor_Float", f), ("A_Float", a), ("B_Float", b)):
        s = next(x for x in m.inputs if x.identifier == key)
        if isinstance(val, bpy.types.NodeSocket):
            lk(nt, val, s)
        else:
            s.default_value = val
    return next(x for x in m.outputs if x.identifier == "Result_Float")


def mrange(nt, val, a, b, c=0.0, d=1.0):
    m = nn(nt, "ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
    lk(nt, val, m.inputs["Value"])
    m.inputs["From Min"].default_value, m.inputs["From Max"].default_value = a, b
    m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = c, d
    return m.outputs["Result"]


def noise(nt, vec, scale, detail=6.0, rough=0.55):
    n = nn(nt, "ShaderNodeTexNoise")
    lk(nt, vec, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    return n.outputs["Fac"]


def mth(nt, op, a, b=0.0, clamp=False):
    m = nn(nt, "ShaderNodeMath", operation=op, use_clamp=clamp)
    for i, val in enumerate((a, b)):
        if isinstance(val, bpy.types.NodeSocket):
            lk(nt, val, m.inputs[i])
        else:
            m.inputs[i].default_value = val
    return m.outputs[0]


def ramp(nt, fac, stops):
    r = nn(nt, "ShaderNodeValToRGB")
    lk(nt, fac, r.inputs["Fac"])
    e = r.color_ramp.elements
    e[0].position, e[0].color = stops[0][0], (*stops[0][1], 1)
    e[1].position, e[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]:
        x = e.new(p)
        x.color = (*c, 1)
    return r.outputs["Color"]


def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nn(nt, "ShaderNodeOutputMaterial")


log("matériaux")
mat, nt, out = new_mat("Sol_Givre_Boue")
tc = nn(nt, "ShaderNodeTexCoord").outputs["Object"]
a_mud, a_wat, a_rut, a_fr, a_fl = att(nt, "mud"), att(nt, "water"), att(nt, "rut"), att(nt, "frostm"), att(nt, "floor")
n1 = noise(nt, tc, 0.8, 6, 0.6)
n2 = noise(nt, tc, 9.0, 8, 0.62)
n3 = noise(nt, tc, 60.0, 6, 0.65)
# boue argileuse brun clair (référence) avec variations
mud = ramp(nt, n1, [(0.3, (0.075, 0.055, 0.035)), (0.5, (0.13, 0.10, 0.07)), (0.72, (0.2, 0.155, 0.105))])
mud = mixc(nt, mth(nt, "MULTIPLY", mrange(nt, n3, 0.3, 0.7), 0.5), mud, (0.08, 0.055, 0.032))
wetmud = mixc(nt, 1.0, mud, (0.6, 0.55, 0.5), "MULTIPLY")
wet = mth(nt, "MAXIMUM", a_fl, mth(nt, "MULTIPLY", a_rut, 0.8))
mud = mixc(nt, mth(nt, "ADD", mth(nt, "MULTIPLY", wet, 0.8), 0.25, clamp=True), mud, wetmud)
# givre sur les mottes de boue
frost_pat = mth(nt, "MULTIPLY", a_fr, mrange(nt, n3, 0.5, 0.68))
frost_col = ramp(nt, n2, [(0.3, (0.48, 0.5, 0.53)), (0.7, (0.72, 0.74, 0.77))])
mud = mixc(nt, mth(nt, "MULTIPLY", frost_pat, 0.6), mud, frost_col)
# sol de prairie givré (visible entre les brins et au loin)
meadow = ramp(nt, n2, [(0.25, (0.05, 0.06, 0.05)), (0.55, (0.32, 0.35, 0.38)), (0.8, (0.6, 0.63, 0.68))])
meadow = mixc(nt, mrange(nt, n3, 0.2, 0.8), meadow, (0.55, 0.58, 0.62))
col = mixc(nt, a_mud, meadow, mud)
# eau : sombre, brune, réfléchissante
water_col = ramp(nt, n1, [(0.3, (0.03, 0.025, 0.018)), (0.7, (0.07, 0.055, 0.04))])
col = mixc(nt, a_wat, col, water_col)
rough = mixf(nt, a_mud, mrange(nt, n3, 0.2, 0.8, 0.75, 0.95), mixf(nt, wet, 0.6, 0.3))
rough = mixf(nt, mth(nt, "MULTIPLY", frost_pat, 0.8), rough, 0.55)
rough = mixf(nt, a_wat, rough, 0.03)
hgt = mth(nt, "ADD", mth(nt, "MULTIPLY", n3, 0.5), mth(nt, "MULTIPLY", n2, 0.5))
bmp = nn(nt, "ShaderNodeBump")
lk(nt, hgt, bmp.inputs["Height"])
lk(nt, mth(nt, "MULTIPLY", mth(nt, "SUBTRACT", 1.0, a_wat, clamp=True), 0.5), bmp.inputs["Strength"])
bmp.inputs["Distance"].default_value = 0.004
bs = nn(nt, "ShaderNodeBsdfPrincipled")
lk(nt, col, bs.inputs["Base Color"])
lk(nt, rough, bs.inputs["Roughness"])
lk(nt, bmp.outputs["Normal"], bs.inputs["Normal"])
lk(nt, bs.outputs[0], out.inputs["Surface"])
me.materials.append(mat)

# herbe givrée : racine sombre, brin couvert de cristaux blancs
gmat, gnt, gout = new_mat("Herbe_Givree")
ci = nn(gnt, "ShaderNodeHairInfo")
rnd = ci.outputs["Random"]
icpt = ci.outputs["Intercept"]
base = ramp(gnt, rnd, [(0.0, (0.02, 0.028, 0.02)), (0.5, (0.04, 0.05, 0.03)), (1.0, (0.07, 0.065, 0.035))])
frost = ramp(gnt, rnd, [(0.0, (0.62, 0.65, 0.69)), (1.0, (0.80, 0.82, 0.85))])
cover = mrange(gnt, mth(gnt, "ADD", icpt, mth(gnt, "MULTIPLY", rnd, 0.4)), 0.35, 0.8)
gcol = mixc(gnt, cover, base, frost)
gbs = nn(gnt, "ShaderNodeBsdfPrincipled")
lk(gnt, gcol, gbs.inputs["Base Color"])
lk(gnt, mixf(gnt, cover, 0.6, 0.42), gbs.inputs["Roughness"])
gbs.inputs["Subsurface Weight"].default_value = 0.0
lk(gnt, gbs.outputs[0], gout.inputs["Surface"])
me.materials.append(gmat)

# ---------------------------------------------------------------------------
# Herbe : système de poils
# ---------------------------------------------------------------------------
log("herbe")
pm = ground.modifiers.new("Herbe", "PARTICLE_SYSTEM")
ps = pm.particle_system
st = ps.settings
st.type = "HAIR"
st.use_advanced_hair = True
CHILDREN = 6 if PREVIEW else 14
DENSITY = 3500 if PREVIEW else 9000           # brins par m² au premier plan
st.count = int(min(2_500_000, DENSITY / (CHILDREN + 1) * w_area))
log(f"{st.count} brins parents x {CHILDREN} enfants")
st.hair_length = 0.085
st.emit_from = "FACE"
st.use_emit_random = True
st.distribution = "RAND"
st.normal_factor = 0.055      # en mode avancé, la longueur vient de la vitesse d'émission
st.factor_random = 0.03
st.use_rotations = True
st.rotation_factor_random = 0.3
st.child_type = "INTERPOLATED"
st.child_percent = 1
st.rendered_child_count = CHILDREN
st.child_radius = 0.6
st.child_length = 1.0
st.child_length_threshold = 0.4
st.clump_factor = -0.1
st.roughness_1 = 0.006
st.roughness_1_size = 0.5
st.roughness_endpoint = 0.02
st.roughness_end_shape = 1.0
st.roughness_2 = 0.01
st.roughness_2_size = 1.0
st.roughness_2_threshold = 0.3
st.kink = "NO"
st.root_radius = 1.0
st.tip_radius = 0.0
st.radius_scale = 0.0011
st.use_close_tip = True
st.render_step = 3
st.display_step = 2
st.material_slot = "Herbe_Givree"
ps.vertex_group_density = "herbe_densite"
ps.vertex_group_length = "herbe_longueur"
ps.seed = 7

# ---------------------------------------------------------------------------
# Lumière, brume, caméra
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Ciel_Hiver")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True
wn = world.node_tree
wn.nodes.clear()
wo = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
gtc = wn.nodes.new("ShaderNodeTexCoord")
gs = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(gtc.outputs["Generated"], gs.inputs[0])
wr = wn.nodes.new("ShaderNodeValToRGB")
wn.links.new(gs.outputs["Z"], wr.inputs["Fac"])
wr.color_ramp.elements[0].position = 0.45
wr.color_ramp.elements[0].color = (0.36, 0.38, 0.40, 1)
wr.color_ramp.elements[1].position = 0.8
wr.color_ramp.elements[1].color = (0.62, 0.67, 0.74, 1)
wn.links.new(wr.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.7
wn.links.new(bg.outputs[0], wo.inputs["Surface"])

fog, fnt, fout = new_mat("Brume")
fv = nn(fnt, "ShaderNodeVolumePrincipled")
fv.inputs["Color"].default_value = (0.78, 0.81, 0.86, 1)
fv.inputs["Density"].default_value = 0.007
lk(fnt, fv.outputs[0], fout.inputs["Volume"])
bm_ = __import__("bmesh").new()
import bmesh  # noqa: E402
from mathutils import Matrix  # noqa: E402
bmesh.ops.create_cube(bm_, size=1.0, matrix=Matrix.Translation((0, 150, 8)) @ Matrix.Diagonal((640, 340, 20, 1)))
fme = bpy.data.meshes.new("Brume")
bm_.to_mesh(fme)
bm_.free()
fme.materials.append(fog)
fob = bpy.data.objects.new("Brume", fme)
scene.collection.objects.link(fob)
fob.visible_shadow = False

cd = bpy.data.cameras.new("Camera")
cd.lens = 24
cd.clip_start = 0.02
cd.clip_end = 1000
cam = bpy.data.objects.new("Camera", cd)
scene.collection.objects.link(cam)
cam_z = float(H[np.argmin(np.abs(Y[:, 0] - 1.0)), NU // 2]) if False else 0.0
cam.location = (0.0, 0.0, 1.0)
tgt = Vector((0.0, 3.8, 0.0))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

scene.render.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
cy.samples = 24 if PREVIEW else 160
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.015
cy.max_bounces = 6
cy.volume_bounces = 0
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
scene.view_settings.view_transform = "AgX"
scene.render.resolution_x = 2000
scene.render.resolution_y = 1060
scene.render.resolution_percentage = 40 if PREVIEW else 100
scene.render.image_settings.file_format = "PNG"

if not PREVIEW:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "champ_givre.blend"), compress=True)
    log("blend sauvegardé")
if not NO_RENDER:
    scene.render.filepath = os.path.join(OUT, "rendu_champ_givre" + ("_preview" if PREVIEW else "") + ".png")
    log("rendu")
    bpy.ops.render.render(write_still=True)
log("terminé")
