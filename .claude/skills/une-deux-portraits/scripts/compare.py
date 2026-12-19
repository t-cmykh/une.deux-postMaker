#!/usr/bin/env python3
"""Contrôle d'une image générée par rapport à sa source.

Usage : python3 -I compare.py SOURCE GENEREE OUT_PREFIX
Écrit OUT_PREFIX_cmp.jpg (source | générée, même hauteur) et OUT_PREFIX_edges.jpg :
les 4 bords de l'image générée (bandes de 260px, gauche/droite/haut/bas, avec
graduations rouges tous les 20px, grandes tous les 100px). Les bords droit et
bas sont retournés pour que la graduation parte toujours du bord de l'image :
on lit directement combien de pixels de marge papier/blanc il faut couper.
"""
import sys
from PIL import Image, ImageDraw

src, gen, out = sys.argv[1], sys.argv[2], sys.argv[3]
a = Image.open(src).convert('RGB'); b = Image.open(gen).convert('RGB')
h = 900
a = a.resize((int(a.width * h / a.height), h)); b2 = b.resize((int(b.width * h / b.height), h))
c = Image.new('RGB', (a.width + b2.width + 20, h), 'white')
c.paste(a, (0, 0)); c.paste(b2, (a.width + 20, 0)); c.save(out + '_cmp.jpg', quality=85)

N = 260; W, H = b.size
def tick(t, horizontal):
    d = ImageDraw.Draw(t)
    for v in range(0, N, 20):
        if horizontal: d.line([(v, 0), (v, 12 if v % 100 else 30)], fill='red', width=2)
        else: d.line([(0, v), (12 if v % 100 else 30, v)], fill='red', width=2)
    return t
L = tick(b.crop((0, H // 2 - 300, N, H // 2 + 300)), True)
R = tick(b.crop((W - N, H // 2 - 300, W, H // 2 + 300)).transpose(Image.FLIP_LEFT_RIGHT), True)
T = tick(b.crop((W // 2 - 300, 0, W // 2 + 300, N)), False)
B = tick(b.crop((W // 2 - 300, H - N, W // 2 + 300, H)).transpose(Image.FLIP_TOP_BOTTOM), False)
s = Image.new('RGB', (N * 2 + 620 * 2, 620), 'blue')
s.paste(L, (0, 0)); s.paste(R, (N + 10, 0)); s.paste(T, (2 * N + 20, 0)); s.paste(B, (2 * N + 20 + 610, 0))
s.save(out + '_edges.jpg', quality=85)
print(out + '_cmp.jpg', out + '_edges.jpg', f'{W}x{H}')
