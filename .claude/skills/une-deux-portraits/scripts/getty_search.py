#!/usr/bin/env python3
"""Recherche de photos Getty Images (pages de résultats publiques) pour un joueur.

Usage :
  python3 -I getty_search.py OUT_DIR "fabrice fiorese" ["fabrice fiorese psg" ...] [--pages 3]

Pour chaque requête, lit les pages de résultats (tri par date, les plus
anciennes d'abord), extrait le JSON des assets embarqué dans la page,
télécharge les vignettes 612px dans OUT_DIR/<id>.jpg et écrit
OUT_DIR/candidates.json (id, date, légende, orientation, url de la vignette).
Construit aussi OUT_DIR/contact_sheet.jpg (vignettes numérotées par id) pour
la sélection visuelle.
"""
import json, re, subprocess, sys, os, urllib.parse

args = sys.argv[1:]
pages = 3
if '--pages' in args:
    i = args.index('--pages'); pages = int(args[i + 1]); del args[i:i + 2]
out_dir, queries = args[0], args[1:]
os.makedirs(out_dir, exist_ok=True)

found = {}
for q in queries:
    slug = urllib.parse.quote(q.strip().lower().replace(' ', '-'))
    for n in range(1, pages + 1):
        url = f'https://www.gettyimages.fr/photos/{slug}?sort=oldest&page={n}'
        html = subprocess.run(['curl', '-s', '-m', '30', '-A', 'Mozilla/5.0', url],
                              capture_output=True, text=True).stdout
        hits = 0
        # raw_decode lit l'objet JSON entier, quel que soit son dernier champ
        for m in re.finditer(r'\{"altText":', html):
            try:
                a, _ = json.JSONDecoder().raw_decode(html, m.start())
            except Exception:
                continue
            if a.get('assetType') != 'image' or not a.get('id') or not a.get('thumbUrl'):
                continue
            hits += 1
            found[a['id']] = dict(id=a['id'], date=(a.get('dateCreated') or '').strip(),
                                  caption=(a.get('caption') or '')[:220],
                                  orientation=a.get('orientation'), thumb=a['thumbUrl'], query=q)
        print(f'{q!r} page {n}: {hits} images', file=sys.stderr)
        if hits == 0:
            break

for a in found.values():
    p = os.path.join(out_dir, f"{a['id']}.jpg")
    if not os.path.exists(p):
        subprocess.run(['curl', '-s', '-m', '30', '-o', p, a['thumb']])

json.dump(sorted(found.values(), key=lambda a: a['date']),
          open(os.path.join(out_dir, 'candidates.json'), 'w'), ensure_ascii=False, indent=1)

try:
    from PIL import Image, ImageDraw
    items = sorted(found.values(), key=lambda a: a['date'])
    cols, cw, ch = 6, 300, 340
    rows = max(1, (len(items) + cols - 1) // cols)
    sheet = Image.new('RGB', (cols * cw, rows * ch), 'white')
    d = ImageDraw.Draw(sheet)
    for k, a in enumerate(items):
        try:
            im = Image.open(os.path.join(out_dir, f"{a['id']}.jpg")).convert('RGB')
        except Exception:
            continue
        im.thumbnail((cw - 10, ch - 40))
        x, y = (k % cols) * cw, (k // cols) * ch
        sheet.paste(im, (x + 5, y + 5))
        d.text((x + 5, y + ch - 32), f"{a['id']}  {a['date'][:10]}", fill='black')
    sheet.save(os.path.join(out_dir, 'contact_sheet.jpg'), quality=80)
except ImportError:
    pass
print(f'{len(found)} candidats -> {out_dir}/candidates.json')
