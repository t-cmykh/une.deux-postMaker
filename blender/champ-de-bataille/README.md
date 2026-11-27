# Champ de bataille médiéval — boue et neige (Blender)

Scène entièrement procédurale (aucune texture externe), générée par
`champ_bataille.py` avec Blender 5.2 LTS.

## Fichiers

- `champ_bataille.blend` : la scène prête à ouvrir dans Blender (Cycles).
- `rendu_large.png` / `rendu_rapproche.png` : rendus 1920×1080 des deux caméras.
- `champ_bataille.py` : le script qui reconstruit tout (pour modifier la
  graine, la densité d'empreintes, la quantité de neige, etc.).

## Régénérer

```bash
blender -b -P champ_bataille.py                 # scène complète + rendus
blender -b -P champ_bataille.py -- --preview    # aperçu rapide basse résolution
blender -b -P champ_bataille.py -- --no-render  # juste le .blend
```

## Contenu

**Terrain** : 30 × 30 m, maillage 1201 × 1201 (un sommet tous les 2,5 cm, ~1,4 M de sommets).
- relief ondulé (fBm avec distorsion de domaine), mottes, boue retournée à arêtes vives là où le sol a été piétiné ;
- deux paires d'ornières de charrette avec bourrelets latéraux et milieu creusé par les chevaux ;
- 5 zones de mêlée en cuvette ;
- ~3 700 empreintes de bottes (colonnes en marche + piétinement chaotique) et ~370 empreintes de sabots, avec fond irrégulier et rebords de boue repoussée ;
- couche de neige lissée sur les zones peu piétinées et les crêtes, neige tassée et souillée dans les empreintes ;
- flaques à surface plane qui remplissent ornières et empreintes, dont certaines gelées (glace givrée et craquelée).

**Matériau du sol** piloté par des attributs du maillage (`snow`, `wet`, `puddle`, `traffic`, `prints`) :
boue (terre sombre / argile claire, gravillons, brins de paille, humidité qui assombrit et fait briller),
eau, glace, neige (subsurface, scintillement, neige fondue et sale sur les bords).

**Accessoires** : ~45 flèches d'une même volée (plantées ou brisées) et flèches couchées, épée fichée à la lisière de la neige,
lance brisée, deux boucliers ronds peints (peinture écaillée, umbo, rivets, entailles), chapeau de fer rouillé et cabossé,
roue de charrette brisée, planches, ~140 pierres, ~650 touffes d'herbe morte.

**Ambiance** : ciel d'hiver couvert, soleil bas rasant, brume volumétrique légère.
