#!/usr/bin/env python3
"""Construit la planche de validation Higgsfield (données de l'onglet Validation) d'un post Portraits.

Usage : python3 -I build_board.py slides.json OUT_DIR "Nom Complet" [VERSION] [POST]

slides.json : liste, une entrée par slide photo (pas le CTA), dans l'ordre :
  [{"title": "Le Savoyard", "src": "/chemin/source.jpg", "gen": "/chemin/generee.png",
    "tag": "nouvelle version"}, ...]       # tag optionnel, affiché à côté du titre
VERSION (entier, défaut 1) : à incrémenter à chaque reconstruction après une
régénération, pour que le navigateur ne réaffiche pas l'ancienne image en cache.

POST : identifiant du post (défaut : AAAA-MM-JJ du jour + nom), par ex.
« 2026-12-21-mertesacker ». Les décisions de chaque post sont rangées sous cet
identifiant (docs « <POST>_sNN », champ post, collection « decisions »).

Produit OUT_DIR/planche.json + OUT_DIR/img/srcNN.jpg et genNN.jpg (JPEG ≤ 900/1200px),
à envoyer (publish_files, mode patch) sur l'artefact « La rédaction une·deux »,
dont l'onglet Validation affiche la planche (cf. SKILL.md §5).
"""
import datetime, json, os, re, sys, unicodedata
from PIL import Image
slides = json.load(open(sys.argv[1], encoding='utf8'))
out, name = sys.argv[2], sys.argv[3]
v = sys.argv[4] if len(sys.argv) > 4 else '1'
def slugify(t):
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode()
    return re.sub(r'[^a-z0-9]+', '-', t.lower()).strip('-')
post = sys.argv[5] if len(sys.argv) > 5 else f"{datetime.date.today():%Y-%m-%d}-{slugify(name.split()[-1])}"
post = slugify(post)
os.makedirs(os.path.join(out, 'img'), exist_ok=True)
data = []
for i, s in enumerate(slides, 1):
    n = f'{i:02d}'
    a = Image.open(s['src']).convert('RGB'); a.thumbnail((900, 900)); a.save(f'{out}/img/src{n}.jpg', quality=82)
    b = Image.open(s['gen']).convert('RGB'); b.thumbnail((900, 1200)); b.save(f'{out}/img/gen{n}.jpg', quality=82)
    data.append([s['title'], s.get('tag', '')])
json.dump({'post': post, 'nom': name, 'version': str(v), 'slides': data},
          open(os.path.join(out, 'planche.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(out, len(data), 'slides')
