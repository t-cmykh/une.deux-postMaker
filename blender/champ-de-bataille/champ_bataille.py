"""
Champ de bataille médiéval — sol boueux avec plaques de neige.

Scène 100 % procédurale (aucune texture externe) construite avec l'API Python
de Blender (testé avec Blender 5.2 LTS / module `bpy`).

Usage :
    blender -b -P champ_bataille.py -- [--preview] [--no-render]
    # ou avec le module pip :  python champ_bataille.py [--preview]

Contenu :
  * terrain 30 x 30 m, maillage 1201 x 1201 (pas de 2,5 cm) : relief fBm,
    deux paires d'ornières de charrette avec bourrelets, cuvettes piétinées,
    ~2 500 empreintes de bottes et de sabots, flaques d'eau à niveau plat
    (certaines gelées et craquelées), couche de neige lissée sur les zones
    peu piétinées, neige sale/fondue dans les empreintes ;
  * shaders : boue (variations argile/terre, paille, gravillons, humidité),
    eau, glace craquelée, neige (subsurface, neige souillée) ;
  * accessoires de bataille : flèches plantées (une volée), flèches brisées,
    épée fichée en terre, lance brisée, boucliers ronds peints, chapeau de
    fer rouillé, roue de charrette cassée, planches, pierres, touffes d'herbe
    morte ;
  * éclairage hivernal couvert + soleil rasant, deux caméras.
"""
import math
import os
import sys

import bpy  # doit précéder bmesh avec le module pip
import bmesh
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
PREVIEW = "--preview" in ARGS
NO_RENDER = "--no-render" in ARGS
OUT_DIR = os.path.dirname(os.path.abspath(__file__))

rng = np.random.default_rng(1347)

# ---------------------------------------------------------------------------
# Scène vierge
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.name = "ChampDeBataille"

# ---------------------------------------------------------------------------
# Bruit procédural (numpy)
# ---------------------------------------------------------------------------
_LATTICES = {}


def _lattice(seed):
    if seed not in _LATTICES:
        _LATTICES[seed] = np.random.default_rng(seed).random((256, 256))
    return _LATTICES[seed]


def value_noise(X, Y, freq, seed):
    G = _lattice(seed)
    off = np.random.default_rng(seed + 999).random(2) * 256
    x = X * freq + off[0]
    y = Y * freq + off[1]
    xi = np.floor(x).astype(np.int64)
    yi = np.floor(y).astype(np.int64)
    xf = x - xi
    yf = y - yi
    u = xf * xf * xf * (xf * (xf * 6 - 15) + 10)
    v = yf * yf * yf * (yf * (yf * 6 - 15) + 10)
    x0, x1 = xi & 255, (xi + 1) & 255
    y0, y1 = yi & 255, (yi + 1) & 255
    a = G[y0, x0] + (G[y0, x1] - G[y0, x0]) * u
    b = G[y1, x0] + (G[y1, x1] - G[y1, x0]) * u
    return (a + (b - a) * v) * 2.0 - 1.0


def fbm(X, Y, freq, octaves, seed, gain=0.5, lac=2.03):
    out = np.zeros_like(X)
    amp, norm = 1.0, 0.0
    for o in range(octaves):
        out += amp * value_noise(X, Y, freq * lac ** o, seed + o * 17)
        norm += amp
        amp *= gain
    return out / norm


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def box_blur(A, r):
    """Flou ~gaussien (3 passes de flou boîte), r en cellules."""
    r = max(1, int(r))
    out = A
    for _ in range(3):
        for axis in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (r + 1, r)
            P = np.pad(out, pad, mode="edge")
            C = np.cumsum(P, axis=axis)
            if axis == 0:
                out = (C[2 * r + 1:, :] - C[:-2 * r - 1, :]) / (2 * r + 1)
            else:
                out = (C[:, 2 * r + 1:] - C[:, :-2 * r - 1]) / (2 * r + 1)
    return out


# ---------------------------------------------------------------------------
# Terrain : champ de hauteur
# ---------------------------------------------------------------------------
SIZE = 30.0
N = 601 if PREVIEW else 1201
xs = np.linspace(-SIZE / 2, SIZE / 2, N)
DX = xs[1] - xs[0]
X, Y = np.meshgrid(xs, xs)  # H[j, i] -> (xs[i], xs[j])


def cells(m):
    return m / DX


print("[terrain] relief de base")
# Distorsion de domaine pour un relief organique
wx = fbm(X, Y, 0.15, 3, 11) * 2.5
wy = fbm(X, Y, 0.15, 3, 23) * 2.5
H = fbm(X + wx, Y + wy, 0.08, 4, 31) * 0.45          # ondulations du champ
H += fbm(X + wx * 0.3, Y, 0.6, 5, 41) * 0.06           # mottes
H += fbm(X, Y, 3.0, 5, 53, gain=0.55) * 0.012          # grain de la boue

# --- Ornières de charrette -------------------------------------------------
print("[terrain] ornières")
traffic = np.zeros_like(H)


def cart_track(X, Y, ang, offset, wobble_seed, depth=0.11):
    """Deux ornières parallèles le long d'un chemin sinueux."""
    ca, sa = math.cos(ang), math.sin(ang)
    s = X * ca + Y * sa           # abscisse le long du chemin
    t = -X * sa + Y * ca - offset  # écart latéral
    centre = 0.9 * np.sin(s * 0.16 + wobble_seed) + 0.25 * np.sin(s * 0.53 + 2 * wobble_seed)
    t = t - centre
    t = t + fbm(X, Y, 1.5, 3, int(wobble_seed * 100)) * 0.03  # tracé irrégulier
    var = 0.75 + 0.45 * fbm(X, Y, 0.35, 3, int(wobble_seed * 100) + 7)
    h = np.zeros_like(X)
    for side in (-0.78, 0.78):
        d = t - side
        w = 0.13 * (0.85 + 0.3 * fbm(X, Y, 0.8, 2, int(wobble_seed * 100) + 3))
        h += -depth * var * np.exp(-(d / w) ** 2)
        h += 0.045 * var * np.exp(-((np.abs(d) - w * 1.9) / (w * 0.8)) ** 2)  # bourrelets
    # le milieu du chemin est piétiné par les chevaux : légèrement creusé
    h += -0.03 * np.exp(-(t / 0.5) ** 2)
    tr = np.exp(-(t / 1.6) ** 2)
    return h, tr, s, t


h1, tr1, s1, t1 = cart_track(X, Y, math.radians(84), 0.0, 0.7)
h2, tr2, s2, t2 = cart_track(X, Y, math.radians(28), 2.5, 2.1, depth=0.07)
fade2 = smoothstep(-14, -4, s2) * (1 - smoothstep(6, 13, s2))  # piste secondaire partielle
H += h1 + h2 * fade2
traffic += tr1 + 0.7 * tr2 * fade2

# --- Cuvettes piétinées (zones de mêlée) ----------------------------------
print("[terrain] zones de mêlée")
melee = [(-1.2, 0.8, 2.2), (2.4, -1.6, 1.6), (-3.5, 3.8, 1.9), (0.8, 4.2, 1.4), (3.8, 2.6, 1.2)]
for cx, cy, r in melee:
    d2 = ((X - cx) ** 2 + (Y - cy) ** 2) / r ** 2
    H += -0.09 * np.exp(-d2 * 1.6) * (0.8 + 0.4 * fbm(X, Y, 1.2, 3, 77))
    traffic += 0.9 * np.exp(-d2)

# --- Empreintes ---------------------------------------------------------------
print("[terrain] empreintes")
P = np.zeros_like(H)   # creux (min)
R = np.zeros_like(H)   # rebords (max)
M = np.zeros_like(H)   # masque empreintes


def stamp(cx, cy, ang, kind, depth, scale=1.0):
    rad = 0.22 * scale
    i0 = int((cx - rad + SIZE / 2) / DX)
    i1 = int((cx + rad + SIZE / 2) / DX) + 2
    j0 = int((cy - rad + SIZE / 2) / DX)
    j1 = int((cy + rad + SIZE / 2) / DX) + 2
    if i0 < 0 or j0 < 0 or i1 >= N or j1 >= N:
        return
    sx = X[j0:j1, i0:i1] - cx
    sy = Y[j0:j1, i0:i1] - cy
    ca, sa = math.cos(ang), math.sin(ang)
    u = sx * ca + sy * sa
    v = -sx * sa + sy * ca
    if kind == "boot":
        L = 0.14 * scale
        W = 0.052 * scale * np.where(u < -0.02 * scale, 0.82, 1.0)  # talon plus étroit
        r = ((np.abs(u) / L) ** 4 + (np.abs(v) / W) ** 4) ** 0.25
        prof = 1 - smoothstep(0.72, 1.0, r)
        # cambrure : moins profond au milieu de la semelle
        prof *= 1 - 0.35 * np.exp(-((u + 0.01 * scale) / (0.035 * scale)) ** 2)
    else:  # sabot
        r = np.sqrt((u / (0.068 * scale)) ** 2 + (v / (0.062 * scale)) ** 2)
        prof = 1 - smoothstep(0.75, 1.0, r)
        # fourchette surélevée au centre, ouverte à l'arrière
        frog = np.exp(-(((u + 0.022 * scale) / (0.03 * scale)) ** 2 + (v / (0.018 * scale)) ** 2))
        prof *= 1 - 0.55 * frog
    d = -depth * prof * (0.75 + 0.5 * value_noise(sx, sy, 22.0, 401))
    rim = depth * 0.28 * np.exp(-((r - 1.2) / 0.22) ** 2) * (0.6 + 0.8 * value_noise(sx, sy, 15.0, 403) ** 2)
    P[j0:j1, i0:i1] = np.minimum(P[j0:j1, i0:i1], d)
    R[j0:j1, i0:i1] = np.maximum(R[j0:j1, i0:i1], rim)
    M[j0:j1, i0:i1] = np.maximum(M[j0:j1, i0:i1], 1 - smoothstep(0.85, 1.25, r))


n_boots = 0
# Colonnes de soldats marchant globalement le long du chemin
for k in range(110):
    x = rng.uniform(-8, 8)
    y = rng.uniform(-10, 6)
    heading = math.radians(84) + rng.normal(0, 0.35) + (math.pi if rng.random() < 0.3 else 0)
    steps = rng.integers(8, 26)
    stride = rng.uniform(0.62, 0.8)
    sc = rng.uniform(0.9, 1.12)
    side = 1
    for st in range(steps):
        heading += rng.normal(0, 0.07)
        x += math.cos(heading) * stride * 0.5
        y += math.sin(heading) * stride * 0.5
        px = x - math.sin(heading) * 0.1 * side
        py = y + math.cos(heading) * 0.1 * side
        stamp(px, py, heading + side * -0.12 + rng.normal(0, 0.05), "boot",
              rng.uniform(0.022, 0.045), sc)
        side = -side
        n_boots += 1

# Piétinement chaotique dans les mêlées
for cx, cy, r in melee:
    for _ in range(int(220 * r)):
        a = rng.uniform(0, 2 * math.pi)
        d = abs(rng.normal(0, r * 0.55))
        stamp(cx + math.cos(a) * d, cy + math.sin(a) * d, rng.uniform(0, 2 * math.pi), "boot",
              rng.uniform(0.02, 0.05), rng.uniform(0.9, 1.15))
        n_boots += 1

# Chevaux le long des ornières
n_hooves = 0
for k in range(5):
    lateral = rng.uniform(-0.45, 0.45)
    s = rng.uniform(-13, -9)
    while s < 13:
        s += rng.uniform(0.55, 0.75)
        ang = math.radians(84)
        ca, sa = math.cos(ang), math.sin(ang)
        tc = 0.9 * math.sin(s * 0.16 + 0.7) + 0.25 * math.sin(s * 0.53 + 1.4) + lateral
        for foot in (-0.16, 0.16):
            ss = s + rng.normal(0, 0.05)
            tt = tc + foot + rng.normal(0, 0.03)
            px = ss * ca - tt * sa
            py = ss * sa + tt * ca
            stamp(px, py, ang + rng.normal(0, 0.15), "hoof", rng.uniform(0.04, 0.07), rng.uniform(0.95, 1.1))
            n_hooves += 1
print(f"[terrain] {n_boots} bottes, {n_hooves} sabots")

print_density = box_blur(M, cells(0.35))
traffic += print_density * 1.5

# Boue retournée : mottes et arêtes vives là où ça a piétiné
churn = np.clip(traffic, 0, 1)
ridged = 1 - np.abs(fbm(X + wy * 0.2, Y, 5.0, 3, 61))
ridged2 = 1 - np.abs(fbm(X, Y - wx * 0.2, 11.0, 2, 67))
H += (ridged ** 3 * 0.035 + ridged2 ** 3 * 0.012) * (0.35 + 0.65 * churn)
H += fbm(X, Y, 14.0, 2, 71) * 0.006

# ---------------------------------------------------------------------------
# Neige
# ---------------------------------------------------------------------------
print("[terrain] neige")
H_blur1 = box_blur(H, cells(1.0))
ridge = H - H_blur1
n_snow = fbm(X, Y, 0.22, 5, 101)
n_snow2 = fbm(X, Y, 1.1, 4, 131)
snow_raw = 0.72 + 0.85 * n_snow + 0.25 * n_snow2 + 5.0 * ridge - 0.8 * np.clip(traffic, 0, 1.3)
snow = smoothstep(0.28, 0.62, snow_raw)
snow = box_blur(snow, cells(0.06))

thick = (0.035 + 0.05 * smoothstep(0.4, 1.2, snow_raw)) * (0.8 + 0.4 * fbm(X, Y, 0.9, 3, 151))
H_smooth = box_blur(H, cells(0.12))
H = H * (1 - snow * 0.7) + H_smooth * snow * 0.7 + snow * thick
H += fbm(X, Y, 1.8, 4, 171) * 0.012 * snow   # congères douces

# Les empreintes marquent la neige comme la boue
H += P + R * (1 - M)
# Dans la neige, les empreintes sont tassées et souillées
snow_attr = np.clip(snow * (1 - 0.55 * M * (0.6 + 0.4 * fbm(X, Y, 4, 2, 191))), 0, 1)

# ---------------------------------------------------------------------------
# Flaques à niveau plat
# ---------------------------------------------------------------------------
print("[terrain] flaques")
level = box_blur(H, cells(0.9)) - 0.006
water_zone = smoothstep(-0.25, 0.15, fbm(X, Y, 0.3, 3, 211))  # pas d'eau partout
can_pool = water_zone * (1 - smoothstep(0.15, 0.4, snow_attr))
depth_w = (level - H) * can_pool
puddle = smoothstep(0.0, 0.004, depth_w)
H = np.where(depth_w > 0, H + depth_w, H)

wet = np.clip(0.25 + 0.6 * np.clip(traffic, 0, 1) + 8.0 * np.clip(H_blur1 - H, 0, 0.1), 0, 1)
wet = box_blur(np.maximum(wet, puddle), cells(0.08)) * (1 - snow_attr * 0.85)

# Atténue le relief vers les bords pour éviter un bord découpé dans le champ
edge = smoothstep(SIZE / 2 - 0.5, SIZE / 2 - 4, np.maximum(np.abs(X), np.abs(Y)))
H = H * edge + box_blur(H, cells(1.5)) * (1 - edge)

# ---------------------------------------------------------------------------
# Maillage du terrain
# ---------------------------------------------------------------------------
print("[terrain] maillage")
verts = np.column_stack([X.ravel(), Y.ravel(), H.ravel()]).astype(np.float32)
idx = np.arange(N * N).reshape(N, N)
quads = np.column_stack([idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(),
                         idx[1:, 1:].ravel(), idx[1:, :-1].ravel()])
me = bpy.data.meshes.new("Terrain")
me.vertices.add(len(verts))
me.vertices.foreach_set("co", verts.ravel())
nq = len(quads)
me.loops.add(nq * 4)
me.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
me.polygons.add(nq)
me.polygons.foreach_set("loop_start", (np.arange(nq) * 4).astype(np.int32))
me.update(calc_edges=True)
me.validate()
me.polygons.foreach_set("use_smooth", np.ones(nq, dtype=bool))
for name, arr in (("snow", snow_attr), ("wet", wet), ("puddle", puddle),
                  ("traffic", np.clip(traffic, 0, 1)), ("prints", M)):
    at = me.attributes.new(name, "FLOAT", "POINT")
    at.data.foreach_set("value", arr.ravel().astype(np.float32))
terrain = bpy.data.objects.new("Terrain", me)
scene.collection.objects.link(terrain)


def ground_z(x, y):
    fx = (x + SIZE / 2) / DX
    fy = (y + SIZE / 2) / DX
    i = int(np.clip(math.floor(fx), 0, N - 2))
    j = int(np.clip(math.floor(fy), 0, N - 2))
    tx, ty = fx - i, fy - j
    a = H[j, i] * (1 - tx) + H[j, i + 1] * tx
    b = H[j + 1, i] * (1 - tx) + H[j + 1, i + 1] * tx
    return float(a * (1 - ty) + b * ty)


def field_at(F, x, y):
    i = int(np.clip(round((x + SIZE / 2) / DX), 0, N - 1))
    j = int(np.clip(round((y + SIZE / 2) / DX), 0, N - 1))
    return float(F[j, i])


# ---------------------------------------------------------------------------
# Aides pour les nœuds de shader
# ---------------------------------------------------------------------------
def new_mat(name):
    m = bpy.data.materials.new(name)
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    out.location = (1200, 0)
    return m, nt, out


def node(nt, kind, loc=(0, 0), **props):
    n = nt.nodes.new(kind)
    n.location = loc
    for k, v in props.items():
        setattr(n, k, v)
    return n


def inp(n, key):
    """Entrée par nom ou identifiant (gère les nœuds Mix multi-types)."""
    for s in n.inputs:
        if s.identifier == key and s.enabled:
            return s
    for s in n.inputs:
        if s.identifier == key:
            return s
    return n.inputs[key]


def outp(n, key):
    for s in n.outputs:
        if s.identifier == key and s.enabled:
            return s
    for s in n.outputs:
        if s.identifier == key:
            return s
    return n.outputs[key]


def link(nt, a, b):
    nt.links.new(a, b)


def setv(n, key, val):
    sock = inp(n, key)
    if isinstance(val, tuple) and len(val) == 3 and len(sock.default_value) == 4:
        val = (*val, 1.0)
    sock.default_value = val


def mix_rgb(nt, fac, a, b, loc=(0, 0), blend="MIX"):
    m = node(nt, "ShaderNodeMix", loc, data_type="RGBA", blend_type=blend)
    for key, val in (("Factor_Float", fac), ("A_Color", a), ("B_Color", b)):
        if isinstance(val, bpy.types.NodeSocket):
            link(nt, val, inp(m, key))
        else:
            setv(m, key, val)
    return outp(m, "Result_Color")


def mix_f(nt, fac, a, b, loc=(0, 0)):
    m = node(nt, "ShaderNodeMix", loc, data_type="FLOAT")
    for key, val in (("Factor_Float", fac), ("A_Float", a), ("B_Float", b)):
        if isinstance(val, bpy.types.NodeSocket):
            link(nt, val, inp(m, key))
        else:
            setv(m, key, val)
    return outp(m, "Result_Float")


def math_n(nt, op, a, b=0.0, loc=(0, 0), clamp=False):
    m = node(nt, "ShaderNodeMath", loc, operation=op, use_clamp=clamp)
    for i, val in enumerate((a, b)):
        if isinstance(val, bpy.types.NodeSocket):
            link(nt, val, m.inputs[i])
        else:
            m.inputs[i].default_value = val
    return m.outputs[0]


def map_range(nt, val, fmin, fmax, tmin=0.0, tmax=1.0, loc=(0, 0), smooth=True):
    m = node(nt, "ShaderNodeMapRange", loc, interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
    link(nt, val, m.inputs["Value"])
    m.inputs["From Min"].default_value = fmin
    m.inputs["From Max"].default_value = fmax
    m.inputs["To Min"].default_value = tmin
    m.inputs["To Max"].default_value = tmax
    return m.outputs["Result"]


def noise(nt, vec, scale, detail=6.0, rough=0.55, distortion=0.0, loc=(0, 0)):
    n = node(nt, "ShaderNodeTexNoise", loc)
    if vec is not None:
        link(nt, vec, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    n.inputs["Distortion"].default_value = distortion
    return n


def voronoi(nt, vec, scale, feature="F1", loc=(0, 0), randomness=1.0):
    n = node(nt, "ShaderNodeTexVoronoi", loc, feature=feature)
    if vec is not None:
        link(nt, vec, n.inputs["Vector"])
    n.inputs["Scale"].default_value = scale
    n.inputs["Randomness"].default_value = randomness
    return n


def ramp(nt, fac, stops, loc=(0, 0)):
    r = node(nt, "ShaderNodeValToRGB", loc)
    link(nt, fac, r.inputs["Fac"])
    els = r.color_ramp.elements
    while len(els) > 1:
        els.remove(els[-1])
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    for pos, col in stops[1:]:
        e = els.new(pos)
        e.color = (*col, 1)
    return r.outputs["Color"]


def attr(nt, name, loc=(0, 0)):
    a = node(nt, "ShaderNodeAttribute", loc, attribute_name=name, attribute_type="GEOMETRY")
    return a.outputs["Fac"]


def bsdf(nt, loc=(0, 0), **vals):
    b = node(nt, "ShaderNodeBsdfPrincipled", loc)
    for k, v in vals.items():
        key = k.replace("_", " ")
        if isinstance(v, bpy.types.NodeSocket):
            link(nt, v, b.inputs[key])
        else:
            if isinstance(v, tuple) and len(v) == 3 and key == "Base Color":
                v = (*v, 1.0)
            b.inputs[key].default_value = v
    return b


def bump(nt, height, strength, distance, normal=None, loc=(0, 0)):
    b = node(nt, "ShaderNodeBump", loc)
    link(nt, height, b.inputs["Height"])
    if isinstance(strength, bpy.types.NodeSocket):
        link(nt, strength, b.inputs["Strength"])
    else:
        b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = distance
    if normal is not None:
        link(nt, normal, b.inputs["Normal"])
    return b.outputs["Normal"]


# ---------------------------------------------------------------------------
# Matériau du sol : boue / eau / glace / neige
# ---------------------------------------------------------------------------
print("[shaders] sol")
mat_ground, nt, out = new_mat("Sol_Boue_Neige")
tc = node(nt, "ShaderNodeTexCoord", (-2400, 0)).outputs["Object"]
warp = noise(nt, tc, 0.7, 3, 0.5, loc=(-2200, 300)).outputs["Color"]
warped = node(nt, "ShaderNodeVectorMath", (-2000, 200), operation="MULTIPLY_ADD")
link(nt, warp, warped.inputs[0])
warped.inputs[1].default_value = (0.6, 0.6, 0.6)
link(nt, tc, warped.inputs[2])
wv = warped.outputs[0]

a_snow = attr(nt, "snow", (-2200, -600))
a_wet = attr(nt, "wet", (-2200, -700))
a_pud = attr(nt, "puddle", (-2200, -800))
a_trf = attr(nt, "traffic", (-2200, -900))
a_prt = attr(nt, "prints", (-2200, -1000))

# --- couleur de la boue ---
n_big = noise(nt, wv, 0.9, 8, 0.6, loc=(-1800, 600)).outputs["Fac"]
n_mid = noise(nt, wv, 6.0, 10, 0.62, loc=(-1800, 400)).outputs["Fac"]
n_fine = noise(nt, tc, 45.0, 8, 0.7, loc=(-1800, 200)).outputs["Fac"]
mud_base = ramp(nt, n_big, [(0.30, (0.020, 0.011, 0.005)), (0.50, (0.045, 0.024, 0.011)),
                            (0.68, (0.085, 0.048, 0.022)), (0.85, (0.13, 0.078, 0.038))], (-1500, 600))
# argile plus claire sur les bourrelets et mottes sèches (moins de trafic)
clay = ramp(nt, n_mid, [(0.35, (0.05, 0.028, 0.013)), (0.65, (0.15, 0.092, 0.045))], (-1500, 400))
dry = math_n(nt, "SUBTRACT", 1.0, a_wet, (-1500, 200), clamp=True)
mud_col = mix_rgb(nt, math_n(nt, "MULTIPLY", dry, 0.6, (-1300, 250)), mud_base, clay, (-1150, 500))
# gravillons
vor = voronoi(nt, wv, 70.0, loc=(-1800, -50))
peb_mask = map_range(nt, noise(nt, tc, 3.0, 3, 0.5, loc=(-1800, -250)).outputs["Fac"], 0.5, 0.62, loc=(-1550, -250))
peb = math_n(nt, "MULTIPLY", map_range(nt, vor.outputs["Distance"], 0.32, 0.05, loc=(-1550, -50)), peb_mask, (-1350, -100))
peb_col = ramp(nt, outp(vor, "Color") if "Color" in vor.outputs else vor.outputs[1],
               [(0.0, (0.10, 0.095, 0.09)), (1.0, (0.30, 0.28, 0.25))], (-1350, -300))
mud_col = mix_rgb(nt, math_n(nt, "MULTIPLY", peb, dry, (-1100, -100)), mud_col, peb_col, (-950, 400))
# brins de paille / herbe écrasée dans la boue
straw_vec = node(nt, "ShaderNodeMapping", (-1800, -500))
link(nt, wv, straw_vec.inputs["Vector"])
straw_vec.inputs["Scale"].default_value = (1.0, 9.0, 1.0)
straw_vec.inputs["Rotation"].default_value = (0, 0, 0.6)
straw_n = noise(nt, straw_vec.outputs["Vector"], 14.0, 4, 0.5, loc=(-1600, -500)).outputs["Fac"]
straw_m = math_n(nt, "MULTIPLY", map_range(nt, straw_n, 0.66, 0.72, loc=(-1400, -500)),
                 map_range(nt, noise(nt, tc, 1.5, 2, 0.5, loc=(-1600, -700)).outputs["Fac"], 0.5, 0.6, loc=(-1400, -700)),
                 (-1200, -550))
mud_col = mix_rgb(nt, math_n(nt, "MULTIPLY", straw_m, 0.8, (-1050, -550)), mud_col, (0.24, 0.18, 0.09), (-800, 300))
# humidité : assombrit
wet_dark = mix_rgb(nt, a_wet, (1, 1, 1), (0.55, 0.45, 0.38), (-800, 100))
mud_col = mix_rgb(nt, 1.0, mud_col, wet_dark, (-650, 300), blend="MULTIPLY")

# --- eau et glace ---
n_ice = noise(nt, tc, 0.45, 3, 0.5, loc=(-1100, -900)).outputs["Fac"]
ice = math_n(nt, "MULTIPLY", a_pud, map_range(nt, n_ice, 0.6, 0.64, loc=(-900, -900)), (-700, -900))
crack_v = voronoi(nt, wv, 9.0, "DISTANCE_TO_EDGE", (-1100, -1100))
cracks = map_range(nt, crack_v.outputs["Distance"], 0.012, 0.0, loc=(-900, -1100))
frost = map_range(nt, noise(nt, tc, 18.0, 6, 0.6, loc=(-1100, -1300)).outputs["Fac"], 0.45, 0.75, loc=(-900, -1300))
ice_col = mix_rgb(nt, frost, (0.06, 0.065, 0.07), (0.32, 0.34, 0.36), (-700, -1100))
ice_col = mix_rgb(nt, math_n(nt, "MULTIPLY", cracks, 0.6, (-700, -1200)), ice_col, (0.6, 0.62, 0.64), (-550, -1100))
water_col = mix_rgb(nt, map_range(nt, n_fine, 0.4, 0.6, loc=(-700, -700)), (0.012, 0.008, 0.004), (0.04, 0.024, 0.01), (-550, -700))
liquid_col = mix_rgb(nt, ice, water_col, ice_col, (-400, -800))
liquid_rough = mix_f(nt, ice, 0.015, mix_f(nt, cracks, 0.12, 0.6, (-550, -1300)), (-400, -1000))

ground_col = mix_rgb(nt, a_pud, mud_col, liquid_col, (-250, 300))
mud_rough = mix_f(nt, a_wet, map_range(nt, n_mid, 0.3, 0.7, 0.82, 0.97, (-800, -200)), 0.5, (-600, -200))
mud_rough = mix_f(nt, math_n(nt, "MULTIPLY", peb, 0.5, (-500, -300)), mud_rough, 0.55, (-400, -250))
ground_rough = mix_f(nt, a_pud, mud_rough, liquid_rough, (-250, -100))

# relief fin (désactivé sur les flaques, adouci par la neige)
h_mud = math_n(nt, "ADD", math_n(nt, "MULTIPLY", n_fine, 0.5, (-1100, -1500)),
               math_n(nt, "MULTIPLY", peb, 0.6, (-1100, -1600)), (-900, -1550))
h_mud = math_n(nt, "ADD", h_mud, math_n(nt, "MULTIPLY", n_mid, 0.6, (-900, -1700)), (-750, -1600))
h_mud = math_n(nt, "ADD", h_mud, math_n(nt, "MULTIPLY", straw_m, 0.15, (-750, -1750)), (-600, -1650))
bump_str = math_n(nt, "MULTIPLY", math_n(nt, "SUBTRACT", 1.0, a_pud, (-600, -1850), clamp=True), 0.8, (-450, -1850))
mud_normal = bump(nt, h_mud, bump_str, 0.02, loc=(-250, -1600))
# vaguelettes très légères sur l'eau libre
ripple = noise(nt, tc, 9.0, 3, 0.5, loc=(-600, -2050)).outputs["Fac"]
rip_str = math_n(nt, "MULTIPLY", math_n(nt, "MULTIPLY", a_pud, math_n(nt, "SUBTRACT", 1.0, ice, (-450, -2150)), (-300, -2100)), 0.04, (-150, -2100))
mud_normal = bump(nt, ripple, rip_str, 0.01, mud_normal, (-50, -1800))

mud_bsdf = bsdf(nt, (200, 200), Base_Color=ground_col, Roughness=ground_rough, Normal=mud_normal)
mud_bsdf.inputs["Specular IOR Level"].default_value = 0.25

# --- neige ---
n_s = noise(nt, wv, 4.0, 6, 0.55, loc=(-1100, 1100)).outputs["Fac"]
snow_f = map_range(nt, math_n(nt, "ADD", a_snow, math_n(nt, "MULTIPLY", math_n(nt, "SUBTRACT", n_s, 0.5, (-900, 1200)), 0.45, (-750, 1200)), (-600, 1150)),
                   0.45, 0.53, loc=(-450, 1150))
dirt = math_n(nt, "MULTIPLY", map_range(nt, a_snow, 0.5, 0.92, 1.0, 0.0, (-900, 1000)),
              map_range(nt, noise(nt, wv, 2.5, 6, 0.6, loc=(-1100, 900)).outputs["Fac"], 0.35, 0.65, 0.5, 1.0, (-900, 900)), (-700, 950), clamp=True)
dirt = math_n(nt, "MAXIMUM", dirt, math_n(nt, "MULTIPLY", a_prt, 0.75, (-700, 850)), (-550, 900))
snow_clean = mix_rgb(nt, map_range(nt, n_s, 0.3, 0.7, loc=(-700, 1350)), (0.80, 0.83, 0.88), (0.90, 0.91, 0.93), (-500, 1350))
slush = mix_rgb(nt, map_range(nt, n_mid, 0.3, 0.7, loc=(-700, 750)), (0.07, 0.05, 0.035), (0.30, 0.26, 0.22), (-500, 750))
snow_col = mix_rgb(nt, dirt, snow_clean, slush, (-300, 1000))
spark = voronoi(nt, tc, 900.0, loc=(-700, 1550))
spark_m = map_range(nt, spark.outputs["Distance"], 0.06, 0.0, loc=(-500, 1550))
snow_rough = mix_f(nt, spark_m, mix_f(nt, dirt, 0.55, 0.4, (-300, 1450)), 0.08, (-150, 1500))
h_snow = math_n(nt, "ADD", noise(nt, wv, 14.0, 5, 0.5, loc=(-700, 1750)).outputs["Fac"],
                math_n(nt, "MULTIPLY", n_fine, 0.4, (-500, 1700)), (-350, 1700))
snow_normal = bump(nt, h_snow, mix_f(nt, dirt, 0.35, 0.5, (-300, 1850)), 0.01, loc=(-150, 1700))
snow_bsdf = bsdf(nt, (200, 1100), Base_Color=snow_col, Roughness=snow_rough, Normal=snow_normal)
snow_bsdf.inputs["Subsurface Weight"].default_value = 0.6
snow_bsdf.inputs["Subsurface Radius"].default_value = (1.0, 1.0, 1.15)
snow_bsdf.inputs["Subsurface Scale"].default_value = 0.02

mix_sh = node(nt, "ShaderNodeMixShader", (700, 600))
link(nt, snow_f, mix_sh.inputs[0])
link(nt, mud_bsdf.outputs[0], mix_sh.inputs[1])
link(nt, snow_bsdf.outputs[0], mix_sh.inputs[2])
link(nt, mix_sh.outputs[0], out.inputs["Surface"])
terrain.data.materials.append(mat_ground)


# ---------------------------------------------------------------------------
# Matériaux des accessoires
# ---------------------------------------------------------------------------
print("[shaders] accessoires")


def mat_wood(name, light=(0.30, 0.25, 0.19), dark=(0.11, 0.085, 0.06), stretch=(1, 1, 0.08)):
    m, nt, out = new_mat(name)
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0)).outputs["Object"]
    mp = node(nt, "ShaderNodeMapping", (-1000, 0))
    link(nt, tc, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = stretch
    wv = mp.outputs["Vector"]
    n = noise(nt, wv, 40.0, 8, 0.6, loc=(-800, 200)).outputs["Fac"]
    grain = noise(nt, wv, 120.0, 4, 0.5, distortion=1.5, loc=(-800, 0)).outputs["Fac"]
    rnd = node(nt, "ShaderNodeObjectInfo", (-800, -200)).outputs["Random"]
    c = ramp(nt, math_n(nt, "ADD", math_n(nt, "MULTIPLY", grain, 0.6, (-600, 0)), math_n(nt, "MULTIPLY", n, 0.4, (-600, 100)), (-450, 50)),
             [(0.3, dark), (0.7, light)], (-300, 100))
    c = mix_rgb(nt, math_n(nt, "MULTIPLY", rnd, 0.5, (-300, -200)), c, (0.08, 0.06, 0.045), (-100, 100))
    # boue collée
    mud = map_range(nt, noise(nt, tc, 6.0, 6, 0.6, loc=(-800, -400)).outputs["Fac"], 0.55, 0.62, loc=(-600, -400))
    c = mix_rgb(nt, mud, c, (0.045, 0.033, 0.022), (100, 100))
    b = bsdf(nt, (400, 0), Base_Color=c, Roughness=mix_f(nt, mud, 0.82, 0.45, (200, -200)),
             Normal=bump(nt, grain, 0.35, 0.004, loc=(200, -400)))
    link(nt, b.outputs[0], out.inputs["Surface"])
    return m


def mat_rusty(name, steel=(0.42, 0.42, 0.44), rust_amt=0.45):
    m, nt, out = new_mat(name)
    tc = node(nt, "ShaderNodeTexCoord", (-1200, 0)).outputs["Object"]
    n = noise(nt, tc, 12.0, 10, 0.65, loc=(-900, 200)).outputs["Fac"]
    n2 = noise(nt, tc, 60.0, 6, 0.6, loc=(-900, 0)).outputs["Fac"]
    rust = map_range(nt, math_n(nt, "ADD", n, math_n(nt, "MULTIPLY", n2, 0.3, (-700, 0)), (-550, 100)),
                     0.75 - rust_amt * 0.3, 0.82 - rust_amt * 0.3, loc=(-400, 100))
    rust_col = ramp(nt, n2, [(0.3, (0.05, 0.025, 0.012)), (0.7, (0.17, 0.075, 0.03))], (-400, -100))
    steel_b = bsdf(nt, (0, 300), Base_Color=steel, Metallic=1.0,
                   Roughness=map_range(nt, n2, 0.3, 0.7, 0.25, 0.5, (-300, 300)),
                   Normal=bump(nt, n2, 0.1, 0.002, loc=(-200, 400)))
    rust_b = bsdf(nt, (0, -200), Base_Color=rust_col, Roughness=0.88,
                  Normal=bump(nt, n2, 0.5, 0.003, loc=(-200, -300)))
    mx = node(nt, "ShaderNodeMixShader", (400, 0))
    link(nt, rust, mx.inputs[0])
    link(nt, steel_b.outputs[0], mx.inputs[1])
    link(nt, rust_b.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


def mat_simple(name, col, rough, vary=0.0, bump_s=0.2, scale=30.0):
    m, nt, out = new_mat(name)
    tc = node(nt, "ShaderNodeTexCoord", (-900, 0)).outputs["Object"]
    n = noise(nt, tc, scale, 8, 0.6, loc=(-700, 0)).outputs["Fac"]
    dark = tuple(c * (1 - vary) for c in col)
    c = ramp(nt, n, [(0.3, dark), (0.7, col)], (-450, 100))
    b = bsdf(nt, (0, 0), Base_Color=c, Roughness=rough, Normal=bump(nt, n, bump_s, 0.003, loc=(-300, -200)))
    link(nt, b.outputs[0], out.inputs["Surface"])
    return m


def mat_stone():
    m, nt, out = new_mat("Pierre")
    tc = node(nt, "ShaderNodeTexCoord", (-1100, 0)).outputs["Object"]
    rnd = node(nt, "ShaderNodeObjectInfo", (-1100, -300)).outputs["Random"]
    n = noise(nt, tc, 4.0, 10, 0.62, loc=(-900, 200)).outputs["Fac"]
    v = voronoi(nt, tc, 25.0, loc=(-900, -100))
    c = ramp(nt, n, [(0.3, (0.10, 0.095, 0.09)), (0.55, (0.22, 0.21, 0.19)), (0.75, (0.33, 0.31, 0.28))], (-600, 200))
    c = mix_rgb(nt, rnd, c, (0.22, 0.17, 0.12), (-400, 200), blend="MULTIPLY")
    pos = node(nt, "ShaderNodeNewGeometry", (-1100, -500)).outputs["Position"]
    z = node(nt, "ShaderNodeSeparateXYZ", (-900, -500))
    link(nt, pos, z.inputs[0])
    obj_loc = node(nt, "ShaderNodeObjectInfo", (-1100, -700)).outputs["Location"]
    zl = node(nt, "ShaderNodeSeparateXYZ", (-900, -700))
    link(nt, obj_loc, zl.inputs[0])
    rel = math_n(nt, "SUBTRACT", z.outputs["Z"], zl.outputs["Z"], (-700, -600))
    mud = map_range(nt, math_n(nt, "ADD", rel, math_n(nt, "MULTIPLY", n, 0.06, (-700, -800)), (-550, -700)), 0.06, 0.01, loc=(-400, -650))
    c = mix_rgb(nt, mud, c, (0.04, 0.03, 0.02), (-200, 200))
    h = math_n(nt, "ADD", n, math_n(nt, "MULTIPLY", v.outputs["Distance"], 0.5, (-600, -100)), (-400, -100))
    b = bsdf(nt, (100, 0), Base_Color=c, Roughness=mix_f(nt, mud, 0.72, 0.4, (-100, -300)),
             Normal=bump(nt, h, 0.5, 0.01, loc=(-100, -500)))
    link(nt, b.outputs[0], out.inputs["Surface"])
    return m


def mat_shield_paint(name, c1, c2):
    m, nt, out = new_mat(name)
    tc = node(nt, "ShaderNodeTexCoord", (-1300, 0)).outputs["Object"]
    sep = node(nt, "ShaderNodeSeparateXYZ", (-1100, 300))
    link(nt, tc, sep.inputs[0])
    # partition héraldique : parti en pal + bande
    pale = math_n(nt, "GREATER_THAN", sep.outputs["X"], 0.0, (-900, 300))
    band = math_n(nt, "LESS_THAN", math_n(nt, "ABSOLUTE", sep.outputs["Y"], 0, (-900, 150)), 0.07, (-750, 150))
    paint = mix_rgb(nt, pale, c1, c2, (-600, 300))
    paint = mix_rgb(nt, band, paint, (0.26, 0.23, 0.19), (-450, 300))
    # bois apparent sous la peinture écaillée
    mp = node(nt, "ShaderNodeMapping", (-1100, -100))
    link(nt, tc, mp.inputs["Vector"])
    mp.inputs["Scale"].default_value = (1.0, 0.07, 1.0)
    grain = noise(nt, mp.outputs["Vector"], 70.0, 5, 0.5, distortion=1.0, loc=(-900, -100)).outputs["Fac"]
    plank = node(nt, "ShaderNodeTexWave", (-900, -300), wave_type="BANDS", bands_direction="X")
    link(nt, tc, plank.inputs["Vector"])
    plank.inputs["Scale"].default_value = 3.2
    plank.inputs["Distortion"].default_value = 0.0
    seams = map_range(nt, plank.outputs["Fac"], 0.03, 0.0, loc=(-700, -300))
    wood = ramp(nt, grain, [(0.3, (0.10, 0.075, 0.05)), (0.7, (0.27, 0.21, 0.15))], (-700, -100))
    chip_n = noise(nt, tc, 9.0, 8, 0.65, loc=(-900, -550)).outputs["Fac"]
    chip = map_range(nt, chip_n, 0.56, 0.6, loc=(-700, -550))
    col = mix_rgb(nt, chip, paint, wood, (-300, 100))
    col = mix_rgb(nt, seams, col, (0.03, 0.022, 0.015), (-150, 100))
    mud = map_range(nt, noise(nt, tc, 3.0, 6, 0.6, loc=(-900, -750)).outputs["Fac"], 0.52, 0.6, loc=(-700, -750))
    col = mix_rgb(nt, mud, col, (0.05, 0.035, 0.024), (0, 100))
    h = math_n(nt, "SUBTRACT", math_n(nt, "MULTIPLY", chip, -0.5, (-400, -600)), math_n(nt, "MULTIPLY", seams, 0.8, (-400, -700)), (-250, -650))
    b = bsdf(nt, (300, 0), Base_Color=col, Roughness=mix_f(nt, chip, 0.62, 0.85, (100, -200)),
             Normal=bump(nt, math_n(nt, "ADD", h, math_n(nt, "MULTIPLY", grain, 0.2, (-250, -800)), (-100, -700)), 0.4, 0.003, loc=(100, -500)))
    link(nt, b.outputs[0], out.inputs["Surface"])
    return m


def mat_grass():
    m, nt, out = new_mat("Herbe_Morte")
    rnd = node(nt, "ShaderNodeObjectInfo", (-800, 0)).outputs["Random"]
    pos = node(nt, "ShaderNodeTexCoord", (-800, -300)).outputs["Generated"]
    sep = node(nt, "ShaderNodeSeparateXYZ", (-600, -300))
    link(nt, pos, sep.inputs[0])
    c = ramp(nt, rnd, [(0.0, (0.20, 0.15, 0.07)), (0.5, (0.36, 0.28, 0.14)), (1.0, (0.28, 0.25, 0.15))], (-500, 0))
    c = mix_rgb(nt, map_range(nt, sep.outputs["Z"], 0.35, 0.0, loc=(-400, -300)), c, (0.05, 0.035, 0.02), (-200, 0))
    b = bsdf(nt, (100, 100), Base_Color=c, Roughness=0.7)
    tr = node(nt, "ShaderNodeBsdfTranslucent", (100, -250))
    link(nt, c, tr.inputs["Color"])
    mx = node(nt, "ShaderNodeMixShader", (400, 0))
    mx.inputs[0].default_value = 0.3
    link(nt, b.outputs[0], mx.inputs[1])
    link(nt, tr.outputs[0], mx.inputs[2])
    link(nt, mx.outputs[0], out.inputs["Surface"])
    return m


M_WOOD = mat_wood("Bois_Use")
M_WOOD_DARK = mat_wood("Bois_Sombre", light=(0.2, 0.15, 0.1), dark=(0.06, 0.045, 0.03))
M_STEEL = mat_rusty("Acier_Rouille", rust_amt=0.35)
M_IRON = mat_rusty("Fer_Tres_Rouille", steel=(0.3, 0.3, 0.31), rust_amt=0.9)
M_FEATHER = mat_simple("Plume", (0.62, 0.58, 0.52), 0.65, vary=0.5, scale=80)
M_FEATHER2 = mat_simple("Plume_Grise", (0.25, 0.23, 0.22), 0.6, vary=0.4, scale=80)
M_LEATHER = mat_simple("Cuir", (0.11, 0.065, 0.035), 0.55, vary=0.5, scale=60)
M_STONE = mat_stone()
M_SHIELD_A = mat_shield_paint("Bouclier_Gueules", (0.12, 0.022, 0.016), (0.19, 0.14, 0.045))
M_SHIELD_B = mat_shield_paint("Bouclier_Azur", (0.035, 0.055, 0.11), (0.36, 0.33, 0.28))
M_GRASS = mat_grass()


# ---------------------------------------------------------------------------
# Construction de géométrie (bmesh)
# ---------------------------------------------------------------------------
def make_object(name, build, mats, smooth=True):
    bm = bmesh.new()
    build(bm)
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("use_smooth", np.full(len(me.polygons), smooth, dtype=bool))
    ob = bpy.data.objects.new(name, me)
    scene.collection.objects.link(ob)
    return ob


def instance(src, name):
    ob = bpy.data.objects.new(name, src.data)
    scene.collection.objects.link(ob)
    return ob


def faces_of(geom_verts):
    return {f for v in geom_verts for f in v.link_faces}


def set_mat(faces, idx):
    for f in faces:
        f.material_index = idx


def cyl(bm, r1, r2, depth, segs, mat, idx, cap=True):
    g = bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=segs,
                              radius1=r1, radius2=r2, depth=depth, matrix=mat)
    set_mat(faces_of(g["verts"]), idx)
    return g["verts"]


def box(bm, sx, sy, sz, mat, idx):
    g = bmesh.ops.create_cube(bm, size=1.0, matrix=mat @ Matrix.Diagonal((sx, sy, sz, 1)))
    set_mat(faces_of(g["verts"]), idx)
    return g["verts"]


def torus(bm, R, r, segs_major, segs_minor, a0, a1, mat, idx):
    rows = []
    for i in range(segs_major + 1):
        a = a0 + (a1 - a0) * i / segs_major
        row = []
        for k in range(segs_minor):
            b = 2 * math.pi * k / segs_minor
            p = Vector(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
            row.append(bm.verts.new(mat @ p))
        rows.append(row)
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    n_rows = segs_major if full else segs_major
    for i in range(n_rows):
        r0 = rows[i]
        r1 = rows[(i + 1) % (segs_major + 1)] if not full else rows[(i + 1) % segs_major]
        for k in range(segs_minor):
            f = bm.faces.new((r0[k], r0[(k + 1) % segs_minor], r1[(k + 1) % segs_minor], r1[k]))
            f.material_index = idx
    if not full:  # extrémités cassées
        for row in (rows[0], rows[-1]):
            f = bm.faces.new(row if row is rows[-1] else list(reversed(row)))
            f.material_index = idx


def jitter(verts, amount, seed):
    r = np.random.default_rng(seed)
    for v in verts:
        v.co += Vector(r.normal(0, amount, 3))


# --- Flèche --------------------------------------------------------------
def build_arrow(length, broken=False, seed=0):
    def b(bm):
        L = length
        cyl(bm, 0.0045, 0.0042, L, 8, Matrix.Translation((0, 0, L / 2)), 0)
        # pointe (bodkin) — enfouie la plupart du temps
        cyl(bm, 0.0065, 0.0, 0.055, 4, Matrix.Translation((0, 0, -0.027)), 2)
        if broken:
            top = [v for v in bm.verts if v.co.z > L - 0.001]
            jitter(top, 0.004, seed)
            return
        # encoche
        cyl(bm, 0.0052, 0.0052, 0.012, 8, Matrix.Translation((0, 0, L + 0.006)), 3)
        # trois pennes
        for k in range(3):
            rot = Matrix.Rotation(k * 2 * math.pi / 3 + 0.3, 4, "Z")
            pts = [(0.004, 0, L - 0.03), (0.004, 0, L - 0.16), (0.017, 0, L - 0.15), (0.019, 0, L - 0.045)]
            vs = [bm.verts.new(rot @ Vector(p)) for p in pts]
            f = bm.faces.new(vs)
            f.material_index = 1
            bmesh.ops.solidify(bm, geom=[f], thickness=0.0008)
    return b


# --- Épée ----------------------------------------------------------------
def build_sword(bm):
    # lame à arête centrale (section losange), effilée vers la pointe
    L, W, T = 0.82, 0.026, 0.0035
    segs = 12
    rows = []
    for i in range(segs + 1):
        z = L * i / segs
        w = W * (1 - 0.55 * (i / segs) ** 1.6) if i < segs else 0.0005
        t = T * (1 - 0.4 * i / segs)
        rows.append([bm.verts.new((w, 0, z)), bm.verts.new((0, t, z)), bm.verts.new((-w, 0, z)), bm.verts.new((0, -t, z))])
    for i in range(segs):
        for k in range(4):
            f = bm.faces.new((rows[i][k], rows[i][(k + 1) % 4], rows[i + 1][(k + 1) % 4], rows[i + 1][k]))
            f.material_index = 0
    # la lame est construite pointe vers le haut : on la retourne ensuite (pointe en bas)
    # garde, fusée, pommeau
    box(bm, 0.22, 0.022, 0.018, Matrix.Translation((0, 0, -0.009)), 0)
    cyl(bm, 0.013, 0.012, 0.11, 10, Matrix.Translation((0, 0, -0.073)), 1)
    g = bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=0.026,
                                  matrix=Matrix.Translation((0, 0, -0.145)) @ Matrix.Diagonal((1, 0.6, 1, 1)))
    set_mat(faces_of(g["verts"]), 0)
    # retourne : la pointe vers -Z, origine à la pointe
    bmesh.ops.transform(bm, matrix=Matrix.Translation((0, 0, L)) @ Matrix.Rotation(math.pi, 4, "X"), verts=bm.verts)


# --- Lance brisée -------------------------------------------------------
def build_spear(bm):
    L = 1.65
    cyl(bm, 0.016, 0.015, L, 12, Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, L / 2)), 0)
    end = [v for v in bm.verts if v.co.x > L - 0.002]
    jitter(end, 0.007, 5)
    # douille et fer en feuille de saule
    m = Matrix.Rotation(-math.pi / 2, 4, "Y")
    cyl(bm, 0.019, 0.016, 0.1, 12, m @ Matrix.Translation((0, 0, 0.05)), 1)
    g = bmesh.ops.create_uvsphere(bm, u_segments=4, v_segments=10, radius=1.0,
                                  matrix=Matrix.Translation((-0.24, 0, 0)) @ Matrix.Diagonal((0.16, 0.035, 0.007, 1)))
    set_mat(faces_of(g["verts"]), 1)


# --- Bouclier rond ---------------------------------------------------------
def build_shield(bm):
    R = 0.40
    cyl(bm, R, R, 0.022, 64, Matrix(), 0)
    torus(bm, R, 0.012, 64, 8, 0, 2 * math.pi, Matrix(), 1)
    g = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=0.085,
                                  matrix=Matrix.Translation((0, 0, 0.011)) @ Matrix.Diagonal((1, 1, 0.7, 1)))
    bmesh.ops.delete(bm, geom=[v for v in g["verts"] if v.co.z < 0.0105], context="VERTS")
    set_mat({f for f in bm.faces if f.material_index == 0 and any(v.co.z > 0.02 for v in f.verts)}, 1)
    cyl(bm, 0.105, 0.105, 0.006, 24, Matrix.Translation((0, 0, 0.012)), 1)
    # rivets
    for k in range(12):
        a = 2 * math.pi * k / 12
        g = bmesh.ops.create_uvsphere(bm, u_segments=6, v_segments=4, radius=0.007,
                                      matrix=Matrix.Translation((math.cos(a) * 0.36, math.sin(a) * 0.36, 0.011)))
        set_mat(faces_of(g["verts"]), 1)
    # entailles d'impacts sur le bord
    r = np.random.default_rng(9)
    for v in bm.verts:
        rr = math.hypot(v.co.x, v.co.y)
        if rr > R - 0.03 and r.random() < 0.15:
            v.co.x *= 0.97
            v.co.y *= 0.97


# --- Chapeau de fer -------------------------------------------------------
def build_helmet(bm):
    g = bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.14,
                                  matrix=Matrix.Diagonal((1, 1.08, 1.05, 1)))
    bmesh.ops.delete(bm, geom=[v for v in g["verts"] if v.co.z < -0.001], context="VERTS")
    bmesh.ops.solidify(bm, geom=list(bm.faces), thickness=0.004)
    # bord large (chapeau de fer)
    rows_in, rows_out = [], []
    n = 40
    ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        ring.append((bm.verts.new((math.cos(a) * 0.138, math.sin(a) * 0.149, 0.0)),
                     bm.verts.new((math.cos(a) * 0.24, math.sin(a) * 0.25, -0.05)),
                     bm.verts.new((math.cos(a) * 0.24, math.sin(a) * 0.25, -0.055)),
                     bm.verts.new((math.cos(a) * 0.138, math.sin(a) * 0.149, -0.005))))
    for i in range(n):
        a, b = ring[i], ring[(i + 1) % n]
        for k in range(4):
            bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k]))
    # bosse (coup reçu)
    for v in bm.verts:
        d = (v.co - Vector((0.06, 0.05, 0.11))).length
        if d < 0.05:
            v.co -= v.normal * 0.0 + Vector((0.4, 0.33, 0.7)).normalized() * 0.012 * (1 - d / 0.05)


# --- Roue de charrette cassée ------------------------------------------
def build_wheel(bm):
    R = 0.55
    torus(bm, R, 0.035, 48, 8, 0, math.radians(290), Matrix.Diagonal((1, 1, 1.3, 1)), 0)
    torus(bm, R + 0.033, 0.01, 48, 6, math.radians(5), math.radians(270), Matrix(), 1)  # bandage de fer
    cyl(bm, 0.09, 0.09, 0.2, 20, Matrix(), 0)
    cyl(bm, 0.095, 0.095, 0.03, 20, Matrix.Translation((0, 0, 0.07)), 1)
    cyl(bm, 0.095, 0.095, 0.03, 20, Matrix.Translation((0, 0, -0.07)), 1)
    for k in range(12):
        a = 2 * math.pi * k / 12
        if k in (10, 11):
            continue
        ln = (R - 0.09) if k != 8 else (R - 0.09) * 0.55   # un rayon brisé
        m = Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0.09 + ln / 2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        vs = cyl(bm, 0.018, 0.015, ln, 8, m, 0)
        if k == 8:
            jitter([v for v in vs if (v.co.xy.length > 0.25)], 0.006, k)


# --- Pierres ---------------------------------------------------------------
def build_rock(seed):
    def b(bm):
        g = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
        r = np.random.default_rng(seed)
        off = r.random(3) * 50
        sc = Vector(r.uniform([0.7, 0.6, 0.4], [1.3, 1.1, 0.8]))
        for v in g["verts"]:
            p = v.co
            n1 = value_noise(np.array([p.x + p.z * 0.7]), np.array([p.y + off[0]]), 1.6, seed)[0]
            n2 = value_noise(np.array([p.x + off[1]]), np.array([p.y - p.z]), 4.0, seed + 1)[0]
            f = 1 + 0.25 * n1 + 0.07 * n2
            v.co = Vector((p.x * sc.x, p.y * sc.y, p.z * sc.z)) * f
        # quelques facettes planes (cassures)
        for k in range(3):
            nrm = Vector(r.normal(0, 1, 3)).normalized()
            d = r.uniform(0.6, 0.85)
            for v in g["verts"]:
                t = v.co.dot(nrm)
                if t > d:
                    v.co -= nrm * (t - d)
    return b


# --- Touffe d'herbe morte --------------------------------------------------
def build_tuft(seed):
    def b(bm):
        r = np.random.default_rng(seed)
        for k in range(int(r.integers(18, 34))):
            a = r.uniform(0, 2 * math.pi)
            rad = abs(r.normal(0, 0.03))
            base = Vector((math.cos(a) * rad, math.sin(a) * rad, -0.02))
            h = r.uniform(0.08, 0.28)
            lean = Vector((math.cos(a), math.sin(a), 0)) * r.uniform(0.2, 0.9) + Vector(r.normal(0, 0.25, 3)) * Vector((1, 1, 0))
            w = r.uniform(0.002, 0.0045)
            side = Vector((-math.sin(a + 1.2), math.cos(a + 1.2), 0))
            segs = 5
            prev = None
            # brin cassé/replié vers le sol pour une partie
            droop = r.uniform(0.0, 1.6) if r.random() < 0.6 else 0.0
            for i in range(segs + 1):
                t = i / segs
                p = base + Vector((0, 0, h * t)) + lean * h * (t ** 1.8) * 0.8
                p.z -= droop * h * max(0.0, t - 0.5) ** 2
                ww = w * (1 - t) + 0.0003
                v1 = bm.verts.new(p + side * ww)
                v2 = bm.verts.new(p - side * ww)
                if prev:
                    bm.faces.new((prev[0], prev[1], v2, v1))
                prev = (v1, v2)
    return b


# ---------------------------------------------------------------------------
# Caméras (créées avant les accessoires pour cibler leur placement)
# ---------------------------------------------------------------------------
def add_camera(name, loc, target, lens, fstop=None, focus=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.02
    cd.clip_end = 200
    co = bpy.data.objects.new(name, cd)
    scene.collection.objects.link(co)
    co.location = loc
    d = Vector(target) - Vector(loc)
    co.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    if fstop:
        cd.dof.use_dof = True
        cd.dof.aperture_fstop = fstop
        cd.dof.focus_distance = focus if focus else d.length
    return co


scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
cam_x, cam_y = 3.2, -6.6
cam_wide = add_camera("Cam_Large", (cam_x, cam_y, ground_z(cam_x, cam_y) + 1.75), (1.3, -2.9, ground_z(1.3, -2.9)), 26, 8.0)
# L'épée est plantée à la lisière d'une plaque de neige : on cherche un point
# avec de la neige d'un côté et de la boue de l'autre.
best = None
for _ in range(4000):
    x = rng.uniform(-1.0, 3.5)
    y = rng.uniform(-4.5, -1.0)
    a = rng.uniform(0, 2 * math.pi)
    ux, uy = math.cos(a), math.sin(a)
    s_in = field_at(snow_attr, x + ux * 0.5, y + uy * 0.5)
    s_out = field_at(snow_attr, x - ux * 0.6, y - uy * 0.6)
    s_mid = field_at(snow_attr, x, y)
    p_out = field_at(puddle, x - ux * 0.3, y - uy * 0.3)
    score = (s_in - s_out) - abs(s_mid - 0.35) * 0.5 - 0.3 * p_out
    if best is None or score > best[0]:
        best = (score, x, y, ux, uy)
_, sw_x, sw_y, snow_ux, snow_uy = best
print(f"[épée] lisière trouvée en ({sw_x:.2f}, {sw_y:.2f})")
# caméra côté boue, regard en biais vers la neige
ca_, sa_ = math.cos(0.55), math.sin(0.55)
vx, vy = snow_ux * ca_ - snow_uy * sa_, snow_ux * sa_ + snow_uy * ca_
cpx, cpy = sw_x - vx * 2.3, sw_y - vy * 2.3
cam_close = add_camera("Cam_Rapprochee", (cpx, cpy, ground_z(cpx, cpy) + 0.45),
                       (sw_x + vx * 0.4, sw_y + vy * 0.4, ground_z(sw_x, sw_y) + 0.26), 35, 4.0,
                       focus=math.hypot(sw_x - cpx, sw_y - cpy))
scene.camera = cam_wide
bpy.context.view_layer.update()


def in_view(x, y, z, margin=0.15):
    for cam in (cam_wide, cam_close):
        p = world_to_camera_view(scene, cam, Vector((x, y, z)))
        if -margin < p.x < 1 + margin and -margin < p.y < 1 + margin and p.z > 0:
            return True
    return False


def random_view_point(tries=200, cond=None):
    for _ in range(tries):
        x = rng.uniform(-7, 9)
        y = rng.uniform(-7, 8)
        z = ground_z(x, y)
        if in_view(x, y, z) and (cond is None or cond(x, y)):
            return x, y, z
    return None


# ---------------------------------------------------------------------------
# Accessoires
# ---------------------------------------------------------------------------
print("[accessoires]")
props = bpy.data.collections.new("Accessoires")
scene.collection.children.link(props)


def to_props(ob):
    for c in ob.users_collection:
        c.objects.unlink(ob)
    props.objects.link(ob)
    return ob


# Flèches : une volée venue du nord-ouest
arrow_src = [make_object(f"Fleche_src_{i}", build_arrow(0.78 + 0.02 * i, seed=i),
                         [M_WOOD, M_FEATHER if i % 2 == 0 else M_FEATHER2, M_STEEL, M_WOOD_DARK]) for i in range(3)]
broken_src = [make_object(f"Fleche_brisee_src_{i}", build_arrow(0.25 + 0.12 * i, broken=True, seed=10 + i),
                          [M_WOOD, M_FEATHER, M_STEEL, M_WOOD_DARK]) for i in range(3)]
volley_dir = Vector((-0.55, 0.75, 0)).normalized()
n_arrows = 0
for k in range(46):
    pt = random_view_point()
    if pt is None:
        continue
    x, y, z = pt
    broken = rng.random() < 0.3
    src = broken_src[k % 3] if broken else arrow_src[k % 3]
    ob = to_props(instance(src, f"Fleche_{k:02d}"))
    tilt = math.radians(rng.uniform(18, 48))
    yaw = math.atan2(volley_dir.y, volley_dir.x) + rng.normal(0, 0.18)
    # l'axe de la flèche pointe vers l'arrière de la trajectoire
    rot = Euler((0, tilt, yaw + math.pi), "XYZ").to_matrix().to_4x4()
    depth = rng.uniform(0.12, 0.3) if not broken else rng.uniform(0.04, 0.12)
    axis = rot @ Vector((0, 0, 1))
    tip = Vector((x, y, z)) - axis * depth
    ob.matrix_world = Matrix.Translation(tip) @ rot @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z")
    n_arrows += 1
# flèches couchées dans la boue
for k in range(10):
    pt = random_view_point()
    if pt is None:
        continue
    x, y, z = pt
    ob = to_props(instance(broken_src[k % 3] if k % 2 else arrow_src[k % 3], f"Fleche_couchee_{k:02d}"))
    rot = Euler((math.radians(rng.uniform(85, 92)), 0, rng.uniform(0, 6.28)), "ZYX").to_matrix().to_4x4()
    ob.matrix_world = Matrix.Translation((x, y, z + 0.001)) @ rot
for s in arrow_src + broken_src:
    s.hide_render = True
    s.hide_viewport = True
    s.location = (0, 0, -50)

# Épée fichée en terre (héros de la caméra rapprochée)
sword = to_props(make_object("Epee", build_sword, [M_STEEL, M_LEATHER]))
sz = ground_z(sw_x, sw_y)
sword.matrix_world = (Matrix.Translation((sw_x, sw_y, sz - 0.2)) @
                      Euler((math.radians(-9), math.radians(6), math.radians(30)), "XYZ").to_matrix().to_4x4())

# Lance brisée couchée
spear = to_props(make_object("Lance_brisee", build_spear, [M_WOOD, M_IRON]))
sp_x, sp_y = -0.9, -2.2
ang = math.radians(-25)
zs = [ground_z(sp_x + math.cos(ang) * t, sp_y + math.sin(ang) * t) for t in np.linspace(-0.25, 1.6, 12)]
spear.matrix_world = Matrix.Translation((sp_x, sp_y, float(np.percentile(zs, 70)) + 0.004)) @ Matrix.Rotation(ang, 4, "Z")

# Boucliers
shield_src = make_object("Bouclier_A", build_shield, [M_SHIELD_A, M_IRON])
shield_b = make_object("Bouclier_B", build_shield, [M_SHIELD_B, M_IRON])
for ob, (x, y), rot in ((shield_src, (sw_x - 0.75, sw_y + 0.55), (math.radians(14), math.radians(-6), math.radians(40))),
                        (shield_b, (-2.4, 0.9), (math.radians(68), 0.0, math.radians(-115)))):
    to_props(ob)
    z = ground_z(x, y)
    m_rot = Euler(rot, "XYZ").to_matrix().to_4x4()
    sink = 0.0 if rot[0] < 0.5 else 0.12
    ob.matrix_world = Matrix.Translation((x, y, z + 0.01 - sink)) @ m_rot

# Chapeau de fer renversé
helm = to_props(make_object("Chapeau_de_fer", build_helmet, [M_IRON]))
hx, hy = 2.25, -1.3
helm.matrix_world = Matrix.Translation((hx, hy, ground_z(hx, hy) + 0.07)) @ Euler((math.radians(150), math.radians(20), 0.4), "XYZ").to_matrix().to_4x4()

# Roue de charrette brisée, à demi enfoncée près des ornières
wheel = to_props(make_object("Roue_brisee", build_wheel, [M_WOOD_DARK, M_IRON]))
wx_, wy_ = 0.3, 1.6
wheel.matrix_world = Matrix.Translation((wx_, wy_, ground_z(wx_, wy_) + 0.03)) @ Euler((math.radians(8), math.radians(-5), 0.7), "XYZ").to_matrix().to_4x4()

# Planches brisées
for k in range(9):
    pt = random_view_point()
    if pt is None:
        continue
    x, y, z = pt
    L = rng.uniform(0.4, 1.1)

    def bp(bm, L=L, k=k):
        vs = box(bm, L, rng.uniform(0.09, 0.16), 0.022, Matrix(), 0)
        bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co).x) > 0.1], cuts=6)
        end = [v for v in bm.verts if v.co.x > L / 2 - 0.01]
        jitter(end, 0.012, k)
        for v in bm.verts:  # gauchissement
            v.co.z += 0.01 * math.sin(v.co.x * 4 + k)
    ob = to_props(make_object(f"Planche_{k}", bp, [M_WOOD_DARK], smooth=False))
    ob.matrix_world = Matrix.Translation((x, y, z - 0.004)) @ Euler((rng.normal(0, 0.05), rng.normal(0, 0.05), rng.uniform(0, 6.28)), "XYZ").to_matrix().to_4x4()

# Pierres
rock_src = [make_object(f"Pierre_src_{i}", build_rock(300 + i), [M_STONE]) for i in range(8)]
n_rocks = 0
for k in range(140):
    pt = random_view_point() if k < 110 else (rng.uniform(-12, 12), rng.uniform(-12, 12), 0)
    if pt is None:
        continue
    x, y, _ = pt
    z = ground_z(x, y)
    s = float(np.clip(rng.lognormal(math.log(0.045), 0.6), 0.015, 0.25))
    ob = to_props(instance(rock_src[k % 8], f"Pierre_{k:03d}"))
    ob.matrix_world = (Matrix.Translation((x, y, z - s * rng.uniform(0.25, 0.5))) @
                       Euler(tuple(rng.uniform(0, 6.28, 3)), "XYZ").to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1)))
    n_rocks += 1
for s in rock_src:
    s.hide_render = True
    s.hide_viewport = True
    s.location = (0, 0, -50)

# Touffes d'herbe morte (bords peu piétinés, quelques-unes perçant la neige)
tuft_src = [make_object(f"Touffe_src_{i}", build_tuft(500 + i), [M_GRASS]) for i in range(6)]
n_tufts = 0


def tuft_ok(x, y):
    t = field_at(np.clip(traffic, 0, 1), x, y)
    p = field_at(puddle, x, y)
    s = field_at(snow_attr, x, y)
    return t < 0.55 and p < 0.05 and (s < 0.4 or rng.random() < 0.2)


for k in range(650):
    pt = random_view_point(cond=tuft_ok) if k < 550 else (rng.uniform(-14, 14), rng.uniform(-14, 14), 0)
    if pt is None:
        continue
    x, y, _ = pt
    ob = to_props(instance(tuft_src[k % 6], f"Touffe_{k:03d}"))
    s = rng.uniform(0.7, 1.4)
    ob.matrix_world = Matrix.Translation((x, y, ground_z(x, y))) @ Matrix.Rotation(rng.uniform(0, 6.28), 4, "Z") @ Matrix.Diagonal((s, s, s * rng.uniform(0.8, 1.2), 1))
    n_tufts += 1
for s in tuft_src:
    s.hide_render = True
    s.hide_viewport = True
    s.location = (0, 0, -50)
print(f"[accessoires] {n_arrows} flèches, {n_rocks} pierres, {n_tufts} touffes")

# ---------------------------------------------------------------------------
# Éclairage hivernal
# ---------------------------------------------------------------------------
world = bpy.data.worlds.new("Ciel_Hiver")
scene.world = world
try:
    world.use_nodes = True
except Exception:
    pass
wn = world.node_tree
wn.nodes.clear()
wout = wn.nodes.new("ShaderNodeOutputWorld")
bg = wn.nodes.new("ShaderNodeBackground")
grad_tc = wn.nodes.new("ShaderNodeTexCoord")
sep = wn.nodes.new("ShaderNodeSeparateXYZ")
wn.links.new(grad_tc.outputs["Generated"], sep.inputs[0])
wr = wn.nodes.new("ShaderNodeValToRGB")
wn.links.new(sep.outputs["Z"], wr.inputs["Fac"])
wr.color_ramp.elements[0].position = 0.45
wr.color_ramp.elements[0].color = (0.32, 0.31, 0.30, 1)
wr.color_ramp.elements[1].position = 0.75
wr.color_ramp.elements[1].color = (0.62, 0.67, 0.75, 1)
wn.links.new(wr.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = 0.85
wn.links.new(bg.outputs[0], wout.inputs["Surface"])

sun_d = bpy.data.lights.new("Soleil_Rasant", "SUN")
sun_d.energy = 3.4
sun_d.color = (1.0, 0.86, 0.72)
sun_d.angle = math.radians(4)
sun = bpy.data.objects.new("Soleil_Rasant", sun_d)
scene.collection.objects.link(sun)
sun.rotation_euler = Euler((math.radians(77), 0, math.radians(-128)), "XYZ")

# Brume hivernale (volume homogène) : estompe l'horizon et le bord du terrain
fog_m, fnt, fout = new_mat("Brume")
fv = node(fnt, "ShaderNodeVolumePrincipled", (0, 0))
fv.inputs["Color"].default_value = (0.78, 0.8, 0.84, 1)
fv.inputs["Density"].default_value = 0.022
fv.inputs["Anisotropy"].default_value = 0.3
link(fnt, fv.outputs[0], fout.inputs["Volume"])
fbm_ = bmesh.new()
bmesh.ops.create_cube(fbm_, size=1.0, matrix=Matrix.Translation((0, 0, 3.0)) @ Matrix.Diagonal((SIZE * 3, SIZE * 3, 12, 1)))
fme = bpy.data.meshes.new("Brume")
fbm_.to_mesh(fme)
fbm_.free()
fme.materials.append(fog_m)
fog = bpy.data.objects.new("Brume", fme)
scene.collection.objects.link(fog)
fog.visible_shadow = False

# ---------------------------------------------------------------------------
# Rendu
# ---------------------------------------------------------------------------
scene.render.engine = "CYCLES"
cy = scene.cycles
cy.device = "CPU"
cy.samples = 48 if PREVIEW else 160
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.015
cy.max_bounces = 6
cy.volume_bounces = 0
cy.diffuse_bounces = 3
cy.glossy_bounces = 3
cy.transmission_bounces = 4
cy.use_denoising = True
try:
    cy.denoiser = "OPENIMAGEDENOISE"
except Exception:
    pass
scene.render.film_transparent = False
scene.view_settings.view_transform = "AgX"
try:
    scene.view_settings.look = "AgX - Medium High Contrast"
except Exception:
    pass
scene.view_settings.exposure = 0.0
scene.render.image_settings.file_format = "PNG"
if PREVIEW:
    scene.render.resolution_percentage = 40

blend_path = os.path.join(OUT_DIR, "champ_bataille.blend")
if not PREVIEW:
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    print("[ok] sauvegardé :", blend_path)

if not NO_RENDER:
    for cam, fname in ((cam_wide, "rendu_large"), (cam_close, "rendu_rapproche")):
        scene.camera = cam
        scene.render.filepath = os.path.join(OUT_DIR, fname + ("_preview" if PREVIEW else "") + ".png")
        print("[rendu]", scene.render.filepath)
        bpy.ops.render.render(write_still=True)
print("[ok] terminé")
