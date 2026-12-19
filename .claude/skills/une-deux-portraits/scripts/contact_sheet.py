#!/usr/bin/env python3
"""Aperçu du carrousel exporté : python3 -I contact_sheet.py ZIP_OU_DOSSIER OUT.jpg
Dézippe si besoin (dans un dossier voisin <zip>_png/) et assemble les slides en 2 rangées de 5."""
import sys, os, glob, zipfile
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
if src.endswith('.zip'):
    d = src[:-4] + '_png'; os.makedirs(d, exist_ok=True); zipfile.ZipFile(src).extractall(d); src = d
fs = sorted(glob.glob(os.path.join(src, '*.png')))
cols = 5; rows = (len(fs) + cols - 1) // cols
sh = Image.new('RGB', (540 * cols, 720 * rows), 'white')
for i, f in enumerate(fs):
    sh.paste(Image.open(f).convert('RGB').resize((540, 720)), ((i % cols) * 540, (i // cols) * 720))
sh.save(out, quality=85); print(out, len(fs), 'slides ; PNG dans', src)
