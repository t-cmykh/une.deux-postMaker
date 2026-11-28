"""Rendus complémentaires de l'asset de sol : vue large (couleur + grey shader)
et vue trois-quarts en grey shader.  Usage : blender -b -P rendus_large_gris.py"""
import math
import os

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, "sol_bataille.blend"))
sc = bpy.context.scene
g = bpy.data.objects["Sol_Bataille"]
SIZE = 3.0

# 5 x 5 dalles (15 m) pour la vue large
for m in g.modifiers:
    if m.type == "ARRAY":
        m.count = 5
    if m.type == "SUBSURF":
        m.adaptive_pixel_size = 1.0
g.location.x = g.location.y = -2 * SIZE
try:
    sc.cycles.offscreen_dicing_scale = 30.0   # peu de détail hors champ : économise la mémoire
except Exception:
    pass

# brume légère pour l'horizon
fog = bpy.data.materials.new("Brume")
nt = fog.node_tree
nt.nodes.clear()
vo = nt.nodes.new("ShaderNodeVolumePrincipled")
vo.inputs["Color"].default_value = (0.75, 0.78, 0.83, 1)
vo.inputs["Density"].default_value = 0.012
out = nt.nodes.new("ShaderNodeOutputMaterial")
nt.links.new(vo.outputs[0], out.inputs["Volume"])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 2))
box = bpy.context.active_object
box.scale = (16, 16, 4)
box.data.materials.append(fog)
box.visible_shadow = False
sc.cycles.volume_bounces = 0

# matériau grey shader : gris neutre, même displacement et même normal map
orig = g.data.materials[0]
grey = orig.copy()
grey.name = "Grey_Shader"
gn = grey.node_tree
bs = next(n for n in gn.nodes if n.type == "BSDF_PRINCIPLED")
for s in ("Base Color", "Roughness", "Subsurface Weight"):
    for l in list(bs.inputs[s].links):
        gn.links.remove(l)
bs.inputs["Base Color"].default_value = (0.42, 0.42, 0.42, 1)
bs.inputs["Roughness"].default_value = 0.65
bs.inputs["Subsurface Weight"].default_value = 0.0


def cam(name, loc, target, lens):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.01
    co = bpy.data.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return co


wide = cam("Cam_Vue_Large", (0.4, -6.2, 1.7), (0.0, 1.5, 0.0), 24)
tq = bpy.data.objects["Cam_Trois_Quarts"]
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
sc.cycles.samples = 128

jobs = [
    (wide, orig, True, "rendu_vue_large"),
    (wide, grey, True, "rendu_vue_large_gris"),
    (tq, grey, False, "rendu_trois_quarts_gris"),
]
for camera, mat, use_fog, name in jobs:
    g.data.materials[0] = mat
    box.hide_render = not use_fog
    sc.camera = camera
    sc.render.filepath = os.path.join(HERE, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU OK", name, flush=True)
