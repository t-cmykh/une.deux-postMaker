---
name: une-deux-portraits
description: >
  Produire de bout en bout un carrousel de la série PORTRAITS de une·deux
  (@une.deux) à partir du brouillon Gmail audité d'un joueur : report des
  corrections de l'audit dans le brouillon, recherche des photos du joueur
  (Getty), validation des photos avec Thomas, génération Higgsfield Nano
  Banana Pro (3:4, 2K, prompt « magazine vintage » figé), contrôle fidélité +
  recadrage des bords, planche de validation interactive, puis export des
  slides avec l'éditeur de séries (editeurs/editeur-series.html). À utiliser
  dès que Thomas parle d'un post / carrousel / slides « Portraits » ou
  « portrait de [joueur] », d'un « brouillon audité » à mettre en slides,
  de générer les images Higgsfield / Nano Banana pour un portrait, ou de
  « lancer l'éditeur de série pour la série portraits » — même s'il ne
  nomme pas ce skill. Ne couvre PAS la rédaction / vérification factuelle du
  texte (skill une-deux-post, SKILL.md à la racine) ni les reels vidéo
  « Ce jour-là » (CLAUDE.md).
---

# une·deux — Carrousel série Portraits

Ce skill transforme un brouillon **déjà rédigé et audité** (texte fact-checké
par les Routines « une.deux - post Portraits » puis « Audit indépendant
Portraits », cf. SKILL.md racine) en carrousel prêt à publier : 9 slides photo
+ 1 slide CTA, 1080×1440 (3:4), exportées par l'éditeur de séries.

Workflow validé avec Thomas sur le post Fabrice Fiorèse (19 décembre 2026).
Les étapes s'enchaînent dans l'ordre ; **deux points d'arrêt attendent
Thomas** (choix des photos, planche de validation Higgsfield) — ne jamais les
sauter, ils évitent de dépenser des crédits ou de livrer un carrousel sur de
mauvaises images.

Langue : tout échange avec Thomas se fait en français.

## Dans la rédaction à 19 agents

Depuis le 20 décembre 2026, ce skill est aussi la recette de la rédaction
`t-cmykh/une-deux-redaction`, qui le répartit entre ses agents sans le
recopier (section « Production d'un Portraits » de son `CLAUDE.md`) :
§1 → Rédacteur Portraits, Secrétaire de rédaction et Vérificateur (le texte
vient alors de la copie vérifiée du dossier `travail/`, pas d'un brouillon
Gmail audité) ; §2 à §5 → Iconographe, en trois appels séparés par les deux
validations de Thomas (planche de contrôle = l'artefact permanent du
§5) ; §6 → Maquettiste ; §7 → session principale.
Le dossier de travail `$W` y est `travail/AAAA-MM-JJ/portraits/images/`.
Toute modification de ce skill vaut pour les deux usages.

Scripts du skill : `.claude/skills/une-deux-portraits/scripts/` (noté
`$SK` ci-dessous). Travailler dans le dossier scratchpad de la session (noté
`$W`), jamais dans le dépôt : images, scripts batch et ZIP sont des
intermédiaires. Lancer les scripts Python avec `python3 -I`.

## 1. Brouillon audité → slides corrigées (Gmail)

1. Dans le Gmail une·deux, trouver le brouillon : `list_drafts` (vue complète,
   résultat volumineux → lire le fichier avec jq) en filtrant le sujet
   `PORTRAIT — <Nom>`. Sujets possibles : `✅ AUDITÉ · 📲 PORTRAIT — <Nom>`,
   `⚠️ AUDITÉ — CORRECTIONS REQUISES · 📲 PORTRAIT — <Nom>`.
2. Structure du corps : `POST : <NOM>` · blocs `Slide N — <titre>` + corps,
   séparés par `⸻` · `LÉGENDE` · `SOURCES PRINCIPALES` · `FICHE DE SOURCES
   (interne)` · `🔍 AUDIT INDÉPENDANT` (verdict par slide ✅/🟡/❌) suivi de
   `SLIDES CORRIGÉES` et `LÉGENDE CORRIGÉE` (prêtes à copier-coller, seulement
   pour les 🟡/❌).
3. Remplacer dans les blocs Slide/Légende le texte des slides 🟡/❌ par la
   version corrigée — mot pour mot, sans réécrire le reste. Ajouter en tête de
   la section audit une note listant les corrections appliquées, retirer les
   blocs « SLIDES CORRIGÉES / LÉGENDE CORRIGÉE » devenus redondants, et passer
   le sujet à `✅ AUDITÉ — CORRIGÉ · 📲 PORTRAIT — <Nom>` (`update_draft`).
   Le corps HTML de Gmail contient des liens enveloppés
   `https://www.google.com/url?q=…` : les déballer (vraie URL) en réécrivant.
4. **Slide 10 = slide CTA** (pas de photo). Format, sur le modèle du
   brouillon Déhu :
   ```
   CTA — <Prénom Nom>
   <une phrase récap du portrait, reprise du texte, aucun fait nouveau>
   Tous les jours on brosse le portrait d'une légende du foot!
   ```
   Mettre aussi ce texte dans la slide 10 du brouillon si Thomas le demande.

### Écriture : des phrases complètes (règle de Thomas, 20 décembre 2026)

Le corps des slides et la phrase récap du CTA s'écrivent en **phrases
complètes**, avec sujet et verbe. Interdit : les fragments nominaux et les
phrases hachées façon dépêche — « 2006. Demi-finale de Coupe du monde. »,
« Mai 2017, finale de FA Cup contre Chelsea. », « Per Mertesacker. » en
ouverture, « Sur l'après-carrière : « … » », une signature « Prénom Nom, au
Journal, en 2018. » seule sur sa ligne. On écrit plutôt « En 2006,
l'Allemagne perd sa demi-finale… », « Le 27 mai 2017, Arsenal joue la finale
de la FA Cup contre Chelsea. ». Une citation s'introduit par une phrase qui a
son verbe (« Il le raconte au Spiegel en 2018 : « … » »). Les **titres**
restent des titres courts, mais sans enchaînement de bribes séparées par des
points. Le modèle Battiston date d'avant cette règle : il en contient
(« Patrick Battiston. Défenseur lorrain… ») et ne fait pas foi sur ce point.

## 2. Photos sources (Getty) → validation Thomas

- Une photo **du joueur** par slide 1-9, qui illustre la slide (club / époque /
  événement du texte). Images sous licence acceptées : c'est un usage test /
  préparation, l'image finale est régénérée par IA.
- **Slide 1 : le joueur en maillot**, plan serré lisible (c'est la
  couverture) — pas de photo en civil.
- Recherche : `python3 -I $SK/getty_search.py $W/cand "prenom nom" "prenom nom club" … --pages 3`
  → vignettes 612px, `candidates.json` (id, date, légende) et
  `contact_sheet.jpg`. Lire les légendes pour dater/situer chaque photo
  (Bing/DuckDuckGo/Wikimedia ne marchent pas en headless ici).
- S'il n'existe aucune photo d'une époque (ex. Lyon 1996-97 pour Fiorèse),
  prendre la plus proche cohérente avec le texte et **le dire à Thomas**.
- Copier les choix dans `$W/src/s01.jpg … s09.jpg`, faire une planche
  numérotée (slide → photo, avec l'id Getty) et **attendre la validation de
  Thomas** avant toute génération.
- Source très horizontale ou sujet petit/excentré : pré-recadrer en 3:4
  autour du joueur (`python3 -I $SK/precrop_34.py in.jpg out.jpg <cx> [cy]`)
  avant la génération. Sinon Nano Banana « case » toute l'image en 3:4 : bande
  de papier vide, sujets rétrécis, visages altérés (vécu sur Fiorèse slide 3).

## 3. Génération Higgsfield

- Avant de générer : `get_memory` une fois. Coût : 2 crédits / image.
- Envoi des sources : `media_import_url` avec l'URL Getty (le plus simple), ou
  pour un fichier local `media_upload` → `curl -X PUT` du fichier → `media_confirm`.
- `generate_image_batch`, une requête par slide (index = numéro de slide),
  params : `model: "nano_banana_pro"`, `aspect_ratio: "3:4"`,
  `resolution: "2k"`, `use_case: "people_lifestyle"`, `use_unlim: false`,
  `medias: [{value: <media_id>, role: "image_references"}]`, et ce prompt
  **exact, sans rien changer** :

  > Natural rich colors photography, soft directional lighting carving the facial features, shallow depth of field. Vintage glossy magazine page texture: aged paper with creases, wrinkles and fold marks, crumpled glossy surface catching light with subtle specular sheen, slightly faded muted ink colors, subtle misregistration and offset-print imperfections, the tactile worn quality of an old football magazine from the 70s–80s. Editorial press photography style. No magazine layout, no text, no logos, no graphic overlays. Exact input image

- `jobs_wait` (≤ 15 s par appel) jusqu'à ce que tout soit terminé ; le job
  affiche le modèle « nano_banana_2 », c'est normal. Télécharger chaque
  `result_url` (PNG 1792×2400) dans `$W/gen/sNN_raw.png`. Garder la
  correspondance slide → media_id : elle resservira pour régénérer.

## 4. Contrôle de fidélité + recadrage des bords

Pour chaque slide : `python3 -I $SK/compare.py $W/src/sNN.jpg $W/gen/sNN_raw.png $W/chk/sNN`
puis lire `sNN_cmp.jpg` et `sNN_edges.jpg` avec Read.

- **Fidélité** (`_cmp`) : même personne / visage, même pose, même cadrage,
  mêmes éléments (ballon, adversaires, décor). Écarts mineurs tolérés (couleurs
  passées, logos atténués par le « no logos » du prompt). Écart réel (sujet
  rétréci, papier vide ajouté, visage changé, élément inventé ou disparu) →
  régénérer d'office cette slide (pré-recadrage §2 si la source est
  horizontale) et le signaler à Thomas.
- **Bords** (`_edges`, graduations rouges tous les 20px depuis le bord) :
  repérer marge blanche, bande de papier crème, coin plié. Rogner :
  `python3 -I $SK/crop_borders.py $W/gen/sNN_raw.png $W/gen/sNN.png G H D B`
  (pixels + ~10 de sécurité ; recadre ensuite au centre en 3:4 exact). Sans
  défaut visible, rogner quand même `12 16 12 16`. Revérifier avec
  `compare.py` sur le fichier rogné.
- `$W/gen/sNN.png` (rogné) est l'image qui part dans la planche et dans
  l'éditeur.

## 5. Planche de validation interactive (point d'arrêt Thomas)

Thomas valide chaque image générée sur une page côte à côte « image de base |
image générée », avec boutons **Valider / À régénérer** et une note.

**Un seul artefact de contrôle, mis à jour à chaque post — ne jamais en créer
un nouveau** (demande de Thomas, 20 décembre 2026). Artefact permanent :
slug `c164924a-f4ec-4b69-8219-54a5beb0946c`
(https://claude.ai/artifact/Qt6bhJqatPa62z4pAtp2gB). Chaque post le
republie avec ses propres images et prend le titre « Validation Higgsfield —
<Prénom Nom> » ; Thomas garde toujours le même lien. Les décisions sont
rangées par post dans la collection `decisions` (docs `<POST>_sNN`, champ
`post`) : la page n'affiche que celles du post en cours, l'historique des
posts précédents reste en base sans polluer la planche.

**Exemple de référence (ne jamais le republier ni le modifier)** : la
planche Patrick Battiston, slug `6f086a30-4809-4479-b7df-28c7fa35f553`
(https://claude.ai/artifact/EiEAzEyLUyYENY2Z9Td6Sv), 9 images validées. Copie
des images dans `assets/exemples/battiston/img/` (`srcNN.jpg` = photo de
base, `genNN.jpg` = rendu validé) : c'est le rendu attendu (magazine papier
vieilli, pliures, grain, couleurs passées, joueur fidèle à la photo).
Le carrousel final de cet exemple (sortie de l'éditeur de séries) est dans
`assets/exemples/battiston/apercu.jpg`, avec le `script.txt` et le
`groupes.txt` qui l'ont produit : c'est la référence de format pour le §6
(titres encadrés, slide 1 titre seul, CTA).

1. Écrire `$W/board_slides.json` :
   `[{"title": "<titre slide>", "src": "$W/src/s01.jpg", "gen": "$W/gen/s01.png"}, …]`
   (9 entrées ; `"tag": "nouvelle version"` sur une slide régénérée).
2. `python3 -I $SK/build_board.py $W/board_slides.json $W/board "<Prénom Nom>" 1 <POST>`
   — `POST` = `AAAA-MM-JJ-<nom>` (date de publication + nom de famille sans
   accent, ex. `2026-12-21-mertesacker`) ; par défaut le script le calcule
   avec la date du jour. Garder le même `POST` pour toutes les versions d'un
   même post.
3. Artefact (lire `guide` topic pages une fois par session si pas fait) :
   `get_artifact` sur le slug permanent pour lire sa version live, puis
   `publish_files` **avec ce slug** et `base_version` = cette version,
   `mode: "replace"`, `index.html` + les 18 images `img/srcNN.jpg`,
   `img/genNN.jpg` du post, `title` « Validation Higgsfield — <Prénom Nom> »
   (mode replace retire les images du post précédent). Si la capacité db
   n'est plus déclarée (`read_declaration`), `declare_capabilities`
   `{"db": {}}`. Donner le lien à Thomas et **attendre**.
4. Lire les décisions : `db_list` collection `decisions`, ne garder que les
   docs dont `post` = le POST en cours (`<POST>_sNN` : `status` `ok` |
   `regen` | `""`, `note`). Thomas peut aussi coller le récap texte
   (« Slide N : VALIDÉE / À RÉGÉNÉRER — note ») : les deux font foi.
5. Pour chaque `regen` : relancer la génération (même prompt, même media_id ;
   si la note demande autre chose — garder un élément, autre cadrage — adapter
   la source, jamais le prompt), refaire §4, puis reconstruire la planche avec
   `tag: "nouvelle version"`, VERSION+1 et **le même POST**, republier sur le
   même slug (`publish_files` patch : `index.html` + les `img/genNN.jpg`
   changés, `base_version` = dernière version) et remettre ces décisions en
   attente (`db_write` op `update` sur `<POST>_sNN` `{status:"", note:""}`
   avec `ifVersion`). Recommencer jusqu'à 9 validées.

## 6. Slides avec l'éditeur de séries

### Script batch (`$W/script.txt`)

```
POST : <NOM EN CAPITALES>

Slide 1 — **<titre>**

⸻

Slide 2 — **<titre>**
<corps, une ligne par paragraphe, texte du brouillon corrigé mot pour mot>

⸻
…
Slide 9 — **<titre>**
<corps>

⸻

CTA — <Prénom Nom>
<phrase récap>
Tous les jours on brosse le portrait d'une légende du foot!
```

Règles de mise en page voulues par Thomas :
- **Titres entièrement encadrés** : tout le titre entre `**…**` (sinon
  l'éditeur n'encadre que les 2 derniers mots).
- **Jamais de point à la fin d'un titre** (retirer le `.` final ; un point
  interne qui sépare deux phrases reste).
- Slide 1 : titre seul (pas de corps), c'est la couverture.
- **CTA : titre NON encadré** — la série Portraits a la couleur de signature
  crème, un encadré crème sur le fond crème du CTA serait invisible. Corps du
  CTA : 4 lignes max à l'écran (au-delà, l'éditeur tronque) — d'où la seule
  phrase récap + la phrase fixe.
- **Saturation 100 %** : forcée par le mode batch, rien à faire.
- **Assombrissement du bas : valeur par défaut de l'éditeur (78 %)** — ne pas
  le modifier (Thomas a confirmé après un essai à 0 %, où le texte devenait
  illisible sur les photos claires). `--dark` n'existe que sur demande
  explicite.

### Coupures de lignes (pas de mot coupé bizarrement)

L'éditeur passe à la ligne à n'importe quelle espace. On tient les groupes de
mots avec des espaces insécables :

1. `python3 -I $SK/nbsp.py $W/script.txt $W/script_nbsp.txt [$W/groupes.txt]`
   applique les règles typographiques (mot court collé au suivant, guillemets,
   pas de mot seul en fin de paragraphe).
2. `groupes.txt` (une expression par ligne) sert à choisir les retours à la
   ligne des titres — l'éditeur coupe entre deux groupes, jamais dedans — et à
   tenir les expressions du corps qui ne doivent pas se séparer. Exemples
   validés : titre 1 → `Trois hommes armés` / `l'ont enlevé.` / `Il s'est
   jeté` / `hors de la voiture` ; titre 5 → `Paris vient` / `le chercher` ;
   corps → `Coupe de France,`, `Stade de France.`, `Un an plus tard,`,
   `Paris contre Châteauroux.`.
3. Les insécables ne fonctionnent qu'avec `export_carousel.js` (il patche le
   découpage des mots dans la page, sans toucher au fichier du dépôt).
4. **Pas de retour à la ligne en milieu de phrase sans justification** (règle
   de Thomas, 20 décembre 2026). Dans le corps, une ligne ne s'arrête avant
   le bord que si la phrase est finie ; en milieu de phrase, elle va jusqu'au
   bord de la colonne. Seule justification admise : ne pas séparer un nom
   propre, une date, un nombre et son unité, ou un mot court du suivant. Donc,
   dans `groupes.txt`, pour le corps, uniquement des groupes de 2 à 3 mots de
   ce type (« Arsène Wenger », « 27 mai 2017 », « 37 minutes ») — jamais un
   long groupe (« de l'académie d'Arsenal, en 2018, ») qui renvoie la ligne
   trop tôt. Les coupures choisies restent libres dans les **titres**. Au
   contrôle, relire chaque ligne de corps : une ligne visiblement courte
   suivie de la suite de la même phrase est un défaut à corriger (retirer ou
   raccourcir le groupe en cause). Le `groupes.txt` du modèle Battiston date
   d'avant cette règle (« France-RFA à Séville. », « Coupe du monde, ») et
   ne fait pas foi sur ce point.

### Export

```bash
node $SK/export_carousel.js --script $W/script_nbsp.txt --images $W/gen --out $W/carrousel.zip
python3 -I $SK/contact_sheet.py $W/carrousel.zip $W/apercu.jpg
```
(`--images` : dossier avec `s01.png … s09.png`, une par slide photo, dans
l'ordre.) Le ZIP contient `unedeux-portraits-01.png … 09.png` +
`unedeux-portraits-10-cta.png`.

### Contrôle avant livraison

Lire `apercu.jpg` puis au besoin chaque PNG en pleine résolution. Vérifier :
titres encadrés en entier, aucun point final ; **aucune coupure bizarre**
(article ou préposition en fin de ligne, mot seul en dernière ligne, nom propre
ou chiffre séparé de son mot, « hors de / la voiture ») ; corps entièrement
visible ; CTA lisible. Une coupure gênante → ajouter un groupe dans
`groupes.txt`, relancer `nbsp.py` + l'export, revérifier.

## 7. Livraison

`SendUserFile` : `apercu.jpg` + le ZIP. Message à Thomas, en français, court :
- résultat du contrôle de fidélité par slide et ce qui a été recadré /
  régénéré (avec les crédits Higgsfield dépensés) ;
- écarts assumés (photo d'une autre époque faute de mieux, CTA non encadré…) ;
- ce qui reste éventuellement à faire (slide 10 du brouillon Gmail, etc.).

Rien n'est committé dans le dépôt : le carrousel est un livrable, pas du code.

**Dossier Drive de livraison (règle de Thomas, 21 décembre 2026)** : une fois
le BAT donné, tout ce qui est livré est rangé dans Google Drive, dossier
partagé `une.deux` → `Livraisons` → `AAAA-MM mois` (ex. `2026-12 décembre`) →
`AAAA-MM-JJ · Série · Sujet` (ex. `2026-12-21 · Portraits · Per Mertesacker`),
avec un sous-dossier par plateforme :
- `Instagram/` : `01.png` … `09.png`, `10-cta.png`, `Légende Instagram.txt` ;
- `Facebook/` : `Image.jpg` (l'image Higgsfield choisie, convertie en JPEG qualité 95 sans sous-échantillonnage, mêmes dimensions — décision de Thomas, 21/12/2026), `Texte Facebook.txt`.
Les textes sont en `.txt` brut, prêts à copier-coller. Envoi avec
`create_file` du connecteur Drive (`disableConversionToGoogleType: true`) ;
limite d'environ 7,5 Mo par fichier : une image Higgsfield 2K en PNG la
dépasse, d'où le JPEG (un zip ne réduit pas un PNG).

## Pièges connus

- Une génération peut sembler correcte en miniature et cacher du papier vide
  ou un sujet rétréci : toujours comparer côte à côte (§4).
- Ne pas modifier `editeurs/editeur-series.html` pour un post : toutes les
  adaptations (insécables) passent par `export_carousel.js`. S'il échoue avec
  « patch miss », l'éditeur a évolué : relire `extractGreenWords`, `wrapBody`,
  `wrapAtSize`, `drawPortraitCover` et ajuster les chaînes patchées.
- En bash, `$'\u00a0'` ne produit pas d'insécable ici (écrit « 00A0 » en
  clair) : passer par Python pour toute manipulation d'insécables.
- En regex Python, `\s` / `\S` traitent l'insécable comme une espace : utiliser
  `[ ]` / `[^ ]` quand on manipule un texte qui en contient.
