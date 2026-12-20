#!/usr/bin/env python3
"""Construit la planche de validation Higgsfield (page interactive) d'un post Portraits.

Usage : python3 -I build_board.py slides.json OUT_DIR "Nom Complet" [VERSION] [POST]

slides.json : liste, une entrée par slide photo (pas le CTA), dans l'ordre :
  [{"title": "Le Savoyard", "src": "/chemin/source.jpg", "gen": "/chemin/generee.png",
    "tag": "nouvelle version"}, ...]       # tag optionnel, affiché à côté du titre
VERSION (entier, défaut 1) : à incrémenter à chaque reconstruction après une
régénération, pour que le navigateur ne réaffiche pas l'ancienne image en cache.

POST : identifiant du post (défaut : AAAA-MM-JJ du jour + nom), par ex.
« 2026-12-21-mertesacker ». La planche est UN SEUL artefact réutilisé pour tous
les Portraits : les décisions de chaque post sont rangées sous cet identifiant
(docs « <POST>_sNN », champ post), si bien qu'un nouveau post démarre vierge
sans effacer les décisions des précédents.

Produit OUT_DIR/index.html + OUT_DIR/img/srcNN.jpg et genNN.jpg (JPEG ≤ 900/1200px).
Publier ensuite OUT_DIR avec publish_files (index.html + toutes les images), puis
declare_capabilities {"db": {}} sur l'artefact : les décisions sont stockées dans
la collection « decisions » (docs sNN : slide, status "ok"|"regen"|"", note).
"""
import datetime, json, os, re, sys, unicodedata
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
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
    label = f'Slide {i}' + (f" · {s['tag']}" if s.get('tag') else '')
    data.append([s['title'], label])
tpl = open(os.path.join(here, '..', 'assets', 'validation-board', 'index.template.html'), encoding='utf8').read()
short = name.split()[-1] if ' ' in name else name
page = (tpl.replace('__SLIDES_JSON__', json.dumps(data, ensure_ascii=False).replace('<', '\\u003c'))
        .replace('__NAME__', name).replace('__SHORT__', short)
        .replace('__COUNT__', str(len(data))).replace('__V__', f'{post}-{v}').replace('__POST__', post))
open(os.path.join(out, 'index.html'), 'w', encoding='utf8').write(page)
print(out, len(data), 'slides')
