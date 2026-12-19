#!/usr/bin/env python3
"""Rogne les marges vides (papier, blanc, coin plié) d'une image générée puis
recadre au centre en 3:4 exact.

Usage : python3 -I crop_borders.py IN OUT GAUCHE HAUT DROITE BAS
(marges en pixels de l'image d'origine, lues sur la vue des bords de compare.py ;
ajouter ~10px de sécurité). Même sans marge visible, 12 12 12 16 est une
rognure de sécurité sans risque.
"""
import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
l, t, r, b = (int(v) for v in sys.argv[3:7])
im = Image.open(src); W, H = im.size
im = im.crop((l, t, W - r, H - b)); w, h = im.size
nh = int(w * 4 / 3)
if nh <= h:
    y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
else:
    nw = int(h * 3 / 4); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
im.save(dst); print(dst, im.size)
