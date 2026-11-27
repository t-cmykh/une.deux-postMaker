# Sol de champ de bataille médiéval — boue piétinée et neige fondante

Asset de surface façon scan (type Megascans), 100 % procédural, sans aucun accessoire.
Généré par `sol_bataille_asset.py` (Blender 5.2 LTS).

- Dalle de **3 × 3 m**, **raccordable sans couture** (voir `apercu_raccord_2x2.jpg`)
- Cartes **4096 × 4096** → **0,73 mm par pixel**

## Cartes (`maps/`)

| Fichier | Contenu | Espace colorimétrique |
|---|---|---|
| `Sol_Bataille_4K_Albedo.jpg` | couleur | sRGB |
| `Sol_Bataille_4K_Height.png` | hauteur 16 bits | Non-Color |
| `Sol_Bataille_4K_Normal.png` | normal map OpenGL (+Y, Blender/Unity) | Non-Color |
| `Sol_Bataille_4K_Roughness.jpg` | rugosité | Non-Color |
| `Sol_Bataille_4K_AO.jpg` | occlusion ambiante | Non-Color |
| `Sol_Bataille_4K_Mask.png` | R = neige, G = eau, B = glace | Non-Color |

**Displacement** : échelle **0,1036 m**, niveau milieu **0,2566** (le 0 du sol).
Les valeurs exactes sont dans `Sol_Bataille_4K_infos.json`.
Pour Unreal ou d'autres moteurs en DirectX, inverser le canal vert de la normal map.

## Ce qu'il contient

- **Boue** : relief retourné et piétiné, mottes arrachées, miettes de terre, traînées de glissement,
  argile claire sur les crêtes sèches, boue sombre et luisante dans les creux.
- **Empreintes** :
  - bottes médiévales sans talon (semelle souple, plis du cuir, bourrelet de boue chassée,
    lèvre arrachée devant la pointe, appui variable sur le talon ou la pointe) ;
  - sabots ferrés (rainure du fer, étampures, fourchette), dont une glissade ;
  - empreintes anciennes adoucies et empreintes fraîches.
- **14 000 cailloux** (silex, grès, basalte, calcaire) en partie enfoncés, avec une pellicule de boue.
- **Débris végétaux** : 2 600 brins de paille, des brindilles, des feuilles pourries trouées.
- **Neige fondante** : plaques à bords grenus et effondrés, neige granuleuse, éclaboussures de boue,
  neige tassée et grise dans les empreintes.
- **Eau et glace** : eau stagnante boueuse dans les creux, glace givrée et craquelée, auréoles humides.

## Scène Blender

`sol_bataille.blend` contient :
- la dalle répétée 3 × 3, avec displacement réelle en subdivision adaptative (Cycles) ;
- un éclairage d'hiver couvert ;
- trois caméras : vue de dessus, trois-quarts, macro.

Les cartes sont liées en chemins relatifs : il faut garder le dossier `maps/` à côté du `.blend`.

## Régénérer

```bash
blender -b -P sol_bataille_asset.py -- --res 4096               # cartes + scène + rendus
blender -b -P sol_bataille_asset.py -- --res 1024 --preview     # aperçu rapide
blender -b -P sol_bataille_asset.py -- --res 8192 --maps-only   # cartes 8K seules (~0,37 mm/px)
```
