"""
Champ de bataille gelé — même composition que la référence (chemin à deux
ornières vers l'horizon, traînées de boue piétinée en éventail, flaques),
SANS herbe : sol gelé couvert de givre, détaillé au niveau d'un scan.

Le sol visible est synthétisé en deux grilles haute résolution projetées
depuis le dessus :
  * premier plan  : 6,8 x 6,4 m à 1 mm/px (≈ 43 M px)
  * plan moyen    : 22 x 26 m   à 4 mm/px (≈ 36 M px)
puis procédural au-delà (dans la brume).  Chaque grille produit relief
(appliqué au maillage), albedo, rugosité et normal map (espace objet).

Usage :
    blender -b -P champ_boue_givre.py -- [--preview]          # génère textures + .blend
    blender -b -P champ_boue_givre.py -- --render-only        # rend le .blend déjà généré
(génération et rendu sont séparés : faire les deux dans le même processus
dépasse la mémoire disponible)
"""
import sys

import bpy  # doit précéder bmesh avec le module pip
import gc
import math
import os
import time

import numpy as np
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in ARGS
RENDER_ONLY = "--render-only" in ARGS
OUT = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(OUT, "textures_champ" + ("_preview" if PREVIEW else ""))
BLEND = os.path.join(OUT, "champ_boue_givre" + ("_preview" if PREVIEW else "") + ".blend")
RENDER = os.path.join(OUT, "rendu_champ_boue_givre" + ("_preview" if PREVIEW else "") + ".png")
F32 = np.float32
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.1f}s]", *a, flush=True)


if RENDER_ONLY:
    bpy.ops.wm.open_mainfile(filepath=BLEND)
    sc = bpy.context.scene
    sc.render.filepath = RENDER
    bpy.ops.render.render(write_still=True)
    log("rendu :", RENDER)
    sys.exit(0)

os.makedirs(TEX, exist_ok=True)
rng = np.random.default_rng(1214)

# ---------------------------------------------------------------------------
# Bruit de gradient (non périodique, réseau 1024² avec rotation par octave)
# ---------------------------------------------------------------------------
_G = {}


def perlin(X, Y, f, seed):
    if seed not in _G:
        r = np.random.default_rng(seed)
        a = (r.random((1024, 1024)) * 2 * np.pi).astype(F32)
        _G[seed] = (np.cos(a), np.sin(a), r.random(2) * 1024, r.uniform(0, np.pi))
    gx, gy, off, rot = _G[seed]
    ca, sa = math.cos(rot), math.sin(rot)
    x = (X * ca - Y * sa) * f + off[0]
    y = (X * sa + Y * ca) * f + off[1]
    xi = np.floor(x)
    yi = np.floor(y)
    xf = (x - xi).astype(F32)
    yf = (y - yi).astype(F32)
    del x, y
    xi = xi.astype(np.int64) & 1023
    yi = yi.astype(np.int64) & 1023
    xj = (xi + 1) & 1023
    yj = (yi + 1) & 1023
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    n00 = gx[yi, xi] * xf + gy[yi, xi] * yf
    n10 = gx[yi, xj] * (xf - 1) + gy[yi, xj] * yf
    a = n00 + (n10 - n00) * u
    del n00, n10
    n01 = gx[yj, xi] * xf + gy[yj, xi] * (yf - 1)
    n11 = gx[yj, xj] * (xf - 1) + gy[yj, xj] * (yf - 1)
    b = n01 + (n11 - n01) * u
    return ((a + (b - a) * v) * 1.414).astype(F32)


def fbm(X, Y, f, octaves, seed, gain=0.5, lac=2.03):
    out = np.zeros(X.shape, F32)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        out += amp * perlin(X, Y, f * lac ** o, seed + o * 31)
        norm += amp
        amp *= gain
    return out / norm


def sstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return (t * t * (3 - 2 * t)).astype(F32)


def lerp(a, b, t):
    return a + (b - a) * t


def blur(A, sigma_px):
    """Flou gaussien séparable (FFT par axe, bords répliqués)."""
    s = max(sigma_px, 0.3)
    pad = int(3 * s) + 2
    out = A
    for axis in (0, 1):
        P = np.pad(out, [(pad, pad) if a == axis else (0, 0) for a in (0, 1)], mode="edge")
        n = P.shape[axis]
        fr = np.fft.rfftfreq(n)
        k = np.exp(-2 * np.pi ** 2 * s * s * fr * fr).astype(np.complex64)
        F = np.fft.rfft(P, axis=axis)
        F *= k[:, None] if axis == 0 else k[None, :]
        R = np.fft.irfft(F, n=n, axis=axis).astype(F32)
        del F, P
        out = R[pad:-pad, :] if axis == 0 else R[:, pad:-pad]
    return np.ascontiguousarray(out)


# petite tuile de bruit pour la texture interne des petits objets
_tc = (np.arange(512, dtype=F32) + 0.5) / 512
_TX, _TY = np.meshgrid(_tc, _tc)
NT = fbm(_TX * 8, _TY * 8, 1.0, 5, 7)
del _TX, _TY


def ntile(LX, LY, scale, off=0.0):
    i = ((LX * scale + off) * 512).astype(np.int64) & 511
    j = ((LY * scale + off * 1.7) * 512).astype(np.int64) & 511
    return NT[j, i]


# ---------------------------------------------------------------------------
# Composition (identique à la référence) : chemin, traînées, flaques
# ---------------------------------------------------------------------------
def track_x(Y):
    return 0.18 * np.sin(Y * 0.045 + 0.4) + 0.05 * np.sin(Y * 0.21)


TRAILS = []
for side in (-1, 1):
    for k in range(12):
        y0 = 1.0 + 70 * rng.random() ** 2.2
        ang = math.radians(rng.uniform(5, 24)) * side
        TRAILS.append((float(track_x(np.array([y0]))[0]) + side * rng.uniform(0.9, 2.2), y0, ang,
                       rng.uniform(8, 40), rng.uniform(0.7, 1.9), int(rng.integers(1000))))


def fields(X, Y):
    xc = track_x(Y)
    dx = X - xc
    ruts_m = np.exp(-((np.abs(dx) - 0.62) / 0.24) ** 2)
    middle = sstep(0.45, 0.2, np.abs(dx)) * sstep(0.1, 0.45, fbm(X, Y, 0.5, 3, 5))
    track = np.clip(ruts_m * 1.1 + middle * 0.7, 0, 1)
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
        del px, py, t, d, along, ww, patch
    raw = np.maximum(track, trail)
    edge = fbm(X, Y, 1.6, 4, 17) * 0.3 + fbm(X, Y, 9.0, 3, 19) * 0.2
    M = sstep(0.28, 0.72, raw + edge)          # transition large : boue et sol gelé se mélangent
    P = M * sstep(0.12, 0.3, fbm(X, Y, 0.7, 3, 23) + 0.25 * trail) * sstep(0.3, 0.65, trail)
    rut = np.zeros(X.shape, F32)
    for s in (-0.62, 0.62):
        d = dx - s + fbm(X, Y, 1.2, 2, 29) * 0.03
        rut = np.maximum(rut, np.exp(-(d / 0.11) ** 2))
    rut_water = rut * sstep(-0.05, 0.15, fbm(X, Y, 0.6, 3, 31))
    return M.astype(F32), P.astype(F32), rut.astype(F32), rut_water.astype(F32)


def base_height(X, Y, M, P, RUT):
    """Relief « grande échelle », partagé par le maillage et les grilles."""
    Hs = fbm(X, Y, 0.02, 3, 41) * 0.6 + fbm(X, Y, 0.2, 3, 43) * 0.06 + fbm(X, Y, 1.2, 3, 45) * 0.012
    Hs += 0.02 * np.exp(-((X - track_x(Y)) / 0.35) ** 2)
    var = 0.7 + 0.5 * fbm(X, Y, 0.3, 2, 47)
    H_surf = Hs - 0.022 * M - 0.035 * P - 0.075 * RUT * var
    churn = (1 - np.abs(fbm(X, Y, 3.5, 3, 51))) ** 3 * 0.03 + fbm(X, Y, 10.0, 3, 53) * 0.006
    H = H_surf + churn * np.maximum(M, RUT)
    H += fbm(X, Y, 2.5, 3, 57) * 0.006 * (1 - M)          # sol gelé : bosses de gel
    level = np.where(P > 0.25, Hs - 0.022 * M - 0.012 * P, Hs - 0.045 * var)
    return H.astype(F32), level.astype(F32)


# ---------------------------------------------------------------------------
# Synthèse d'une grille de sol détaillée
# ---------------------------------------------------------------------------
STONE_PAL = np.array([[0.16, 0.155, 0.15], [0.24, 0.20, 0.15], [0.07, 0.068, 0.066],
                      [0.30, 0.29, 0.27], [0.20, 0.13, 0.08], [0.42, 0.41, 0.38]], F32)
STONE_P = np.array([0.32, 0.24, 0.22, 0.12, 0.09, 0.01])


def gen_surface(name, x0, x1, y0, y1, px, detail):
    """detail ∈ ]0, 1] : 1 = premier plan (tout), plus petit = plan moyen (petits objets omis)."""
    log(f"[{name}] grille {x1 - x0:.1f} x {y1 - y0:.1f} m à {px * 1000:.1f} mm/px")
    gx = (x0 + (np.arange(int((x1 - x0) / px)) + 0.5) * px).astype(F32)
    gy = (y0 + (np.arange(int((y1 - y0) / px)) + 0.5) * px).astype(F32)
    NX, NY = len(gx), len(gy)
    X, Y = np.meshgrid(gx, gy)
    log(f"[{name}] {NX} x {NY} = {NX * NY / 1e6:.1f} M px")
    # la composition (basses fréquences) est calculée sur une grille de 1 cm puis interpolée
    step = max(px, 0.01)
    cgx = np.arange(x0 - step, x1 + 2 * step, step, dtype=F32)
    cgy = np.arange(y0 - step, y1 + 2 * step, step, dtype=F32)
    CX, CY = np.meshgrid(cgx, cgy)
    fx = (gx - cgx[0]) / step
    fy = (gy - cgy[0]) / step
    i0 = np.floor(fx).astype(np.int64)
    j0 = np.floor(fy).astype(np.int64)
    tx = (fx - i0).astype(F32)[None, :]
    ty = (fy - j0).astype(F32)[:, None]

    def up(Gc):
        r0 = Gc[j0][:, i0] * (1 - tx) + Gc[j0][:, i0 + 1] * tx
        r1 = Gc[j0 + 1][:, i0] * (1 - tx) + Gc[j0 + 1][:, i0 + 1] * tx
        return (r0 * (1 - ty) + r1 * ty).astype(F32)

    cM, cP, cR, cRW = fields(CX, CY)
    cH, cL = base_height(CX, CY, cM, cP, cR)
    M, P, RUT, RUTW, H, LEVEL = (up(a) for a in (cM, cP, cR, cRW, cH, cL))
    del CX, CY, cM, cP, cR, cRW, cH, cL
    MUD = np.maximum(M, RUT * 0.9)

    # --- relief fin -----------------------------------------------------
    log(f"[{name}] relief fin")
    crumb = fbm(X, Y, 60, 3, 61)
    H += np.maximum(crumb, 0) ** 1.5 * 0.006 * (0.4 + 0.6 * MUD)        # miettes de terre
    del crumb
    H += fbm(X, Y, 18, 4, 63, gain=0.5) * 0.004                         # mottes
    H += (1 - np.abs(fbm(X, Y, 6, 4, 65))) ** 3 * 0.012 * (1 - MUD)      # sol gelé bosselé
    if px < 0.003:
        H += fbm(X, Y, 220, 3, 71) * 0.0007                             # grain
        H += fbm(X, Y, 700, 2, 81) * 0.00018                            # micro-grain
    # sol gelé : fentes de retrait du gel
    cr = np.abs(fbm(X, Y, 7, 3, 91))
    H -= (1 - sstep(0.0, 0.05, cr)) * 0.0025 * (1 - MUD)
    del cr

    # --- couleurs de base -----------------------------------------------
    log(f"[{name}] couleurs")
    c1 = fbm(X, Y, 3, 5, 101)
    c2 = fbm(X, Y, 25, 4, 111)
    cf = fbm(X, Y, 150, 3, 121) if px < 0.003 else fbm(X, Y, 60, 2, 121)
    clay = lerp(np.array([0.09, 0.062, 0.038], F32), np.array([0.20, 0.15, 0.10], F32), sstep(-0.4, 0.5, c1)[..., None])
    clay = lerp(clay, np.array([0.14, 0.10, 0.065], F32), (sstep(0.2, 0.7, c2) * 0.5)[..., None])
    frozen = lerp(np.array([0.035, 0.028, 0.02], F32), np.array([0.09, 0.07, 0.05], F32), sstep(-0.4, 0.5, c1)[..., None])
    ALB = lerp(frozen, clay, MUD[..., None])
    ALB *= (0.88 + 0.24 * (cf * 0.5 + 0.5))[..., None]
    del c1, c2
    ROUGH = np.full((NY, NX), 0.86, F32)
    STONE = np.zeros((NY, NX), np.uint8)

    def win(cx, cy, rad):
        i0 = int(math.floor((cx - rad - x0) / px))
        j0 = int(math.floor((cy - rad - y0) / px))
        n = int(math.ceil(2 * rad / px)) + 2
        if i0 < 0 or j0 < 0 or i0 + n >= NX or j0 + n >= NY:
            return None
        sl = (slice(j0, j0 + n), slice(i0, i0 + n))
        return sl, X[sl] - cx, Y[sl] - cy

    # --- empreintes dans la boue ---------------------------------------
    FLOOR = np.zeros((NY, NX), F32)

    def print_profile(kind, LX, LY, ang, sc, depth, seed):
        LX = LX + ntile(LX, LY, 4, seed * 0.71) * 0.014 * sc
        LY = LY + ntile(LX, LY, 4, seed * 0.71 + 3.3) * 0.014 * sc
        ca, sa = math.cos(ang), math.sin(ang)
        u = LX * ca + LY * sa
        v = -LX * sa + LY * ca
        if kind == "boot":
            L = 0.135 * sc
            t = np.clip(u / L * 0.5 + 0.5, 0, 1)
            w = (0.031 + 0.019 * sstep(0.25, 0.72, t) - 0.006 * sstep(0.86, 1.0, t)) * sc
            r = ((np.abs(u) / L) ** 2.6 + (np.abs(v) / w) ** 2.6) ** (1 / 2.6)
            inside = 1 - sstep(0.6, 1.05, r)
            prof = 0.75 + 0.25 * np.exp(-((t - 0.12) / 0.12) ** 2) + 0.3 * np.exp(-((t - 0.7) / 0.1) ** 2)
            press = np.clip(0.65 + math.sin(seed * 12.9898) * 1.6 * (t - 0.5), 0.15, 1.0)
            d = -depth * prof * inside * press
            d += np.sin(u / (0.006 * sc) * 2 * np.pi + ntile(LX, LY, 3, seed) * 3) * 0.0009 * inside * np.exp(-((t - 0.68) / 0.12) ** 2)
            rim_n = 0.45 + 0.9 * np.clip(ntile(LX, LY, 6, seed * 0.37) + 0.5, 0, 1.4)
            rim = depth * 0.3 * np.exp(-((r - 1.12) / 0.2) ** 2) * rim_n
            lip = depth * 0.45 * np.exp(-((u - L * 1.12) / (0.022 * sc)) ** 2 - (v / (0.03 * sc)) ** 2) * rim_n
            return d + rim + lip, inside * press
        ra, rb = 0.066 * sc, 0.060 * sc
        r = np.sqrt((u / ra) ** 2 + (v / rb) ** 2)
        inside = 1 - sstep(0.75, 1.04, r)
        theta = np.arctan2(v, u)
        shoe = sstep(0.66, 0.72, r) * (1 - sstep(0.93, 0.98, r)) * (1 - sstep(2.55, 2.75, np.abs(theta)))
        d = -depth * inside * (0.75 + 0.1 * ntile(LX, LY, 9, seed)) - 0.005 * shoe
        for k in (-1, 1):
            for a in (0.75, 1.25, 1.75, 2.2):
                d -= 0.003 * np.exp(-(((u / ra - math.cos(a * k) * 0.825) / 0.05) ** 2 + ((v / rb - math.sin(a * k) * 0.825) / 0.05) ** 2))
        frog = np.exp(-(((u + 0.018 * sc) / (0.03 * sc)) ** 2 + (v / (0.013 * sc + np.maximum(-u, 0) * 0.35)) ** 2))
        d += depth * 0.45 * frog * inside
        rim_n = 0.5 + 0.9 * np.clip(ntile(LX, LY, 7, seed * 0.51) + 0.5, 0, 1.4)
        return d + depth * 0.35 * np.exp(-((r - 1.14) / 0.14) ** 2) * rim_n, inside

    area_mud = float(MUD.sum()) * px * px
    n_target = int(area_mud * 14)
    log(f"[{name}] empreintes : ~{n_target}")
    n = tries = 0
    while n < n_target and tries < n_target * 30:
        tries += 1
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        i, j = min(int((cx - x0) / px), NX - 1), min(int((cy - y0) / px), NY - 1)
        if rng.random() > MUD[j, i]:
            continue
        near_track = abs(cx - float(track_x(np.array([cy]))[0])) < 1.0
        kind = "hoof" if (near_track and rng.random() < 0.55) or rng.random() < 0.15 else "boot"
        sc = rng.uniform(0.92, 1.1)
        w = win(cx, cy, (0.24 if kind == "boot" else 0.13) * sc)
        if w is None:
            continue
        sl, LX, LY = w
        ang = (math.pi / 2 + rng.normal(0, 0.35) + (math.pi if rng.random() < 0.5 else 0)) if near_track else rng.uniform(0, 2 * math.pi)
        old = rng.random() < 0.35
        dh, inside = print_profile(kind, LX, LY, ang, sc, rng.uniform(0.006, 0.018) if old else rng.uniform(0.014, 0.035), n * 7 + 3)
        if old:
            k = max(1, int(0.008 / px))
            dh = blur(dh, k)
        loc = H[sl]
        base = float(np.median(loc))
        H[sl] = lerp(loc, base + (loc - base) * 0.45, inside * 0.6) + dh
        FLOOR[sl] = np.maximum(FLOOR[sl], inside * (0.3 if old else 0.75))
        n += 1
    log(f"[{name}] {n} empreintes")

    # --- mottes arrachées ------------------------------------------------
    n_clods = int(area_mud * 180 * detail)
    for k in range(n_clods):
        r_ = float(np.clip(rng.lognormal(math.log(0.009), 0.6), max(0.003, px * 2.5), 0.05))
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        i, j = min(int((cx - x0) / px), NX - 1), min(int((cy - y0) / px), NY - 1)
        if rng.random() > MUD[j, i] * 0.6 + 0.4:
            continue
        w = win(cx, cy, r_ * 1.6)
        if w is None:
            continue
        sl, LX, LY = w
        a = rng.uniform(0, math.pi)
        ca, sa = math.cos(a), math.sin(a)
        el = rng.uniform(0.45, 1.0)
        u = (LX * ca + LY * sa) / r_
        v = (-LX * sa + LY * ca) / (r_ * el)
        rho = np.sqrt(u * u + v * v) * (1 + 0.35 * ntile(LX, LY, 0.35 / r_, k * 0.17))
        hgt = r_ * rng.uniform(0.25, 0.6)
        lump = hgt * np.clip(1 - rho ** 2, 0, 1) ** 0.6 * (1 + 0.25 * ntile(LX, LY, 1.3 / r_, k * 0.41))
        H[sl] += np.maximum(lump, 0)
        ALB[sl] *= (1 + np.clip(lump / hgt, 0, 1)[..., None] * 0.3)

    # --- cailloux ----------------------------------------------------------
    rmin = max(0.0012, px * 1.6)
    n_st = int((x1 - x0) * (y1 - y0) * 1500 * (0.0035 / rmin) ** 1.6)
    n_st = min(n_st, 90000)
    log(f"[{name}] cailloux : {n_st} (r ≥ {rmin * 1000:.1f} mm)")
    for k in range(n_st):
        r_ = float(np.clip(rng.lognormal(math.log(0.004), 0.75), 0.0012, 0.06))
        if r_ < rmin:
            continue
        cx, cy = rng.uniform(x0, x1), rng.uniform(y0, y1)
        w = win(cx, cy, r_ * 1.25)
        if w is None:
            continue
        sl, LX, LY = w
        a = rng.uniform(0, math.pi)
        ca, sa = math.cos(a), math.sin(a)
        el = rng.uniform(0.55, 1.0)
        u = (LX * ca + LY * sa) / r_
        v = (-LX * sa + LY * ca) / (r_ * el)
        rho = np.sqrt(u * u + v * v) * (1 + ntile(LX, LY, 0.25 / r_, k * 0.13) * 0.25)
        m = rho < 1
        if not m.any():
            continue
        loc = H[sl]
        hgt = r_ * rng.uniform(0.35, 0.8)
        top = float(loc[m].mean()) - hgt * rng.uniform(0.25, 0.75) + hgt * np.sqrt(np.clip(1 - rho ** 2.2, 0, 1)) * (1 + 0.12 * ntile(LX, LY, 0.6 / r_, k * 0.29))
        show = m & (top > loc)
        if not show.any():
            continue
        col = STONE_PAL[rng.choice(6, p=STONE_P)] * rng.uniform(0.8, 1.15)
        sc_ = col[None, None, :] * (0.85 + 0.3 * (ntile(LX, LY, 1.2 / r_, k * 0.7) * 0.5 + 0.5))[..., None]
        film = sstep(hgt * 0.35, 0.0, top - loc)[..., None]
        sc_ = lerp(sc_, ALB[sl] * 0.9, film * 0.85)
        H[sl] = np.where(show, top, loc)
        ALB[sl] = np.where(show[..., None], sc_, ALB[sl])
        ROUGH[sl] = np.where(show, lerp(0.55, 0.8, film[..., 0]), ROUGH[sl])
        STONE[sl] = np.where(show, 1, STONE[sl])

    # --- paille, brindilles, feuilles ---------------------------------
    def strand(cx, cy, ang, L, wdt, h, col, rough, curve, burial, seed):
        w = win(cx, cy, L * 0.55 + wdt)
        if w is None:
            return
        sl, LX, LY = w
        ca, sa = math.cos(ang), math.sin(ang)
        u = LX * ca + LY * sa
        v = -LX * sa + LY * ca - curve * (u / (L * 0.5)) ** 2 * L * 0.5
        t = np.abs(u) / (L * 0.5)
        ww = np.maximum(wdt * (1 - 0.35 * t ** 2), px * 0.6)
        m = (t < 1) & (np.abs(v) < ww)
        if not m.any():
            return
        prof = np.sqrt(np.clip(1 - (v / ww) ** 2, 0, 1))
        loc = H[sl]
        top = loc - h * np.clip(burial + 0.6 * ntile(LX, LY, 1.5 / L, seed), 0, 1) + h * prof
        show = m & (top > loc)
        if not show.any():
            return
        rot = sstep(0.2, 0.6, ntile(LX, LY, 4.0 / L, seed * 0.3))
        c = col[None, None, :] * lerp(1.0, 0.45, rot)[..., None]
        H[sl] = np.where(show, top, loc)
        ALB[sl] = np.where(show[..., None], c, ALB[sl])
        ROUGH[sl] = np.where(show, rough, ROUGH[sl])

    area = (x1 - x0) * (y1 - y0)
    if detail > 0.5:
        for k in range(int(area * 290)):
            col = np.array(rng.choice([[0.33, 0.25, 0.12], [0.24, 0.18, 0.09], [0.4, 0.33, 0.18], [0.16, 0.11, 0.06]]), F32) * rng.uniform(0.75, 1.1)
            strand(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, math.pi), rng.uniform(0.015, 0.09),
                   rng.uniform(0.0006, 0.0013), rng.uniform(0.0004, 0.0009), col, rng.uniform(0.55, 0.75),
                   rng.normal(0, 0.08), rng.uniform(0.1, 0.9), k * 0.37)
    for k in range(int(area * 8)):
        col = np.array(rng.choice([[0.08, 0.055, 0.035], [0.12, 0.09, 0.06], [0.06, 0.05, 0.045]]), F32)
        strand(rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(0, math.pi), rng.uniform(0.06, 0.24),
               rng.uniform(0.0018, 0.004), rng.uniform(0.0015, 0.0035), col, 0.8, rng.normal(0, 0.06), rng.uniform(0.2, 0.6), 500 + k * 0.41)

    # --- humidité de la boue ---------------------------------------------
    log(f"[{name}] humidité, eau, givre")
    sig = 0.05 / px
    low = np.clip((blur(H, sig) - H) / 0.01, 0, 1)
    WET = np.clip(0.35 * MUD + 0.5 * low * MUD + 0.45 * FLOOR + 0.5 * RUT, 0, 1)
    ALB = ALB * lerp(1.0, 0.6, WET * (1 - STONE))[..., None]
    ROUGH = lerp(ROUGH, 0.3, WET * 0.85)
    ROUGH = lerp(ROUGH, 0.2, FLOOR * 0.6)
    tops = np.clip((H - blur(H, 0.015 / px)) / 0.004, 0, 1)
    ALB *= (1 + 0.25 * tops * MUD)[..., None]
    del low

    # --- givre (le sol hors boue en est couvert) ------------------------
    #   cristaux sur les sommets et arêtes, creux plus sombres ; givre clairsemé sur les mottes de boue
    cav = np.clip((blur(H, 0.006 / px) - H) / 0.003, 0, 1)
    cov_n = fbm(X, Y, 2.0, 4, 131) * 0.25
    gr = fbm(X, Y, 420 if px < 0.003 else 120, 2, 141)
    # zone de givre : dégradé irrégulier (îlots de givre sur la boue, terre qui perce dans le givre)
    breakup = fbm(X, Y, 3.0, 4, 133) * 0.45 + fbm(X, Y, 22.0, 3, 135) * 0.25
    fz = sstep(0.05, 0.95, (1 - MUD) + breakup)
    frost_amt = fz * sstep(-0.3, 0.3, 0.15 + cov_n * 1.8 - cav * 1.4 + np.clip((H - blur(H, 0.01 / px)) / 0.002, -1, 1) * 0.35)
    del breakup
    frost_amt += (1 - fz) * sstep(0.35, 0.8, tops) * 0.6 * (1 - WET)
    frost_amt = np.clip(frost_amt * sstep(-0.25, 0.35, gr + 0.15), 0, 1) * (1 - STONE * 0.7)
    frost_col = lerp(np.array([0.42, 0.45, 0.49], F32), np.array([0.76, 0.78, 0.82], F32), (gr * 0.5 + 0.5)[..., None])
    ALB = lerp(ALB, frost_col, frost_amt[..., None])
    sparkle = sstep(0.55, 0.7, fbm(X, Y, 900 if px < 0.003 else 250, 1, 151))
    ROUGH = lerp(ROUGH, lerp(0.55, 0.12, sparkle), frost_amt)
    H += frost_amt * (0.0006 + 0.0008 * (gr * 0.5 + 0.5))              # épaisseur des cristaux
    del cav, cov_n, gr, sparkle, tops

    # --- eau stagnante, glace -----------------------------------------
    PZ = np.maximum(sstep(0.25, 0.4, P), sstep(0.3, 0.6, RUTW))
    WD = (LEVEL - H) * PZ
    WATER = sstep(0.0, 0.0008, WD)
    H = np.where(WD > 0, H + WD, H)
    wdepth = np.clip(WD / 0.015, 0, 1)
    del WD
    water_col = lerp(np.array([0.07, 0.055, 0.04], F32), np.array([0.018, 0.014, 0.01], F32), wdepth[..., None])
    ICE = WATER * sstep(0.3, 0.38, fbm(X, Y, 0.8, 3, 161))
    icr = 1 - sstep(0.0, 0.03, np.abs(fbm(X, Y, 25, 3, 171)))
    ifr = sstep(0.0, 0.5, fbm(X, Y, 90, 3, 173))
    ice_col = lerp(np.array([0.08, 0.085, 0.09], F32), np.array([0.5, 0.52, 0.55], F32), (ifr * 0.6 + icr * 0.4)[..., None])
    ALB = lerp(ALB, lerp(water_col, ice_col, ICE[..., None]), WATER[..., None])
    ROUGH = lerp(ROUGH, lerp(0.02, 0.12 + 0.3 * icr, ICE), WATER)
    H += ICE * (icr * 0.0003 + ifr * 0.0001)
    halo = np.clip(blur(WATER, 0.01 / px) * 1.6, 0, 1) * (1 - WATER)
    ALB *= lerp(1.0, 0.72, halo)[..., None]
    del icr, ifr, halo, wdepth, water_col, ice_col

    # --- AO de cavité dans l'albedo, normal map (espace objet) ----------
    ao = np.ones_like(H)
    for s_m, wt in ((0.002, 0.45), (0.008, 0.3), (0.03, 0.2)):
        ao -= wt * np.clip((blur(H, s_m / px) - H) / (s_m * 0.8), 0, 1)
    ALB *= lerp(0.7, 1.0, np.clip(ao, 0.25, 1))[..., None]
    del ao
    dx = np.gradient(H, px, axis=1)
    dy = np.gradient(H, px, axis=0)
    NRM = np.stack([-dx, -dy, np.ones_like(H)], -1)
    del dx, dy
    NRM /= np.linalg.norm(NRM, axis=-1, keepdims=True)
    del X, Y, M, P, RUT, RUTW, LEVEL, MUD, FLOOR, WET, STONE
    gc.collect()

    # --- écriture -------------------------------------------------------
    def save(arr, fname, colorspace, srgb=False):
        if arr.ndim == 2:
            arr = np.repeat(arr[..., None], 3, -1)
        a = np.clip(arr, 0, 1)
        if srgb:
            a = np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)
        rgba = np.empty((NY, NX, 4), F32)
        rgba[..., :3] = a
        rgba[..., 3] = 1
        img = bpy.data.images.new(fname, NX, NY, alpha=False)
        img.colorspace_settings.name = colorspace
        img.pixels.foreach_set(rgba.ravel())
        del rgba
        path = os.path.join(TEX, fname)
        img.filepath_raw = path
        img.file_format = "PNG" if fname.endswith(".png") else "JPEG"
        img.save(quality=92) if fname.endswith(".jpg") else img.save()
        bpy.data.images.remove(img)
        gc.collect()
        log(f"[{name}] écrit {fname} ({os.path.getsize(path) / 1e6:.1f} Mo)")
        return path

    paths = {
        "alb": save(ALB, f"{name}_albedo.jpg", "sRGB", srgb=True),
        "rgh": save(ROUGH, f"{name}_roughness.jpg", "Non-Color"),
        "nrm": save(NRM * 0.5 + 0.5, f"{name}_normal.png", "Non-Color"),
    }
    del ALB, ROUGH, NRM
    gc.collect()
    return H, gx, gy, paths


# ---------------------------------------------------------------------------
# Génération des deux grilles
# ---------------------------------------------------------------------------
NEAR = (-3.4, 3.4, 1.1, 7.5, 0.003 if PREVIEW else 0.001)
MID = (-11.0, 11.0, 1.1, 27.1, 0.012 if PREVIEW else 0.004)
H_mid, mgx, mgy, mid_paths = gen_surface("plan_moyen", *MID[:4], MID[4], 0.35)
gc.collect()
H_near, ngx, ngy, near_paths = gen_surface("premier_plan", *NEAR[:4], NEAR[4], 1.0)
gc.collect()

# ---------------------------------------------------------------------------
# Maillage en perspective
# ---------------------------------------------------------------------------
log("maillage")
NU = 700 if PREVIEW else 1500
NV = 1400 if PREVIEW else 3200
Y0, Y1 = 0.9, 320.0
ys = Y0 * (Y1 / Y0) ** np.linspace(0, 1, NV)
YY, UU = np.meshgrid(ys, np.linspace(-1, 1, NU), indexing="ij")
X = (UU * (1.2 + 0.95 * YY)).astype(F32)
Y = YY.astype(F32)
del YY, UU
M, P, RUT, RUTW = fields(X, Y)
H, _ = base_height(X, Y, M, P, RUT)


def sample_grid(G, gx, gy, X, Y):
    px = gx[1] - gx[0]
    fx = (X - gx[0]) / px
    fy = (Y - gy[0]) / px
    ok = (fx >= 0) & (fx < len(gx) - 1) & (fy >= 0) & (fy < len(gy) - 1)
    i0 = np.clip(np.floor(fx).astype(np.int64), 0, len(gx) - 2)
    j0 = np.clip(np.floor(fy).astype(np.int64), 0, len(gy) - 2)
    tx = np.clip(fx - i0, 0, 1).astype(F32)
    ty = np.clip(fy - j0, 0, 1).astype(F32)
    a = G[j0, i0] * (1 - tx) + G[j0, i0 + 1] * tx
    b = G[j0 + 1, i0] * (1 - tx) + G[j0 + 1, i0 + 1] * tx
    return np.where(ok, a * (1 - ty) + b * ty, 0).astype(F32)


def zone_weight(X, Y, x0, x1, y0, y1, m):
    return (sstep(x0, x0 + m, X) * sstep(x1, x1 - m, X) * sstep(y0, y0 + m * 0.3, Y) * sstep(y1, y1 - m, Y)).astype(F32)


W_MID = zone_weight(X, Y, *MID[:4], 2.0)
W_NEAR = zone_weight(X, Y, *NEAR[:4], 0.8)
H = lerp(H, sample_grid(H_mid, mgx, mgy, X, Y), W_MID)
H = lerp(H, sample_grid(H_near, ngx, ngy, X, Y), W_NEAR)
del H_mid, H_near
gc.collect()

verts = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1).astype(F32)
idx = np.arange(NU * NV).reshape(NV, NU)
quads = np.stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()], 1)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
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
for nm_, arr in (("mud", np.maximum(M, RUT * 0.9)), ("puddle", P), ("w_mid", W_MID), ("w_near", W_NEAR)):
    at = me.attributes.new(nm_, "FLOAT", "POINT")
    at.data.foreach_set("value", arr.ravel().astype(F32))
ground = bpy.data.objects.new("Champ", me)
scene.collection.objects.link(ground)
del verts, quads, idx, X, Y, H, M, P, RUT, RUTW
gc.collect()

# ---------------------------------------------------------------------------
# Matériau : textures projetées (premier plan, plan moyen) + procédural au loin
# ---------------------------------------------------------------------------
log("matériau")
mat = bpy.data.materials.new("Sol_Boue_Givre")
if mat.node_tree is None:
    mat.use_nodes = True
nt = mat.node_tree
nt.nodes.clear()
N, L = nt.nodes, nt.links
out = N.new("ShaderNodeOutputMaterial")
tco = N.new("ShaderNodeTexCoord").outputs["Object"]


def attr(name):
    a = N.new("ShaderNodeAttribute")
    a.attribute_name = name
    a.attribute_type = "GEOMETRY"
    return a.outputs["Fac"]


def proj(x0, x1, y0, y1):
    mp = N.new("ShaderNodeMapping")
    mp.vector_type = "POINT"
    L.new(tco, mp.inputs["Vector"])
    mp.inputs["Location"].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0)
    mp.inputs["Scale"].default_value = (1 / (x1 - x0), 1 / (y1 - y0), 1)
    return mp.outputs["Vector"]


def img(path, cs, vec):
    t = N.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(path)
    t.image.colorspace_settings.name = cs
    t.extension = "EXTEND"
    t.interpolation = "Linear"
    L.new(vec, t.inputs["Vector"])
    return t.outputs["Color"]


def mix(f, a, b, dtype="RGBA"):
    m = N.new("ShaderNodeMix")
    m.data_type = dtype
    key = {"RGBA": "Color", "VECTOR": "Vector", "FLOAT": "Float"}[dtype]
    L.new(f, next(s for s in m.inputs if s.identifier == "Factor_Float"))
    for k, v in (("A_" + key, a), ("B_" + key, b)):
        s = next(s for s in m.inputs if s.identifier == k)
        if isinstance(v, bpy.types.NodeSocket):
            L.new(v, s)
        else:
            s.default_value = v
    return next(s for s in m.outputs if s.identifier == "Result_" + key)


def to_normal(col):
    vm = N.new("ShaderNodeVectorMath")
    vm.operation = "MULTIPLY_ADD"
    L.new(col, vm.inputs[0])
    vm.inputs[1].default_value = (2, 2, 2)
    vm.inputs[2].default_value = (-1, -1, -1)
    return vm.outputs[0]


vn, vm_ = proj(*NEAR[:4]), proj(*MID[:4])
w_near, w_mid, a_mud = attr("w_near"), attr("w_mid"), attr("mud")
# procédural lointain : sol gelé givré / boue
nz = N.new("ShaderNodeTexNoise")
L.new(tco, nz.inputs["Vector"])
nz.inputs["Scale"].default_value = 6.0
nz.inputs["Detail"].default_value = 8
rp = N.new("ShaderNodeValToRGB")
L.new(nz.outputs["Fac"], rp.inputs["Fac"])
rp.color_ramp.elements[0].color = (0.2, 0.2, 0.21, 1)
rp.color_ramp.elements[1].color = (0.62, 0.64, 0.68, 1)
far_col = mix(a_mud, rp.outputs["Color"], (0.12, 0.09, 0.06, 1))
col = mix(w_mid, far_col, img(mid_paths["alb"], "sRGB", vm_))
col = mix(w_near, col, img(near_paths["alb"], "sRGB", vn))
rgh = mix(w_mid, 0.7, img(mid_paths["rgh"], "Non-Color", vm_), "FLOAT")
rgh = mix(w_near, rgh, img(near_paths["rgh"], "Non-Color", vn), "FLOAT")
geo_n = N.new("ShaderNodeNewGeometry").outputs["Normal"]
n_mid = to_normal(img(mid_paths["nrm"], "Non-Color", vm_))
n_near = to_normal(img(near_paths["nrm"], "Non-Color", vn))
nrm = mix(w_mid, geo_n, n_mid, "VECTOR")
nrm = mix(w_near, nrm, n_near, "VECTOR")
nnorm = N.new("ShaderNodeVectorMath")
nnorm.operation = "NORMALIZE"
L.new(nrm, nnorm.inputs[0])
bs = N.new("ShaderNodeBsdfPrincipled")
L.new(col, bs.inputs["Base Color"])
L.new(rgh, bs.inputs["Roughness"])
L.new(nnorm.outputs[0], bs.inputs["Normal"])
L.new(bs.outputs[0], out.inputs["Surface"])
me.materials.append(mat)

# ---------------------------------------------------------------------------
# Lumière, brume, caméra (identiques à la scène de référence)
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

import bmesh  # noqa: E402
from mathutils import Matrix  # noqa: E402
fog = bpy.data.materials.new("Brume")
if fog.node_tree is None:
    fog.use_nodes = True
fn = fog.node_tree
fn.nodes.clear()
fv = fn.nodes.new("ShaderNodeVolumePrincipled")
fv.inputs["Color"].default_value = (0.78, 0.81, 0.86, 1)
fv.inputs["Density"].default_value = 0.007
fo = fn.nodes.new("ShaderNodeOutputMaterial")
fn.links.new(fv.outputs[0], fo.inputs["Volume"])
bm_ = bmesh.new()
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
cam.location = (0.0, 0.0, 1.0)
cam.rotation_euler = (Vector((0.0, 3.8, 0.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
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
scene.render.filepath = RENDER

bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
log("blend sauvegardé :", BLEND)
