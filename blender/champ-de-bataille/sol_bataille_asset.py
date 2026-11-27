"""
Sol de champ de bataille médiéval — boue piétinée et neige fondante.
Asset de surface façon « scan » (type Megascans), 100 % procédural.

Produit une dalle de 3 x 3 m, raccordable sans couture (tileable), en cartes
4096 x 4096 (0,73 mm par pixel) :

    maps/Sol_Bataille_4K_Albedo.jpg      couleur (sRGB)
    maps/Sol_Bataille_4K_Height.png      hauteur 16 bits (voir README pour l'échelle)
    maps/Sol_Bataille_4K_Normal.png      normal map OpenGL (+Y)
    maps/Sol_Bataille_4K_Roughness.jpg
    maps/Sol_Bataille_4K_AO.jpg
    maps/Sol_Bataille_4K_Mask.png        R = neige, G = eau, B = glace

puis une scène Blender (Cycles, displacement réelle + subdivision adaptative)
et des rendus de prévisualisation.

Usage :  blender -b -P sol_bataille_asset.py -- [--res 4096] [--maps-only] [--no-render] [--preview]
"""
import sys

import bpy  # doit précéder bmesh avec le module pip
import json
import math
import os
import time

import numpy as np

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]


def arg(name, default):
    return type(default)(ARGS[ARGS.index(name) + 1]) if name in ARGS else default


RES = arg("--res", 4096)
PREVIEW = "--preview" in ARGS
MAPS_ONLY = "--maps-only" in ARGS
NO_RENDER = "--no-render" in ARGS
SIZE = 3.0                      # mètres
PX = SIZE / RES                 # taille d'un pixel en mètres
OUT = os.path.dirname(os.path.abspath(__file__))
MAPS = os.path.join(OUT, "maps")
os.makedirs(MAPS, exist_ok=True)
F32 = np.float32
T0 = time.time()
rng = np.random.default_rng(1356)


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


# ---------------------------------------------------------------------------
# Outils : bruit périodique, flou périodique, interpolation
# ---------------------------------------------------------------------------
def fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def perlin(U, V, n, seed):
    """Bruit de gradient périodique : n cellules par dalle (U, V en unités de dalle)."""
    r = np.random.default_rng(seed)
    ang = (r.random((n, n)) * 2 * np.pi).astype(F32)
    gx, gy = np.cos(ang), np.sin(ang)
    x = U * n
    y = V * n
    xi = np.floor(x)
    yi = np.floor(y)
    xf = (x - xi).astype(F32)
    yf = (y - yi).astype(F32)
    xi = xi.astype(np.int64) % n
    yi = yi.astype(np.int64) % n
    xj = (xi + 1) % n
    yj = (yi + 1) % n
    u = fade(xf)
    v = fade(yf)
    n00 = gx[yi, xi] * xf + gy[yi, xi] * yf
    n10 = gx[yi, xj] * (xf - 1) + gy[yi, xj] * yf
    a = n00 + (n10 - n00) * u
    del n00, n10
    n01 = gx[yj, xi] * xf + gy[yj, xi] * (yf - 1)
    n11 = gx[yj, xj] * (xf - 1) + gy[yj, xj] * (yf - 1)
    b = n01 + (n11 - n01) * u
    return ((a + (b - a) * v) * 1.414).astype(F32)


_grids = {}


def grid(res):
    if res not in _grids:
        c = (np.arange(res, dtype=F32) + 0.5) / res
        _grids[res] = np.meshgrid(c, c)
    return _grids[res]


def upsample(A, res):
    """Interpolation bilinéaire périodique vers res x res."""
    r0 = A.shape[0]
    if r0 == res:
        return A
    c = (np.arange(res, dtype=F32) + 0.5) / res * r0 - 0.5
    i0 = np.floor(c).astype(np.int64)
    t = (c - i0).astype(F32)
    i0 %= r0
    i1 = (i0 + 1) % r0
    rows = A[i0, :] * (1 - t)[:, None] + A[i1, :] * t[:, None]
    return rows[:, i0] * (1 - t)[None, :] + rows[:, i1] * t[None, :]


def fbm(n, octaves, seed, gain=0.5, lac=2, res=None, warp=None):
    """fBm périodique. Les basses fréquences sont évaluées en basse résolution puis interpolées."""
    res = res or RES
    out = np.zeros((res, res), F32)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        f = int(n * lac ** o)
        if warp is None:
            rr = int(min(res, max(256, 2 ** math.ceil(math.log2(f * 12)))))
            U, V = grid(rr)
            out += amp * upsample(perlin(U, V, f, seed + o * 31), res)
        else:
            U, V = grid(res)
            out += amp * perlin(U + warp[0], V + warp[1], f, seed + o * 31)
        norm += amp
        amp *= gain
    return out / norm


_kf = {}


def blur(A, sigma_m):
    """Flou gaussien périodique (FFT), sigma en mètres."""
    res = A.shape[0]
    s = sigma_m / (SIZE / res)
    key = (res, round(s, 4))
    if key not in _kf:
        fy = np.fft.fftfreq(res)[:, None]
        fx = np.fft.rfftfreq(res)[None, :]
        _kf[key] = np.exp(-2 * np.pi ** 2 * s * s * (fx * fx + fy * fy)).astype(np.complex64)
    return np.fft.irfft2(np.fft.rfft2(A) * _kf[key], s=A.shape).astype(F32)


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return (t * t * (3 - 2 * t)).astype(F32)


def lerp(a, b, t):
    return a + (b - a) * t


def win(cx, cy, rad):
    """Fenêtre périodique autour de (cx, cy) en mètres : index lignes/colonnes + coordonnées locales."""
    i0 = int(math.floor((cx - rad) / PX))
    j0 = int(math.floor((cy - rad) / PX))
    n = int(math.ceil(2 * rad / PX)) + 2
    ii = np.arange(i0, i0 + n)
    jj = np.arange(j0, j0 + n)
    lx = ((ii + 0.5) * PX - cx).astype(F32)
    ly = ((jj + 0.5) * PX - cy).astype(F32)
    LX, LY = np.meshgrid(lx, ly)
    return np.ix_(jj % RES, ii % RES), LX, LY


# petite tuile de bruit réutilisée pour la texture interne des petits objets
NT = fbm(8, 5, 7, res=512)


def ntile(LX, LY, scale, off=0.0):
    i = ((LX * scale + off) * 512).astype(np.int64) % 512
    j = ((LY * scale + off * 1.7) * 512).astype(np.int64) % 512
    return NT[j, i]


# ---------------------------------------------------------------------------
# 1. Boue de base
# ---------------------------------------------------------------------------
log(f"résolution {RES}² — {PX * 1000:.2f} mm/px")
U, V = grid(RES)
wx = fbm(2, 3, 11, res=512) * 0.06
wy = fbm(2, 3, 13, res=512) * 0.06
WX, WY = upsample(wx, RES), upsample(wy, RES)

log("boue : relief")
H = fbm(1, 4, 21) * 0.030                                     # ondulation générale
churn_n = fbm(5, 5, 41, gain=0.55, warp=(WX, WY))
H += (1 - np.abs(churn_n)) ** 3 * 0.020                       # bourrelets de boue retournée
H += fbm(18, 4, 51, gain=0.5, warp=(WX * 0.5, WY * 0.5)) * 0.006  # mottes
crumb = fbm(60, 3, 61)
H += np.maximum(crumb, 0) ** 1.5 * 0.007                      # miettes de terre
H += fbm(220, 3, 71) * 0.0009                                 # grain
H += fbm(700, 2, 81) * 0.00018                                # micro-grain
del churn_n

# traînées de glissement (boue étalée par les pas)
smear = fbm(3, 3, 91, res=1024)
smear_dir = upsample(smear, RES)
streak = perlin(U * 1.0 + smear_dir * 0.02, V * 25.0 + smear_dir * 0.4, 40, 95)
H += streak * 0.0012 * sstep(0.0, 0.5, upsample(fbm(2, 2, 97, res=256), RES))
del streak

log("boue : couleur")
c_noise = fbm(3, 5, 101, warp=(WX, WY))
c_noise2 = fbm(25, 4, 111)
c_fine = fbm(150, 3, 121)
peat = np.array([0.030, 0.019, 0.010], F32)
loam = np.array([0.070, 0.045, 0.025], F32)
clay = np.array([0.145, 0.105, 0.066], F32)
ochre = np.array([0.16, 0.10, 0.045], F32)
t1 = sstep(-0.35, 0.45, c_noise)[..., None]
ALB = lerp(peat, loam, t1)
ALB = lerp(ALB, clay, (sstep(0.2, 0.7, c_noise2) * 0.55)[..., None])
ALB = lerp(ALB, ochre, (sstep(0.55, 0.85, upsample(fbm(6, 3, 131, res=1024), RES)) * 0.35)[..., None])
ALB *= (0.88 + 0.24 * (c_fine * 0.5 + 0.5))[..., None]
del c_noise, c_noise2, t1

ROUGH = np.full((RES, RES), 0.86, F32)
IDMASK = np.zeros((RES, RES), np.uint8)   # 0 boue, 1 caillou, 2 végétal

# ---------------------------------------------------------------------------
# 2. Anciennes empreintes (avant la neige), adoucies
# ---------------------------------------------------------------------------
FLOOR = np.zeros((RES, RES), F32)   # fond lisse et luisant des empreintes fraîches


def boot_profile(LX, LY, ang, scale, depth, crease=True, seed=0):
    ca, sa = math.cos(ang), math.sin(ang)
    # déformation : la boue glisse, le pied roule — aucune empreinte n'est un tampon parfait
    LX = LX + ntile(LX, LY, 4, seed * 0.71) * 0.014 * scale
    LY = LY + ntile(LX, LY, 4, seed * 0.71 + 3.3) * 0.014 * scale
    u = LX * ca + LY * sa
    v = -LX * sa + LY * ca
    L = 0.135 * scale
    t = np.clip(u / L * 0.5 + 0.5, 0, 1)            # 0 talon -> 1 pointe
    w = (0.031 + 0.019 * sstep(0.25, 0.72, t) - 0.006 * sstep(0.86, 1.0, t)) * scale
    w = w - 0.005 * scale * np.exp(-((t - 0.45) / 0.1) ** 2) * (v > 0)  # cambrure côté intérieur
    r = ((np.abs(u) / L) ** 2.6 + (np.abs(v) / w) ** 2.6) ** (1 / 2.6)
    inside = 1 - sstep(0.6, 1.05, r)
    prof = 0.75 + 0.25 * np.exp(-((t - 0.12) / 0.12) ** 2) + 0.3 * np.exp(-((t - 0.7) / 0.1) ** 2)
    prof -= 0.25 * np.exp(-((t - 0.45) / 0.12) ** 2)
    tilt = math.sin(seed * 12.9898) * 1.6          # appui sur le talon ou sur la pointe
    press = np.clip(0.65 + tilt * (t - 0.5), 0.15, 1.0)
    d = -depth * prof * inside * press
    if crease:  # plis du cuir de la semelle (chaussures cousues-retournées, sans talon)
        cr = np.sin(u / (0.006 * scale) * 2 * np.pi + ntile(LX, LY, 3, seed) * 3) * 0.0009
        d += cr * inside * np.exp(-((t - 0.68) / 0.12) ** 2)
    # bourrelet de boue chassée, irrégulier
    rim_n = 0.45 + 0.9 * np.clip(ntile(LX, LY, 6, seed * 0.37) + 0.5, 0, 1.4)
    rim = depth * 0.3 * np.exp(-((r - 1.12) / 0.2) ** 2) * rim_n
    # lèvre arrachée devant la pointe
    lip = depth * 0.45 * np.exp(-((u - L * 1.12) / (0.022 * scale)) ** 2 - (v / (0.03 * scale)) ** 2) * rim_n
    return d + rim + lip, inside * press


def hoof_profile(LX, LY, ang, scale, depth, seed=0):
    """Sabot ferré : rainure du fer en U, étampures, fourchette."""
    ca, sa = math.cos(ang), math.sin(ang)
    LX = LX + ntile(LX, LY, 6, seed * 0.53) * 0.007 * scale
    LY = LY + ntile(LX, LY, 6, seed * 0.53 + 2.1) * 0.007 * scale
    u = LX * ca + LY * sa      # +u vers la pince
    v = -LX * sa + LY * ca
    ra, rb = 0.066 * scale, 0.060 * scale
    r = np.sqrt((u / ra) ** 2 + (v / rb) ** 2)
    inside = 1 - sstep(0.75, 1.04, r)
    theta = np.arctan2(v, u)                   # 0 à la pince, ±pi aux talons
    shoe = sstep(0.66, 0.72, r) * (1 - sstep(0.93, 0.98, r)) * (1 - sstep(2.55, 2.75, np.abs(theta)))
    d = -depth * inside * (0.75 + 0.1 * ntile(LX, LY, 9, seed))
    d -= 0.005 * shoe
    for k in (-1, 1):                          # étampures (têtes de clous)
        for a in (0.75, 1.25, 1.75, 2.2):
            nx = math.cos(a * k) * 0.825
            ny = math.sin(a * k) * 0.825
            d -= 0.003 * np.exp(-(((u / ra - nx) / 0.05) ** 2 + ((v / rb - ny) / 0.05) ** 2))
    frog = np.exp(-(((u + 0.018 * scale) / (0.03 * scale)) ** 2 + (v / (0.013 * scale + np.maximum(-u, 0) * 0.35)) ** 2))
    d += depth * 0.45 * frog * inside
    rim_n = 0.5 + 0.9 * np.clip(ntile(LX, LY, 7, seed * 0.51) + 0.5, 0, 1.4)
    rim = depth * 0.35 * np.exp(-((r - 1.14) / 0.14) ** 2) * rim_n
    return d + rim, inside


def apply_print(kind, cx, cy, ang, scale, depth, soften=0.0, smooth_floor=True, seed=0, drag=None):
    global H
    rad = 0.24 * scale if kind == "boot" else 0.13 * scale
    if drag:
        rad += abs(drag[0]) + 0.02
    idx, LX, LY = win(cx, cy, rad)
    if kind == "boot":
        dh, inside = boot_profile(LX, LY, ang, scale, depth, seed=seed)
    else:
        dh, inside = hoof_profile(LX, LY, ang, scale, depth, seed=seed)
        if drag:  # glissade du sabot : empreinte étirée
            L, steps = drag
            for s in range(1, steps + 1):
                f = s / steps
                ox, oy = -math.cos(ang) * L * f, -math.sin(ang) * L * f
                d2, in2 = hoof_profile(LX - ox, LY - oy, ang, scale, depth * (1 - 0.6 * f), seed=seed)
                dh = np.minimum(dh, d2)
                inside = np.maximum(inside, in2)
    loc = H[idx]
    if smooth_floor:
        base = float(np.median(loc))
        sm = lerp(loc, base + (loc - base) * 0.45, inside * 0.6)
    else:
        sm = loc
    if soften > 0:  # empreinte ancienne : bords émoussés
        k = int(max(1, soften / PX))
        from numpy.lib.stride_tricks import sliding_window_view as swv
        P = np.pad(dh, k, mode="edge")
        dh = swv(P, (2 * k + 1, 2 * k + 1)).mean(axis=(-1, -2)).astype(F32)
    H[idx] = sm + dh
    if smooth_floor:
        FLOOR[idx] = np.maximum(FLOOR[idx], inside * (0.3 if soften else 0.75))


log("empreintes anciennes")
for k in range(34):
    apply_print("boot", rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0, 2 * math.pi),
                rng.uniform(0.92, 1.12), rng.uniform(0.006, 0.018), soften=0.012, seed=k)
for k in range(10):
    apply_print("hoof", rng.uniform(0, SIZE), rng.uniform(0, SIZE), rng.uniform(0, 2 * math.pi),
                rng.uniform(0.95, 1.1), rng.uniform(0.008, 0.02), soften=0.01, seed=100 + k)

# ---------------------------------------------------------------------------
# 2b. Mottes de boue arrachées et éclaboussures
# ---------------------------------------------------------------------------
log("mottes")
for k in range(2600):
    r_ = float(np.clip(rng.lognormal(math.log(0.009), 0.6), 0.003, 0.05))
    cx, cy = rng.uniform(0, SIZE, 2)
    idx, LX, LY = win(cx, cy, r_ * 1.6)
    a = rng.uniform(0, math.pi)
    ca, sa = math.cos(a), math.sin(a)
    el = rng.uniform(0.45, 1.0)
    u = (LX * ca + LY * sa) / r_
    v = (-LX * sa + LY * ca) / (r_ * el)
    rho = np.sqrt(u * u + v * v) * (1 + 0.35 * ntile(LX, LY, 0.35 / r_, k * 0.17))
    hgt = r_ * rng.uniform(0.25, 0.6)
    lump = hgt * np.clip(1 - rho ** 2, 0, 1) ** 0.6
    lump *= 1 + 0.25 * ntile(LX, LY, 1.3 / r_, k * 0.41)          # surface grumeleuse
    loc = H[idx]
    H[idx] = loc + np.maximum(lump, 0)
    # sommet plus sec et plus clair
    dry = np.clip(lump / hgt, 0, 1)[..., None] * 0.35
    ALB[idx] = ALB[idx] * (1 + dry)

# ---------------------------------------------------------------------------
# 3. Cailloux, paille, brindilles, feuilles pourries
# ---------------------------------------------------------------------------
log("cailloux")
STONE_PAL = np.array([
    [0.16, 0.155, 0.15],   # silex gris
    [0.24, 0.20, 0.15],    # grès
    [0.07, 0.068, 0.066],  # basalte
    [0.30, 0.29, 0.27],    # calcaire
    [0.20, 0.13, 0.08],    # grès ferrugineux
    [0.45, 0.44, 0.41],    # craie / quartz (rare)
], F32)
STONE_P = np.array([0.32, 0.24, 0.22, 0.12, 0.09, 0.01])
n_stones = 0
for k in range(14000):
    r_ = float(np.clip(rng.lognormal(math.log(0.004), 0.75), 0.0012, 0.06))
    cx, cy = rng.uniform(0, SIZE, 2)
    a = rng.uniform(0, math.pi)
    el = rng.uniform(0.55, 1.0)
    idx, LX, LY = win(cx, cy, r_ * 1.25)
    ca, sa = math.cos(a), math.sin(a)
    u = (LX * ca + LY * sa) / r_
    v = (-LX * sa + LY * ca) / (r_ * el)
    edge_n = ntile(LX, LY, 0.25 / r_, k * 0.13) * 0.25
    rho = np.sqrt(u * u + v * v) * (1 + edge_n)
    m = rho < 1
    if not m.any():
        continue
    loc = H[idx]
    base = float(loc[m].mean())
    hgt = r_ * rng.uniform(0.35, 0.8)
    burial = rng.uniform(0.25, 0.75)
    dome = np.sqrt(np.clip(1 - rho ** 2.2, 0, 1)) * (1 + 0.12 * ntile(LX, LY, 0.6 / r_, k * 0.29))
    top = base - hgt * burial + hgt * dome
    show = m & (top > loc)
    if not show.any():
        continue
    col = STONE_PAL[rng.choice(len(STONE_PAL), p=STONE_P)] * rng.uniform(0.8, 1.15)
    tex = 0.85 + 0.3 * (ntile(LX, LY, 1.2 / r_, k * 0.7) * 0.5 + 0.5)
    stone_col = col[None, None, :] * tex[..., None]
    # pellicule de boue sur la partie basse du caillou
    film = sstep(hgt * 0.35, 0.0, top - loc)[..., None]
    stone_col = lerp(stone_col, ALB[idx] * 0.9, film * 0.85)
    H[idx] = np.where(show, top, loc)
    alb = ALB[idx]
    ALB[idx] = np.where(show[..., None], stone_col, alb)
    ROUGH[idx] = np.where(show, lerp(0.55, 0.8, film[..., 0]), ROUGH[idx])
    IDMASK[idx] = np.where(show, 1, IDMASK[idx])
    n_stones += 1
log(f"{n_stones} cailloux")


def stamp_strand(cx, cy, ang, L, w, h, col, rough, curve, burial, kind, seed):
    idx, LX, LY = win(cx, cy, L * 0.55 + w)
    ca, sa = math.cos(ang), math.sin(ang)
    u = LX * ca + LY * sa
    v = -LX * sa + LY * ca - curve * (u / (L * 0.5)) ** 2 * L * 0.5
    t = np.abs(u) / (L * 0.5)
    ww = w * (1 - 0.35 * t ** 2)
    m = (t < 1) & (np.abs(v) < ww)
    if not m.any():
        return
    prof = np.sqrt(np.clip(1 - (v / np.maximum(ww, 1e-6)) ** 2, 0, 1))
    loc = H[idx]
    bury = burial + 0.6 * ntile(LX, LY, 1.5 / L, seed) * (1 if kind else 0)
    top = loc - h * np.clip(bury, 0, 1) + h * prof
    show = m & (top > loc)
    if not show.any():
        return
    fib = 0.9 + 0.1 * np.sin(v / max(w, 1e-4) * 6.0 + seed)
    rot = sstep(0.2, 0.6, ntile(LX, LY, 4.0 / L, seed * 0.3))  # taches de pourriture
    c = col[None, None, :] * fib[..., None] * lerp(1.0, 0.45, rot)[..., None]
    H[idx] = np.where(show, top, loc)
    ALB[idx] = np.where(show[..., None], c, ALB[idx])
    ROUGH[idx] = np.where(show, rough, ROUGH[idx])
    IDMASK[idx] = np.where(show, 2, IDMASK[idx])


log("paille et brindilles")
for k in range(2600):
    col = np.array(rng.choice([[0.33, 0.25, 0.12], [0.24, 0.18, 0.09], [0.4, 0.33, 0.18], [0.16, 0.11, 0.06]]), F32)
    col *= rng.uniform(0.75, 1.1)
    stamp_strand(*rng.uniform(0, SIZE, 2), rng.uniform(0, math.pi), rng.uniform(0.015, 0.09),
                 rng.uniform(0.0006, 0.0013), rng.uniform(0.0004, 0.0009), col, rng.uniform(0.55, 0.75),
                 rng.normal(0, 0.08), rng.uniform(0.1, 0.9), 1, k * 0.37)
for k in range(70):
    col = np.array(rng.choice([[0.08, 0.055, 0.035], [0.12, 0.09, 0.06], [0.06, 0.05, 0.045]]), F32)
    stamp_strand(*rng.uniform(0, SIZE, 2), rng.uniform(0, math.pi), rng.uniform(0.06, 0.24),
                 rng.uniform(0.0018, 0.004), rng.uniform(0.0015, 0.0035), col, 0.8,
                 rng.normal(0, 0.06), rng.uniform(0.2, 0.6), 1, 500 + k * 0.41)

log("feuilles pourries")
for k in range(160):
    cx, cy = rng.uniform(0, SIZE, 2)
    L = rng.uniform(0.025, 0.07)
    a = rng.uniform(0, 2 * math.pi)
    idx, LX, LY = win(cx, cy, L * 0.6)
    ca, sa = math.cos(a), math.sin(a)
    u = (LX * ca + LY * sa) / (L * 0.5)
    v = (-LX * sa + LY * ca) / (L * 0.5)
    half_w = 0.42 * np.sqrt(np.clip(1 - u ** 2, 0, 1)) * (1 + 0.15 * np.sin(u * 9))   # bord lobé
    ragged = ntile(LX, LY, 2.5 / L, k) * 0.18
    m = (np.abs(u) < 1) & (np.abs(v) < half_w + ragged)
    holes = ntile(LX, LY, 5 / L, k + 0.5) > 0.32
    m &= ~holes
    if not m.any():
        continue
    vein = np.exp(-(v / 0.03) ** 2) + 0.5 * np.exp(-((np.abs(v) - np.abs(u + 1) * 0.0 - (u % 0.25) * 1.2) / 0.03) ** 2)
    base = np.array(rng.choice([[0.045, 0.028, 0.015], [0.08, 0.045, 0.02], [0.025, 0.02, 0.016]]), F32)
    c = base[None, None, :] * (0.85 + 0.4 * np.clip(vein, 0, 1))[..., None] * (0.85 + 0.3 * (ntile(LX, LY, 3 / L, k) + 0.5))[..., None]
    H[idx] = np.where(m, H[idx] + 0.0004 + 0.0003 * np.clip(vein, 0, 1), H[idx])
    ALB[idx] = np.where(m[..., None], c, ALB[idx])
    ROUGH[idx] = np.where(m, 0.45, ROUGH[idx])
    IDMASK[idx] = np.where(m, 2, IDMASK[idx])

# ---------------------------------------------------------------------------
# 4. Neige fondante
# ---------------------------------------------------------------------------
log("neige")
H_mud = H.copy()
H_b10 = blur(H, 0.10)
ridge = (H - H_b10) / 0.015
s_large = fbm(2, 5, 201, gain=0.55, warp=(WX, WY))
edge_n = fbm(90, 3, 211) * 0.07 + fbm(400, 2, 213) * 0.03
S0 = s_large * 0.9 + np.clip(ridge, -1, 1) * 0.12 + 0.08
thr = 0.12
S = sstep(thr - 0.006, thr + 0.006, S0 + edge_n)
depth_in = np.clip(S0 + edge_n - thr, 0, 1)
thick = 0.004 + 0.022 * sstep(0.0, 0.35, depth_in)
Hs = blur(H_mud, 0.02) + thick
Hs += fbm(140, 3, 221) * 0.0009                       # grumeaux
Hs += np.abs(fbm(500, 2, 231)) * 0.0004               # grains (neige granuleuse)
Hs += fbm(12, 3, 241) * 0.0025                        # bosses douces
# croûte qui fond : bords effondrés et creusés
melt = sstep(0.06, 0.0, depth_in) * S
Hs -= melt * 0.003 * (0.5 + 0.5 * fbm(220, 2, 251))
H = H_mud + S * np.maximum(Hs - H_mud, 0)
SNOW = S * sstep(-0.0005, 0.001, Hs - H_mud)          # là où la neige recouvre vraiment
del Hs, s_large, H_b10

snow_col = np.array([0.80, 0.83, 0.87], F32)
gr = fbm(300, 2, 261)
SC = snow_col[None, None, :] * (0.95 + 0.06 * gr)[..., None]
# neige sale : éclaboussures de boue, bords fondants grisâtres
splat = sstep(0.42, 0.5, fbm(80, 4, 271)) * sstep(0.0, 0.6, fbm(4, 2, 273) + 0.2)
slush = np.array([0.30, 0.27, 0.23], F32)
SC = lerp(SC, ALB * 1.4, splat[..., None] * 0.8)
SC = lerp(SC, slush[None, None, :] * (0.8 + 0.4 * gr[..., None]), (melt * 0.85)[..., None])
ALB = lerp(ALB, SC, SNOW[..., None])
ROUGH = lerp(ROUGH, lerp(0.6, 0.3, melt), SNOW)
del gr, SC, splat

# ---------------------------------------------------------------------------
# 5. Empreintes fraîches (après la neige) : bottes en marche + cheval qui dérape
# ---------------------------------------------------------------------------
log("empreintes fraîches")
SNOW_BEFORE = SNOW.copy()


def walk(x, y, heading, n, stride, scale, seed):
    side = 1
    for s in range(n):
        heading += rng.normal(0, 0.05)
        x += math.cos(heading) * stride * 0.5
        y += math.sin(heading) * stride * 0.5
        px = x - math.sin(heading) * 0.085 * side
        py = y + math.cos(heading) * 0.085 * side
        apply_print("boot", px % SIZE, py % SIZE, heading - side * 0.1 + rng.normal(0, 0.04), scale,
                    rng.uniform(0.02, 0.042), seed=seed + s)
        side = -side


walk(0.1, 0.6, 0.35, 10, 0.72, 1.05, 300)
walk(2.6, 0.2, 1.9, 9, 0.66, 0.97, 400)
walk(1.0, 2.9, -0.5, 8, 0.78, 1.1, 500)
# cheval au pas, une glissade
x = 0.3
for k in range(8):
    x += rng.uniform(0.28, 0.42)
    y = 1.7 + 0.15 * math.sin(k * 0.9) + rng.normal(0, 0.03)
    for dy in (-0.09 + rng.normal(0, 0.02), 0.09 + rng.normal(0, 0.02)):
        if rng.random() < 0.25:
            continue
        drag = (rng.uniform(0.05, 0.12), 6) if k == 4 and dy > 0 else None
        apply_print("hoof", x % SIZE, (y + dy + rng.normal(0, 0.01)) % SIZE, 0.0 + rng.normal(0, 0.12),
                    rng.uniform(1.0, 1.08), rng.uniform(0.018, 0.032), seed=600 + k * 2 + (dy > 0), drag=drag)

# là où une empreinte a traversé la neige : neige tassée, grise, mouillée
cut = FLOOR
SNOW_PACK = SNOW_BEFORE * np.clip(cut, 0, 1)
packed_col = np.array([0.36, 0.35, 0.34], F32)
ALB = lerp(ALB, packed_col[None, None, :] * (0.85 + 0.3 * (c_fine[..., None] * 0.5 + 0.5)), (SNOW_PACK * 0.85)[..., None])
SNOW = np.clip(SNOW - SNOW_PACK * 0.3, 0, 1)
ROUGH = lerp(ROUGH, 0.22, SNOW_PACK)

# ---------------------------------------------------------------------------
# 6. Humidité, eau stagnante, glace
# ---------------------------------------------------------------------------
log("humidité et eau")
H_b5 = blur(H, 0.05)
low = np.clip((H_b5 - H) / 0.01, 0, 1)
wet_zone = sstep(-0.3, 0.4, fbm(2, 3, 301))
WET = np.clip(0.18 * wet_zone + 0.7 * low + 0.45 * FLOOR + 0.25 * blur(SNOW, 0.03), 0, 1) * (1 - SNOW)
WET *= (IDMASK != 2) * 0.6 + 0.4
mud_like = (IDMASK == 0).astype(F32) * (1 - SNOW)
tops = np.clip((H - blur(H, 0.015)) / 0.004, 0, 1) * mud_like
ALB = ALB * (1 + 0.3 * tops)[..., None]
ROUGH = lerp(ROUGH, 0.93, tops * 0.6)
# boue humide : plus sombre, plus saturée, luisante
ALB = ALB * lerp(1.0, 0.55, WET * mud_like)[..., None]
ALB[..., 0] *= lerp(1.0, 1.08, WET * mud_like)
ROUGH = lerp(ROUGH, 0.28 + 0.12 * (c_fine * 0.5 + 0.5), WET * (1 - SNOW) * 0.85)
ROUGH = lerp(ROUGH, 0.18, FLOOR * (1 - SNOW) * 0.7)         # fond lissé des empreintes

level = blur(H, 0.06) - 0.004
pool_zone = sstep(0.0, 0.35, fbm(3, 3, 311)) * (1 - sstep(0.05, 0.3, blur(SNOW, 0.01)))
WD = (level - H) * pool_zone
WATER = sstep(0.0, 0.0006, WD)
H = np.where(WD > 0, H + WD, H)
wdepth = np.clip(WD / 0.012, 0, 1)
water_col = lerp(np.array([0.05, 0.034, 0.018], F32), np.array([0.012, 0.008, 0.005], F32), wdepth[..., None])
ICE = WATER * sstep(0.35, 0.42, fbm(3, 3, 321))
ice_crack = 1 - sstep(0.0, 0.03, np.abs(fbm(30, 3, 331)))
ice_frost = sstep(0.0, 0.5, fbm(120, 3, 341))
ice_col = lerp(np.array([0.06, 0.065, 0.07], F32), np.array([0.38, 0.40, 0.42], F32), (ice_frost * 0.6 + ice_crack * 0.4)[..., None])
liq = lerp(water_col, ice_col, ICE[..., None])
ALB = lerp(ALB, liq, WATER[..., None])
ROUGH = lerp(ROUGH, lerp(0.02, 0.12 + 0.3 * ice_crack, ICE), WATER)
H += ICE * ice_crack * 0.0003 + ICE * ice_frost * 0.00008
# auréole mouillée autour des flaques
halo = np.clip(blur(WATER, 0.008) * 1.6, 0, 1) * (1 - WATER) * (1 - SNOW)
ALB *= lerp(1.0, 0.7, halo)[..., None]
ROUGH = lerp(ROUGH, 0.3, halo)
del low, WD, H_b5, level

# ---------------------------------------------------------------------------
# 7. Cartes dérivées : normal, AO
# ---------------------------------------------------------------------------
log("normal et AO")
dx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * PX)
dy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * PX)
NRM = np.stack([-dx, -dy, np.ones_like(H)], -1)
NRM /= np.linalg.norm(NRM, axis=-1, keepdims=True)
del dx, dy
ao = np.ones_like(H)
for s, w in ((0.002, 0.5), (0.008, 0.35), (0.03, 0.2), (0.1, 0.1)):
    ao -= w * np.clip((blur(H, s) - H) / (s * 0.8), 0, 1)
AO = np.clip(ao, 0.25, 1)
del ao
# léger AO de cavité dans l'albedo (comme sur un scan réel)
ALB *= lerp(0.7, 1.0, AO)[..., None]
ALB = np.clip(ALB, 0, 1)

# zone la plus riche (lisière de neige + empreintes + eau) pour la caméra macro
_sn = blur(SNOW, 0.04)
_score = blur(_sn * (1 - _sn) * 4 + blur(FLOOR, 0.04) + 0.6 * blur(WATER, 0.04) + 0.3 * (IDMASK == 1), 0.12)
_j, _i = np.unravel_index(int(np.argmax(_score)), _score.shape)
MACRO = ((_i + 0.5) * PX - SIZE / 2, (_j + 0.5) * PX - SIZE / 2)
log(f"cible macro : {MACRO}")
del _sn, _score

hmin, hmax = float(H.min()), float(H.max())
log(f"hauteur : {hmin * 1000:.1f} → {hmax * 1000:.1f} mm")

# ---------------------------------------------------------------------------
# 8. Écriture des cartes (via Blender)
# ---------------------------------------------------------------------------
def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.power(c, 1 / 2.4) - 0.055)


def save_img(name, arr, fmt, depth="8", quality=93, color=False):
    """arr : (R, R) ou (R, R, 3), linéaire. Ligne 0 = bas de l'image (convention Blender).
    color=True : encodé en sRGB à l'écriture ; sinon données brutes (vue « Raw »)."""
    bw = arr.ndim == 2
    scene.view_settings.view_transform = "Standard" if color else "Raw"
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, -1)
    rgba = np.concatenate([arr, np.ones(arr.shape[:2] + (1,), F32)], -1).astype(F32)
    is16 = depth == "16"
    img = bpy.data.images.new(name, RES, RES, alpha=False, float_buffer=is16)
    img.colorspace_settings.name = "Linear Rec.709" if (is16 or color) else "Non-Color"
    img.pixels.foreach_set(rgba.ravel())
    path = os.path.join(MAPS, name)
    img.filepath_raw = path
    img.file_format = fmt
    st = bpy.context.scene.render.image_settings
    st.file_format = fmt
    st.color_mode = "BW" if bw else "RGB"
    if fmt == "PNG":
        st.color_depth = depth
        st.compression = 90
    else:
        st.quality = quality
    img.save_render(path, scene=bpy.context.scene)
    bpy.data.images.remove(img)
    log("écrit", name, f"{os.path.getsize(path) / 1e6:.1f} Mo")
    return path


scene = bpy.context.scene
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.display_settings.display_device = "sRGB"

TAG = f"Sol_Bataille_{RES // 1024}K"
# NB : en lecture Blender, la ligne 0 est en bas ; nos tableaux ont la ligne 0 à y=0 (bas) : cohérent.
# Pour les cartes 8 bits on applique nous-mêmes l'encodage et on sauve en « Standard ».
# save_render applique la transformation de vue : on lui donne donc des données linéaires.
alb_path = save_img(f"{TAG}_Albedo.jpg", ALB, "JPEG", color=True)
rough_path = save_img(f"{TAG}_Roughness.jpg", ROUGH, "JPEG")
ao_path = save_img(f"{TAG}_AO.jpg", AO, "JPEG")
nrm_path = save_img(f"{TAG}_Normal.png", (NRM * 0.5 + 0.5).astype(F32), "PNG")
mask_path = save_img(f"{TAG}_Mask.png", np.stack([SNOW, WATER, ICE], -1).astype(F32), "PNG")
hn = ((H - hmin) / (hmax - hmin)).astype(F32)
h_path = save_img(f"{TAG}_Height.png", hn, "PNG", depth="16")
meta = {"taille_m": SIZE, "resolution": RES, "mm_par_pixel": PX * 1000,
        "hauteur_min_m": hmin, "hauteur_max_m": hmax, "echelle_displacement_m": hmax - hmin,
        "niveau_milieu": float(-hmin / (hmax - hmin))}
with open(os.path.join(MAPS, f"{TAG}_infos.json"), "w") as f:
    json.dump(meta, f, indent=2)

# aperçu de raccord : 2 x 2 dalles de l'albedo
tile_small = ALB[::8, ::8]
tiles = np.concatenate([np.concatenate([tile_small] * 2, 1)] * 2, 0)
r2 = tiles.shape[0]
img = bpy.data.images.new("tiling", r2, r2, alpha=False, float_buffer=True)
img.pixels.foreach_set(np.concatenate([tiles, np.ones((r2, r2, 1), F32)], -1).astype(F32).ravel())
img.colorspace_settings.name = "Linear Rec.709"
scene.view_settings.view_transform = "Standard"
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.color_mode = "RGB"
img.save_render(os.path.join(OUT, "apercu_raccord_2x2.jpg"), scene=scene)
bpy.data.images.remove(img)
del ALB, NRM, ROUGH, AO, tiles
if MAPS_ONLY:
    log("cartes terminées")
    sys.exit(0)

# ---------------------------------------------------------------------------
# 9. Scène Blender : dalle avec displacement réelle
# ---------------------------------------------------------------------------
log("scène")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
import bmesh  # noqa: E402

bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=64, y_segments=64, size=SIZE / 2)
me = bpy.data.meshes.new("Sol_Bataille")
bm.to_mesh(me)
bm.free()
uv = me.uv_layers.new(name="UVMap")
for loop in me.loops:
    co = me.vertices[loop.vertex_index].co
    uv.data[loop.index].uv = (co.x / SIZE + 0.5, co.y / SIZE + 0.5)
ground = bpy.data.objects.new("Sol_Bataille", me)
scene.collection.objects.link(ground)
mod = ground.modifiers.new("Subdivision", "SUBSURF")
mod.subdivision_type = "SIMPLE"
mod.levels = 2
mod.render_levels = 6
try:
    mod.use_adaptive_subdivision = True
    mod.adaptive_space = "PIXEL"
    mod.adaptive_pixel_size = 1.0
except Exception as e:
    log("subdivision adaptative indisponible :", e)

# 3 x 3 dalles (montre le raccord et évite de voir le bord)
for axis in (0, 1):
    arr = ground.modifiers.new(f"Repetition_{'XY'[axis]}", "ARRAY")
    arr.count = 3
    arr.relative_offset_displace = (1, 0, 0) if axis == 0 else (0, 1, 0)
ground.modifiers.move(0, 2)  # la subdivision doit rester en dernier
mat = bpy.data.materials.new(TAG)
if mat.node_tree is None:
    mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
N = nt.nodes
L = nt.links
out = N.new("ShaderNodeOutputMaterial")
out.location = (900, 0)
tc = N.new("ShaderNodeTexCoord")
tc.location = (-1200, 0)


def tex(path, cs, loc):
    t = N.new("ShaderNodeTexImage")
    t.location = loc
    t.image = bpy.data.images.load(bpy.path.relpath(path) if bpy.data.filepath else path)
    t.image.colorspace_settings.name = cs
    t.interpolation = "Cubic" if "Height" in path else "Linear"
    L.new(tc.outputs["UV"], t.inputs["Vector"])
    return t


t_alb = tex(alb_path, "sRGB", (-800, 400))
t_rgh = tex(rough_path, "Non-Color", (-800, 100))
t_nrm = tex(nrm_path, "Non-Color", (-800, -200))
t_hgt = tex(h_path, "Non-Color", (-800, -500))
t_msk = tex(mask_path, "Non-Color", (-800, -800))
t_ao = tex(ao_path, "Non-Color", (-800, 700))
bs = N.new("ShaderNodeBsdfPrincipled")
bs.location = (300, 200)
L.new(t_alb.outputs["Color"], bs.inputs["Base Color"])
L.new(t_rgh.outputs["Color"], bs.inputs["Roughness"])
nm = N.new("ShaderNodeNormalMap")
nm.location = (-400, -200)
L.new(t_nrm.outputs["Color"], nm.inputs["Color"])
L.new(nm.outputs["Normal"], bs.inputs["Normal"])
sep = N.new("ShaderNodeSeparateColor")
sep.location = (-400, -800)
L.new(t_msk.outputs["Color"], sep.inputs["Color"])
sss = N.new("ShaderNodeMath")
sss.operation = "MULTIPLY"
sss.inputs[1].default_value = 0.5
sss.location = (-150, -700)
L.new(sep.outputs["Red"], sss.inputs[0])
L.new(sss.outputs[0], bs.inputs["Subsurface Weight"])
bs.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 1.15)
bs.inputs["Subsurface Scale"].default_value = 0.01
L.new(bs.outputs[0], out.inputs["Surface"])
disp = N.new("ShaderNodeDisplacement")
disp.location = (300, -400)
L.new(t_hgt.outputs["Color"], disp.inputs["Height"])
disp.inputs["Midlevel"].default_value = 0.0
disp.inputs["Scale"].default_value = hmax - hmin
L.new(disp.outputs[0], out.inputs["Displacement"])
mat.displacement_method = "DISPLACEMENT"
mat.max_vertex_displacement = (hmax - hmin) * 1.05
me.materials.append(mat)
ground.location = (-SIZE, -SIZE, hmin)

# éclairage : ciel d'hiver couvert + soleil bas voilé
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
wr.color_ramp.elements[0].color = (0.30, 0.29, 0.28, 1)
wr.color_ramp.elements[1].position = 0.8
wr.color_ramp.elements[1].color = (0.66, 0.70, 0.78, 1)
wn.links.new(wr.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 1.0
wn.links.new(bg.outputs[0], wo.inputs["Surface"])
sun_d = bpy.data.lights.new("Soleil", "SUN")
sun_d.energy = 3.0
sun_d.color = (1.0, 0.9, 0.8)
sun_d.angle = math.radians(3)
sun = bpy.data.objects.new("Soleil", sun_d)
scene.collection.objects.link(sun)
from mathutils import Euler, Vector  # noqa: E402
sun.rotation_euler = Euler((math.radians(70), 0, math.radians(-140)), "XYZ")


def camera(name, loc, target, lens=50, fstop=None, ortho=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.005
    if ortho:
        cd.type = "ORTHO"
        cd.ortho_scale = ortho
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = d.length
    return co


cams = [
    (camera("Cam_Vue_Dessus", (0, 0, 3), (0, 0, 0), ortho=SIZE), "rendu_vue_dessus", (2048, 2048)),
    (camera("Cam_Trois_Quarts", (0.3, -1.6, 1.15), (0.0, 0.1, 0.0), 32, 11), "rendu_trois_quarts", (1920, 1080)),
    (camera("Cam_Macro", (MACRO[0] + 0.25, MACRO[1] - 0.55, 0.19), (MACRO[0], MACRO[1], 0.0), 60, 6.3), "rendu_macro", (1920, 1080)),
]

scene.render.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
try:
    cy.feature_set = "EXPERIMENTAL"
except Exception:
    pass
cy.samples = 32 if PREVIEW else 192
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.01
cy.max_bounces = 6
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Base Contrast" if "AgX - Base Contrast" in [l.name for l in bpy.types.ColorManagedViewSettings.bl_rna.properties["look"].enum_items] else "None"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.render.image_settings.color_depth = "8"

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "sol_bataille.blend"), compress=True, relative_remap=True)
# rendre les chemins d'images relatifs
for im in bpy.data.images:
    im.filepath = bpy.path.relpath(im.filepath)
bpy.ops.wm.save_mainfile(compress=True)
log("blend sauvegardé")

if not NO_RENDER:
    for cam, fname, (rx, ry) in cams:
        scene.camera = cam
        scene.render.resolution_x = rx
        scene.render.resolution_y = ry
        scene.render.resolution_percentage = 35 if PREVIEW else 100
        scene.render.filepath = os.path.join(OUT, fname + ("_preview" if PREVIEW else "") + ".png")
        log("rendu", fname)
        bpy.ops.render.render(write_still=True)
log("terminé")
