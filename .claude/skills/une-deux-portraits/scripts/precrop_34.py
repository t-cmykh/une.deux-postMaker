#!/usr/bin/env python3
"""Pré-recadre une photo source en 3:4 autour du sujet AVANT Higgsfield.

Usage : python3 -I precrop_34.py IN OUT CENTRE_X [CENTRE_Y]
(CENTRE_X/Y en fraction 0-1 de la largeur/hauteur : où se trouve le joueur).
Utile pour une source très horizontale : sans ça, Nano Banana a tendance à
ajouter du papier vide / rétrécir les sujets pour caser l'image entière en 3:4.
"""
import sys
from PIL import Image
src, dst, cx = sys.argv[1], sys.argv[2], float(sys.argv[3])
cy = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5
im = Image.open(src).convert('RGB'); W, H = im.size
if W / H > 3 / 4:
    w = int(H * 3 / 4); x = min(max(0, int(cx * W - w / 2)), W - w); im = im.crop((x, 0, x + w, H))
else:
    h = int(W * 4 / 3); y = min(max(0, int(cy * H - h / 2)), H - h); im = im.crop((0, y, W, y + h))
im.save(dst, quality=95); print(dst, im.size)
