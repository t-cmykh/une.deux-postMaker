#!/usr/bin/env python3
"""Protège les coupures de lignes du script batch avec des espaces insécables (U+00A0).

Usage : python3 -I nbsp.py SCRIPT_IN SCRIPT_OUT [GROUPES.txt]

Règles automatiques (typographie française) sur les titres « Slide N — ** … ** »
et les corps de texte (jamais sur les en-têtes « Slide N — » / « CTA — Nom ») :
  - un mot court (1-2 lettres, ou les/une/des/aux/du) reste collé au mot suivant
    (« à Lyon », « le maillot », « en 2004 ») : pas de « le / garçon » en fin de ligne ;
  - les guillemets restent collés à leur contenu (« vomi ») ;
  - espace insécable avant « : », « ; », « ? » et « ! » quand une espace les
    précède (« Spiegel : ») ;
  - plus de règle « pas de mot seul en fin de paragraphe » (retirée le
    20/12/2026) : elle renvoyait la ligne trop tôt au milieu d'une phrase,
    ce que le Directeur refuse (skill §6, point 4).
GROUPES.txt (optionnel) : une expression par ligne à garder sur une seule
ligne (ex. « Trois hommes armés », « hors de la voiture », « Paris contre
Châteauroux. »). Pour un titre, découper en groupes revient à choisir ses
retours à la ligne : l'éditeur coupe entre deux groupes, jamais dedans.

L'éditeur ne respecte les insécables que si export_carousel.js est utilisé
(il patche le découpage des mots dans la page, sans modifier le fichier).
"""
import re, sys
N = '\u00a0'
src = open(sys.argv[1], encoding='utf8').read()
groups = []
if len(sys.argv) > 3:
    groups = [g.strip() for g in open(sys.argv[3], encoding='utf8') if g.strip()]

def bind(t, body):
    for g in sorted(groups, key=len, reverse=True):
        t = t.replace(g, g.replace(' ', N))
    t = re.sub(r"« ", "«" + N, t); t = re.sub(r" »", N + "»", t)
    t = re.sub(r"(?<![\w'’])([A-Za-zÀ-ÿ]{1,2}|les|une|des|aux|du|Les|Une|Des|Aux|Du) (?=[^ ])",
               lambda m: m.group(1) + N, t)
    t = re.sub(r" ([:;?!])", N + r"\1", t)
    return t

out, in_cta = [], False
for ln in src.split('\n'):
    m = re.match(r'^(\s*(?:Slide\s+\d+|CTA)\s*[—\-]\s*)(.*)$', ln, re.I)
    if m:
        in_cta = m.group(1).strip().upper().startswith('CTA')
        out.append(ln if in_cta else m.group(1) + bind(m.group(2), False)); continue
    if not ln.strip() or ln.strip() == '⸻' or ln.startswith('POST'):
        out.append(ln); continue
    out.append(bind(ln, True))
open(sys.argv[2], 'w', encoding='utf8').write('\n'.join(out))
print(sys.argv[2])
