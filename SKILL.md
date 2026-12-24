---
name: une-deux-post
description: >
  Utiliser ce skill dès que Thomas demande de préparer, créer ou conformer un
  post pour une·deux (@une.deux), son média foot Instagram "le foot en deux
  touches". Couvre la production complète d'un post carrousel : script slides,
  fichier script.json prêt pour l'éditeur HTML, prompts photo style presse, et
  légende Instagram. Se déclenche sur "post pour une·deux", "on fait un post",
  "prépare un post sur [pays/joueur]", "article/post arrêt de jeu sur [sujet]",
  ou toute demande de contenu éditorial une·deux. Inclut la vérification
  factuelle obligatoire avant rédaction. Note : la série "L'arrêt de jeu" a un
  livrable et un workflow dédiés, distincts du reste du skill (voir section
  "Format spécifique — série L'arrêt de jeu").
---

# une·deux — Production de post

## Vue d'ensemble

une·deux raconte des histoires foot méconnues en lien avec l'actu (Coupe du
Monde 2026). Posture éditoriale : **l'archiviste-conteur qui exhume**. Format
reine : carrousel narratif exporté en vidéo via l'éditeur HTML de Thomas
(toolkit qui applique l'overlay template sur des photos).

**Règle absolue : vérification web factuelle AVANT toute rédaction.** Chiffres,
citations, dates, palmarès — tout fait cité doit être vérifié. La citation de la
slide G doit être une vraie déclaration sourcée.

### Règle des 3 sources (tout fait, toute série) — OBLIGATOIRE

Tout fait proposé — dans n'importe quel livrable une·deux, pas seulement les
éphémérides *Ce jour-là* — doit être **confirmé par au moins 3 sources
indépendantes** : trois origines distinctes (p. ex. Wikipédia + un média + une
base type RSSSF / FBref / Britannica), pas trois reprises du même article ni
trois miroirs de Wikipédia.

**Constat (27 août 2026) : cette règle, telle qu'appliquée jusqu'ici, laisse
passer des infos fausses.** Le problème n'est pas l'énoncé de la règle, c'est
qu'elle est facile à contourner en silence — vérifier "de mémoire", arrondir
un chiffre, ne jamais noter les liens donc ne jamais pouvoir être audité. Les
points ci-dessous ferment ces trous ; ils s'ajoutent à la règle des 3 sources,
ils ne l'assouplissent jamais :

- **Interdiction de vérifier "de mémoire".** Un fait qui semble connu, ou qui
  correspond à ce que Claude croit savoir de son entraînement, n'est **jamais**
  dispensé de recherche web réelle — l'entraînement peut contenir des erreurs
  propagées, des chiffres arrondis, ou une version d'un fait depuis corrigée.
  Chaque claim doit déclencher un vrai appel d'outil de recherche (web search /
  fetch), pas une reformulation de ce que le modèle pense déjà savoir. Aucun
  appel de recherche fait pour un fait donné = ce fait n'est pas vérifié,
  quelle que soit la confiance apparente.
- **Vérification chiffre par chiffre / lettre par lettre.** Chiffre, date,
  score, orthographe d'un nom propre : comparer la valeur exacte telle qu'elle
  apparaît dans la source, jamais une valeur approximative reconstituée de
  mémoire. Une source qui donne une valeur légèrement différente d'une autre
  est un désaccord à traiter (voir méthode ci-dessous), jamais un arrondi
  silencieux vers la version qui sonne le mieux.
- **Vérifier la fraîcheur/l'autorité de la source, pas seulement son
  existence.** Une source ancienne peut avoir été corrigée depuis (nouvelle
  recherche historique, rectificatif, jugement en appel) — chercher
  explicitement une version plus récente ou une source faisant autorité qui
  contredirait une source plus ancienne, avant de trancher.
- **Citation vérifiée mot pour mot.** Pour toute citation utilisée (slide G,
  L'arrêt de jeu), le texte cité doit être recopié **exactement** tel qu'il
  apparaît dans la source primaire ou une retranscription fiable — jamais
  reformulé, résumé, ou reconstitué de mémoire puis présenté comme citation
  directe.
- **Traçabilité obligatoire sur TOUT livrable, pas seulement les
  éphémérides.** Chaque post (carrousel, reel, L'arrêt de jeu, livrable
  quotidien) est accompagné d'une **fiche de sources interne**, livrée à
  Thomas **systématiquement et au même endroit** que le reste du livrable —
  jamais en pièce séparée à réclamer après coup (voir « Livrables par post »
  et « Livrable quotidien » plus bas). Cette fiche n'est **pas publiée**
  (elle ne remplace pas `LEGENDE.md`/le script). Une fiche vide ou absente
  signifie que la vérification n'a pas été faite : le post n'est pas
  livrable en l'état.

  **Format par claim (révisé le 8 septembre 2026 — remplace l'ancien format
  "une phrase résumant ce que dit la source", jugé insuffisant : un résumé
  peut être écrit sans que la citation exacte ait vraiment été relue) :**
  1. Le claim tel qu'utilisé dans le texte.
  2. Pour chacune des 3 sources : le lien, sa date de publication/mise à
     jour, et une **citation exacte copiée-collée** du passage qui confirme
     le claim (le texte brut de la source entre guillemets — pas une
     paraphrase, pas un résumé). Une source dont on ne peut pas extraire de
     citation exacte ne compte pas pour ce claim.
  3. La ou les requêtes de recherche effectivement utilisées pour trouver
     chaque source — traçabilité de la recherche elle-même, pas seulement du
     résultat, pour qu'une fiche complète en apparence mais bâtie sur une
     seule vraie recherche reste détectable.

  Objectif : que Thomas puisse auditer un claim en quelques secondes (ouvrir
  le lien, Ctrl+F la citation) plutôt que refaire la recherche lui-même.
- **Catégories de sources acceptées / interdites.** Une source ne compte
  pour une des 3 exigées que si elle appartient à une catégorie identifiable
  et vérifiable : site officiel (fédération, club, instance judiciaire),
  média de référence (presse sportive ou généraliste identifiée, agence de
  presse), base de données de référence (RSSSF, FBref, Wikipédia — jamais
  seule, cf. règle d'indépendance ci-dessous), encyclopédie reconnue
  (Britannica, Larousse), ou archive vérifiée (INA, journal d'époque
  numérisé). **Jamais acceptés comme une des 3 sources** : forum, réseau
  social (post, thread, commentaire), blog non signé/anonyme, page sans
  auteur ni date identifiables, ou tout contenu généré par IA. Une source de
  ce type peut orienter une recherche vers la bonne piste mais ne compte
  jamais dans le décompte des 3.
- Si un fait **ne peut pas** être corroboré par 3 sources différentes, il est
  **écarté** : on ne le propose pas dans le brouillon, on ne l'utilise pas dans
  un post.
- Préférer un fait moins spectaculaire mais solidement triple-sourcé à un fait
  fort mais douteux. La fiabilité prime sur le punch.

### Méthode de vérification (pipeline claim par claim)

La règle des 3 sources précise le *nombre* de sources ; ceci précise la
*méthode* — pour éviter les faux ou les points qui auraient dû être nuancés.
À appliquer avant toute rédaction finale, sur le brouillon de faits collectés :

0. **Aucun fait n'est exempté par avance.** Un fait qui paraît évident, connu,
   ou déjà écrit dans un post une·deux précédent repart de zéro : il suit le
   même pipeline claim par claim que n'importe quel autre fait, avec de
   vraies recherches à l'appui. "Je le sais déjà" n'est jamais un motif pour
   sauter une étape.
1. **Isoler chaque claim.** Lister à part chaque chiffre, date, citation,
   palmarès ou fait précis que le post s'apprête à utiliser — un par un, pas
   en bloc. Un post = plusieurs claims à vérifier séparément, pas un seul
   "sujet" vérifié globalement.
2. **Reformuler la recherche à chaque source.** Ne pas relancer la même
   requête et lire 3 résultats différents de la même recherche — reformuler
   (angle, langue, terme) pour éviter de ne trouver que des pages qui se
   recopient entre elles.
3. **Vérifier l'indépendance réelle des sources.** Deux articles qui se
   citent l'un l'autre, ou reprennent la même dépêche (AFP, Reuters) sans
   apport propre, comptent pour **une seule** source, pas deux — remonter à
   l'origine commune si besoin pour trouver une vraie 3e source distincte.
4. **En cas de désaccord entre sources** (chiffre différent, date différente,
   version différente des faits) : ne jamais trancher arbitrairement au
   profit du chiffre le plus spectaculaire. Chercher une source faisant
   autorité pour arbitrer (fédération, base stats de référence) ; à défaut,
   **nuancer explicitement** dans le texte livré ("selon les sources, entre
   X et Y" / "autour de…") plutôt que d'asséner un chiffre non tranché comme
   un fait certain.
5. **Un claim non confirmé est écarté**, pas arrondi ni approximé pour passer
   quand même (cf. règle des 3 sources ci-dessus).
6. **Consigner la fiche de sources au fur et à mesure**, pas reconstituée de
   mémoire à la fin. Pour chaque claim retenu, au format détaillé ci-dessous
   (« Traçabilité obligatoire ») : lien, date, citation exacte et requête
   par source. Une fiche reconstituée après coup, sans avoir gardé trace des
   recherches réellement faites, n'est pas une preuve de vérification.

### Passe d'audit indépendante (obligatoire avant livraison)

**Ajoutée le 8 septembre 2026, en réponse à un problème structurel repéré par
Thomas : jusqu'ici, la même passe qui rédige le post certifiait aussi
qu'elle l'avait vérifié — biais de confirmation qui laisse passer des
erreurs même en suivant le pipeline ci-dessus.** Avant de livrer un post,
une seconde passe, distincte de la rédaction, reprend le **texte final**
(pas le brouillon de travail) et vérifie :

1. **Chaque claim du texte livré contre sa ligne de fiche de sources** :
   le chiffre/la date/le nom qui apparaît dans le titre, le corps, la
   citation ou la légende correspond-il exactement à la citation exacte
   relevée (cf. format ci-dessus) ? Toute divergence, même mineure (arrondi,
   orthographe, ordre de grandeur), est corrigée avant livraison — jamais
   notée pour "plus tard".
2. **Tout chiffre dérivé, recalculé explicitement.** Âge calculé à une date,
   écart de buts, ancienneté d'un record, durée entre deux événements :
   refaire le calcul à partir des valeurs sourcées et vérifier qu'il
   correspond au chiffre utilisé dans le texte. Une confusion d'arithmétique
   ou de millésime (ex. écart d'années qui ignore le mois) est une des
   erreurs les plus fréquentes, indépendamment de la qualité des sources —
   montrer le calcul dans la fiche de sources, pas seulement le résultat.
3. **La fiche de sources elle-même, complète et audit-prête** : 3 sources
   par claim, citation exacte, lien, requêtes tracées (cf. « Traçabilité
   obligatoire » ci-dessus). Une fiche incomplète est le signal que le
   pipeline claim par claim n'a pas été suivi jusqu'au bout — à corriger
   avant livraison, jamais à livrer "en l'état" avec une réserve verbale.

Cette passe porte sur le **texte final complet**, claim par claim — mais
elle ne relance une recherche que pour un claim dont la fiche est absente,
incomplète, ou en désaccord avec le texte au moment de cette relecture (cf.
« Efficacité de la vérification » ci-dessous) : un claim déjà couvert par
une fiche complète et cohérente avec le texte n'est pas ré-cherché depuis
zéro, il est simplement recontrôlé contre sa citation déjà tracée.

**Limite constatée (8 septembre 2026, post Portraits — Brian Clough) : cette
passe reste insuffisante seule pour les livrables produits par une
Routine.** Même appliquée avec la fiche au format ci-dessus, elle a laissé
passer 8 erreurs (dont une statistique sans citation réelle et une erreur
d'arithmétique triviale sur un écart d'années) — parce qu'elle reste
exécutée par la **même session** que la rédaction : le biais de
confirmation n'est réduit qu'en partie quand celle qui s'audite est aussi
celle qui a écrit. Elle reste un filet de sécurité utile et obligatoire
(elle attrape les incohérences internes évidentes à moindre coût), mais
**pour tout livrable produit automatiquement par une Routine, elle est
complétée par une Routine d'audit séparée** — session neuve, sans mémoire
de la rédaction, qui ne lit que le texte final publié (jamais la fiche de
sources déjà produite, pour ne pas s'ancrer dessus) et refait sa propre
recherche indépendante claim par claim. C'est ce que Thomas a fait à la
main sur le post Clough (relecture externe, sources croisées) — le
mécanisme ci-dessous le reproduit de façon systématique :

- **Une Routine de rédaction** (ex. « une.deux - post Portraits ») produit
  le livrable + sa fiche de sources, comme décrit dans ce document.
- **Une Routine d'audit dédiée** (ex. « une.deux - Audit indépendant
  Portraits »), déclenchée séparément (fire_trigger, jamais dans la même
  exécution), relit uniquement le texte livré, ignore délibérément la
  fiche de sources déjà présente, revérifie chaque claim par une recherche
  indépendante, et ajoute au **même brouillon** un verdict par slide
  (✅ établi / 🟡 à nuancer, avec reformulation proposée / ❌ à corriger,
  avec correction proposée) — additif uniquement, ne modifie jamais le
  texte d'origine. Le sujet du brouillon est ensuite préfixé pour indiquer
  le résultat (« ✅ AUDITÉ · » ou « ⚠️ AUDITÉ — CORRECTIONS REQUISES · »),
  pour que Thomas voie l'état d'un coup d'œil dans sa liste de brouillons.
- Trois pièges à cibler en priorité dans cette passe d'audit séparée,
  identifiés sur le cas Clough : un chiffre dérivé d'un calcul de dates non
  recalculé, un superlatif/comparatif reformulé plus largement que ce que
  la source permet (périmètre, seuil, compétition), et un chiffre annoncé
  publiquement confondu avec le chiffre réel.
- Ce mécanisme est déployé pour la série Portraits en premier (Routine
  « une.deux - Audit indépendant Portraits ») — à répliquer pour les autres
  Routines de production (Post du jour, Les oubliés, arrêt de jeu) une fois
  validé sur Portraits, avec le même principe : session séparée, aucune
  confiance dans la fiche déjà produite, verdict additif dans le même
  brouillon.

### Efficacité de la vérification (sans réduire la rigueur)

La rigueur ci-dessus ne justifie jamais une recherche gaspillée — chaque
appel de recherche doit ajouter une preuve utile, jamais être relancé par
prudence ou par paresse de vérifier ce qui a déjà été trouvé. Ce qui suit
change la mécanique des recherches, jamais le niveau d'exigence appliqué à
un claim donné :

- **Ne jamais relancer une recherche identique dans la même session.** Si
  une recherche déjà faite pour un claim couvre aussi un claim voisin (même
  page, même source), réutiliser le résultat déjà obtenu plutôt que de
  relancer la même requête — l'exigence porte sur l'indépendance des
  **sources retenues** (règle d'indépendance, ci-dessus), pas sur le nombre
  d'appels de recherche.
- **Réutiliser un fait déjà triple-sourcé dans un post une·deux antérieur**
  pour le même événement, à condition de retrouver et citer la fiche de
  sources d'origine (le post/la date où il a été tracé la première fois) —
  ce n'est pas vérifier "de mémoire" (interdit ci-dessus) puisque la preuve
  tracée existe déjà et est citée, pas reconstituée. Si le claim réutilisé
  diverge même légèrement de ce qui est demandé cette fois (angle
  différent, précision supplémentaire), revérifier ce qui diverge, pas le
  fait déjà solidement établi.
- **Requête ciblée d'abord, requête large seulement si elle échoue.**
  Formuler la recherche la plus précise possible pour le claim (nom, date,
  chiffre) avant d'élargir — une requête vague qui ramène dix pages à trier
  coûte plus cher, en appels de lecture, qu'une requête précise qui trouve
  la bonne source du premier coup.
- **La passe d'audit indépendante cible les claims à risque en priorité** —
  chiffre, date, citation, palmarès, score, calcul dérivé — plutôt que de
  ré-auditer des éléments qui ne sont pas des faits vérifiables (transitions
  de style, tournures narratives).
- Rien ci-dessus ne dispense un claim non couvert, douteux, ou en désaccord
  entre sources de son plein traitement (§ Méthode de vérification et §
  Passe d'audit indépendante) — un claim fragile se traite intégralement,
  quel qu'en soit le coût en appels.

**Traitement par lot (plusieurs jours/sujets en une passe) : zéro remise à
l'échelle de la rigueur.** Une demande portant sur plusieurs jours ou
plusieurs sujets à la fois (voir « Demande sur plusieurs jours » plus bas) ne
justifie jamais d'alléger ce pipeline par sujet — chaque sujet du lot suit les
6 étapes ci-dessus intégralement. Si le volume ne permet pas de tout vérifier
avec ce niveau de rigueur dans un temps raisonnable, réduire le **nombre de
sujets traités**, jamais le niveau de vérification par sujet — et le signaler
explicitement à Thomas plutôt que de livrer un lot bâclé en silence.

### Coût en crédit des Routines de vérification (constat du 13 septembre 2026)

**Ne jamais réduire la rigueur pour réduire le coût — les leviers ci-dessous
changent uniquement la mécanique des appels, jamais le nombre de sources ni
la profondeur de vérification par claim.** Ajoutée après un incident concret :
deux déclenchements consécutifs le 13 septembre 2026 (« une.deux - post
Portraits » puis « Fact checking - PORTRAITS », l'audit indépendant) ont
coûté respectivement ~2,02 $ et ~4,31 $ — le second interrompu en cours de
route par le plafond de dépense mensuel de l'organisation. Deux causes
identifiées, cumulables :

1. **Connecteurs MCP inutilisés attachés aux Routines de vérification.** Les
   Routines « une.deux - post Portraits » et « Fact checking - PORTRAITS »
   ont Gmail **+ Google-Drive + Higgsfield + visualize** attachés, alors que
   ce pipeline n'utilise que Gmail (lecture/écriture de brouillons) — Drive,
   Higgsfield (des dizaines d'outils, génération image/vidéo/3D...) et
   visualize ne servent à rien ici (workflow v7 : Claude ne génère pas
   d'images, cf. « Livrables par post »). Les définitions de ces outils
   inutilisés gonflent le contexte envoyé à chaque tour de la session, un
   surcoût qui se répète à chaque appel d'outil de la Routine. **Correctif :
   détacher Google-Drive, Higgsfield et visualize de ces deux Routines (garder
   Gmail seul) depuis l'interface web des Routines** — l'outil `update_trigger`
   en session ne permet pas de modifier les connecteurs attachés (seuls
   nom/cron/enabled/modèle/prompt le sont), même limitation déjà documentée
   dans `CLAUDE.md` pour la Routine « Lanceur reels Ce jour-là ». Vérifier au
   passage qu'aucune autre Routine de vérification factuelle une·deux ne
   traîne les mêmes connecteurs inutiles.
2. **Accumulation de contenu dans une session longue.** Un post Portraits
   compte 8 à 10 slides, chacune avec plusieurs claims, chacun vérifié par 3
   sources — tout dans la même session, dont le contexte ne fait que croître
   (chaque résultat d'outil reste dans l'historique pour le reste de la
   session). Sans réduire ni le nombre de claims ni le nombre de sources par
   claim :
   - **Préférer l'extrait déjà renvoyé par la recherche web à un
     `WebFetch` de la page entière** quand cet extrait contient déjà la
     citation exacte nécessaire — n'aller chercher la page complète que si
     l'extrait ne suffit pas à extraire la citation exacte requise (cf.
     « Traçabilité obligatoire »). Une page entière ajoutée au contexte pour
     une phrase déjà disponible dans l'extrait est le principal poste de
     gaspillage observé.
   - **Grouper dans un même tour les appels de recherche indépendants** (les
     3 sources d'un même claim, ou plusieurs claims sans dépendance entre
     eux) plutôt que de les enchaîner un par un — chaque tour supplémentaire
     réémet tout le contexte déjà accumulé, donc moins de tours pour le même
     volume de recherches coûte moins cher.
   - **La règle « ne jamais relancer une recherche identique dans la même
     session » (ci-dessus) s'applique aussi à la Routine d'audit
     indépendant**, à l'intérieur de sa propre passe : un fait qui revient
     tel quel sur plusieurs slides (même joueur, même date, même chiffre)
     n'est recherché qu'une fois pendant cette passe, pas rerecherché en
     entier à chaque occurrence — l'indépendance exigée porte sur les
     sources retenues pour un claim donné, jamais sur le nombre de fois où
     la même requête est retapée pour la même information répétée. Ça reste
     distinct de l'interdiction plus haut de réutiliser une fiche déjà
     produite par la Routine de rédaction — celle-là reste absolue (biais de
     confirmation), ce point-ci ne concerne que les répétitions internes à
     l'audit lui-même.
3. **Traitement en lot de la Routine de rédaction.** « une.deux - post
   Portraits » traite en une seule session tous les joueurs cochés ✅ dans
   LISTE PORTRAITS au moment du déclenchement — plus il y en a de cochés, plus
   la session (et son coût) grossit d'un coup, sans plafond. Si le coût par
   déclenchement doit rester prévisible, cocher/déclencher un joueur à la fois
   plutôt qu'un lot est le levier le plus direct — décision éditoriale de
   Thomas, pas un changement à appliquer seul à cette Routine.

## Éditeur principal : `editeurs/editeur-series.html`

L'**éditeur de référence** est `editeurs/editeur-series.html` : éditeur
conscient des **4 séries** une·deux, qui applique automatiquement la
signature visuelle de la série (couleur, virage photo, format) sur la **cover**
et la **slide CTA**. Les autres éditeurs (`post.html`, `reel.html`) restent
disponibles pour les slides intérieures et les reels.

**Modèle de données de l'éditeur (cover / CTA) :**

| Champ | Rôle |
|-------|------|
| `serie` | `cejourla` · `oublies` · `portraits` · `arretdejeu` · `avent` (verrouille couleur, virage photo, format) |
| `template` | `cover` · `titre` (cover titre seul) · `corps` (cover corps seul, plein cadre — pensé pour L'arrêt de jeu) · `citation` · `cta` · `frise` (FRISE CHRONO, Le foot dans le rétro uniquement — voir ci-dessous) |
| `tag` | **auto** = `N° + nom de série` (non éditable) |
| `title` | titre de cover (MAJUSCULES, 2 lignes) — absent en template `corps` |
| `greenWord` | mot-clé du titre coloré en signature de série |
| `body` | sous-titre (cover) — `**gras**` supporté ; occupe tout le cadre en template `corps` |
| `cur` / `tot` | pagination (slide courante / total) |
| `btnlabel` | libellé du bouton (template CTA uniquement) |

Format **verrouillé par série** : `cejourla`, `oublies`, `arretdejeu` → 3:4 ;
`portraits` → 3:4, carrousel de 10 slides (9 photo + 1 CTA, 1080×1440), titre vertical, sans voix off (skill `une-deux-portraits`). `avent` (Calendrier de l'avent, spécial décembre : un joueur par jour, qui a porté le numéro du jour) → 3:4 ; son template `cover` affiche le numéro du jour en chiffre géant découpé dans un voile (photo en pleine lumière dans le chiffre, assombrie ailleurs), photo toujours en couleur (jamais désaturée), champs dédiés jour / voile ; le titre = nom du joueur, mot-clé = nom de famille. L'entrée `arretdejeu` de cet éditeur ne
sert plus au workflow par défaut de cette série depuis septembre 2026 (voir
« Format spécifique — série L'arrêt de jeu » plus bas) — ne l'utiliser que
sur demande explicite de Thomas pour un visuel ponctuel. Voir
`exemples/*-par-serie.md` et
`planning/planning-unedeux.md` pour la déclinaison série par série (scénarios,
prompts photo, légendes) et le planning éditorial (2 posts/jour).

**Template `frise` — carrousel « Le foot dans le rétro » (ajouté le 24 octobre
2026).** 2ᵉ format de la série, à côté du reel (cf. `CLAUDE.md`) : le parcours
d'un joueur en frise chronologique, une étape par slide, sur le modèle du
carrousel FIFA « Remembering Pelé » donné en référence par Thomas. Format 3:4
(bascule automatique en choisissant le template). Média plein cadre, couleur
d'origine (pas de virage sépia : la frise traverse plusieurs époques). Une
ligne crème horizontale **bord à bord** (jamais de marge) à la même hauteur
sur toutes les slides, pour qu'elle se raccorde d'une slide à l'autre au
swipe : c'est l'élément visuel qui relie le carrousel. Un point bordeaux
cerclé crème sur la ligne, la **date** en grand au-dessus (champ optionnel :
seulement sur les slides qui ouvrent une étape, les autres gardent le point
seul) et une **légende** courte optionnelle en dessous. Garder la même
position de point sur toutes les slides d'un même post. Toggle « Header »
(activé par défaut) pour retirer le header de série sur les slides intérieures. Accepte photo ou
vidéo (export MP4), comme les autres templates. Pas encore branché sur le
mode batch : slide par slide uniquement.

## Skills chaînés (utilisation automatique)

Pour toute production de texte une·deux (post carrousel ou reel), Claude
enchaîne automatiquement deux skills, sans que Thomas ait à les invoquer :

1. **`hook-writer-sms` — pour le HOOK de la cover (S1).** Avant d'écrire le hook
   de la slide 1, Claude applique le skill `hook-writer-sms` afin de générer le
   meilleur arrête-scroll possible. Le hook reste contraint par la **banque de
   hooks une·deux** (6 familles, plateforme Instagram, tutoiement, posture
   archiviste) : `hook-writer-sms` sert à optimiser la formulation, pas à
   remplacer la ligne éditoriale. Si le skill propose plusieurs variantes,
   retenir celle qui colle à l'émotion unique du post et à la famille de hook
   choisie. Le hook final doit toujours respecter le « moule commun (loi du hook
   une·deux) ».

2. **`humanizer` — pour TOUS les textes rédigés, sur toutes les séries.** Une
   fois les textes écrits (titres, corps de slides, citations reformulées,
   légende, sous-titres de reel), Claude passe l'ensemble au crible du skill
   `humanizer` avant livraison, pour retirer les marqueurs d'écriture IA
   (symbolisme gonflé, langue promotionnelle, analyses en « -ing »,
   attributions vagues, abus de tirets cadratins, règle de trois, vocabulaire
   IA, voix passive, parallélismes négatifs, phrases de remplissage).
   S'applique explicitement aussi au livrable quotidien « post du jour »
   (TITRE / CORPS / CORPS (karaoké), voir plus bas) et à L'arrêt de jeu
   (`ARTICLE.md` / `LEGENDE.md`) — pas seulement au format `script.json`.

   **Le registre cible dépend de la série** : ton « foot, expert complice qui
   va à l'essentiel » pour Ce jour-là / Les oubliés / Portraits (tutoiement,
   posture archiviste) ; registre journalistique sobre pour L'arrêt de jeu
   (pas de tutoiement, pas d'emoji, conditionnel de prudence conservé — voir
   « Ton : journalisme d'investigation »). `humanizer` ne doit jamais tirer
   `ARTICLE.md` vers le ton une·deux générique.

   Anti-dérive : `humanizer` nettoie le style, il ne doit pas diluer la densité
   factuelle, casser les hooks/relances voulus, ni toucher au conditionnel de
   prudence ou aux attributions nommées de L'arrêt de jeu.

   **Cas à part — texte déjà figé pour le montage vidéo « Ce jour-là »** : une
   fois le CORPS / CORPS (karaoké) du brouillon quotidien passés au crible
   `humanizer` à la rédaction, le pipeline de montage HyperFrames (voir
   `CLAUDE.md`) les réutilise **verbatim** — ne jamais repasser `humanizer`
   dessus au moment du montage : ça romprait la règle « la Routine ne réécrit
   jamais le CORPS » et fausserait les calculs de rythme (mots/CPS, §5 de
   `CLAUDE.md`) qui comptent sur un texte figé.

Ordre d'application : vérif factuelle → `hook-writer-sms` (cover) → rédaction des
slides/légende → `humanizer` (passe finale sur tout le texte) → livraison.

## Livrables par post

Dès que Thomas dit "on va faire un post pour une·deux", livrer **4 éléments** :

1. **SCRIPT SLIDES** (validé avant le reste si Thomas veut arbitrer)
2. **PROMPTS PHOTO** style presse (un par slide illustrée)
3. **LÉGENDE** complète (gabarit 5 temps + hashtags de série)
4. **FICHE DE SOURCES** (interne, non publiée), livrée systématiquement avec
   les 3 autres éléments, au même endroit — jamais séparément ni sur
   demande. Format détaillé (citation exacte par source, requêtes tracées)
   dans « Règle des 3 sources » plus haut, en tête de ce document. Sert à
   Thomas pour auditer un claim en quelques secondes ; jamais intégrée telle
   quelle au script ou à la légende.

Le **Reel-promo** n'est fourni que si Thomas le demande explicitement.

Workflow v7 : Claude ne génère PAS d'images (pas d'appels Higgsfield). Claude
fournit uniquement les prompts texte ; Thomas génère les photos et les intègre
dans son éditeur.

**Reel "Ce jour-là" à partir d'images de match réelles (pas de photos à
générer) : voir `CLAUDE.md` à la racine du repo.** C'est un format différent
du Reel-promo ci-dessus — construit avec HyperFrames dans `hyperframes/`,
recette figée et validée (récupération vidéo Drive, composite ffmpeg,
sous-titres animés). Déclencheur : Thomas envoie un lien Drive vers une vidéo
de match, ou dit "on va faire un reel une·deux" à propos d'un montage vidéo.
Ne pas utiliser le format `script_reel.json` ci-dessous pour ce cas.

**Exception : série « L'arrêt de jeu ».** Cette série ne suit PAS le format
`script.json` / 8 slides décrit dans ce document (ni le format prompts photo
qui l'accompagne). Elle a son propre livrable, entièrement différent — voir
la section dédiée **« Format spécifique — série L'arrêt de jeu »** plus bas.
Dès que Thomas mentionne "arrêt de jeu" (article, post, sujet), c'est ce
format-là qui s'applique, jamais `script.json` ni des prompts photo séparés,
même si Thomas ne le précise pas explicitement à chaque demande.

## Structure des 8 slides (gabarit de référence)

> Cette structure et le format `script.json` associé (plus bas) s'appliquent
> aux séries **Ce jour-là** et **Les oubliés** uniquement. Pour **Portraits**
> (carrousel 3:4 de 10 slides, sans voix off, `script.txt`), voir le skill
> `une-deux-portraits`.
> Pour **L'arrêt de jeu**, voir « Format spécifique — série L'arrêt de jeu »
> plus bas : format article Markdown, jamais de `script.json`.

| # | Template | Fonction | Rôle |
|---|----------|----------|------|
| S1 | A | **HOOK** | COVER — hook interpellant (chiffre absurde / contradiction / secret nommé). Tag + titre 2 lignes avec mot-clé coloré + sous-titre accrocheur (placé dans `body`) qui crée un manque |
| S2 | A | **TRANSITION** | Fait / contexte — pose l'enjeu : gain / à éviter / légitimité. Tag + titre + corps dense avec chiffres exacts |
| S3 | H | **TEASE** | SLIDE-RESPIRATION — 3-6 mots, un mot-clé coloré, pur rythme, ni tag ni fait. Sert de relance entre deux révélations |
| S4 | A | **TEASE** | Fait historique — tag (année) + titre + corps. Une idée, une micro-boucle |
| S5 | G | **TEASE** | CITATION réelle vérifiée — mot-clé coloré + nom/rôle + légende ("L'AVEU", "LA PROMESSE", "L'AMBITION", "LE MYTHE"...) |
| S6 | A | **TEASE** | LE DÉTAIL FOU — tag + titre + corps, la relance qui ouvre la boucle finale |
| S7 | A | **CLIMAX** | 2026 / chute oralisée — tag "2026" + titre + corps qui referme la boucle de la cover (le payoff) |
| S8 | D | **ACTION** | CTA — "RESTE DANS LE JEU" · "FOLLOW" |

Ajouter une ligne **Débat : « ... »** sous le CTA (question clivante pour la
légende, pas dans le JSON).

Ton = **divertissement-info** : hook interpellant en cover, chute oralisée en
S7, tutoiement, phrases courtes, fait fort en premier, zéro remplissage, une
relance par slide qui ouvre une boucle ("Sauf que.", "Et le plus fou, c'est pas
ça."). Densité factuelle gardée. Une seule émotion par post (surprise /
nostalgie / injustice / fierté).

## Architecture narrative (Hook · Transition · Tease · Climax · Action)

C'est la **grille d'écriture** qui détermine le rôle de chaque slide dans le
récit et, surtout, **ce qui pousse le spectateur à swiper vers la suivante**.
Elle se superpose à la structure 8 slides ci-dessus : chaque slide a une
**fonction narrative** en plus de son template.

| Slide | Fonction | Mission de la slide | Règle d'écriture |
|-------|----------|---------------------|------------------|
| S1 | **HOOK** | Arrêter le scroll | Une promesse de curiosité impossible à ignorer : chiffre absurde, contradiction nommée, ou secret. Titre fort. Le `body` (sous-titre) doit créer un **manque** ("Et personne n'en parle.") |
| S2 | **TRANSITION** | Donner une raison de rester | Réponds à UNE des trois : ce que le spectateur **gagne** / ce qu'il **évite** / pourquoi le sujet est **légitime** (autorité, source, palmarès). Pose l'enjeu, pas encore la réponse |
| S3–S7 | **TEASE** | Révéler bout par bout | Une idée par slide. Tu **dévoiles l'info petit à petit** : exemples, stats, citation, détail. Chaque slide referme une micro-boucle ET en ouvre une nouvelle. Jamais tout dire d'un coup |
| S8–S9 | **CLIMAX** | Le moment « aha » | La grande révélation : la leçon, la phrase à screenshoter, le retournement qui referme la boucle de la cover. C'est le **payoff** promis au hook |
| S10 (CTA) | **ACTION** | Rendre l'étape suivante évidente | Une seule action claire (FOLLOW / commente / enregistre). Pas de nouvelle info, pas de choix multiple |

> **Mapping sur la structure une·deux 8 slides** : S1 = HOOK, S2 = TRANSITION,
> S3→S6 (H/A/G/A) = TEASE, S7 = CLIMAX (la chute 2026 qui referme la cover),
> S8 (D) = ACTION. Quand on passe à 9 ou 10 slides, étendre le TEASE
> (slides 3–7) ou dédoubler le CLIMAX (slides 8–9), jamais le HOOK ni l'ACTION.

### Banque de hooks pour la cover (S1)

6 familles de hooks qui arrêtent le scroll, adaptées au foot. Le HOOK de la
cover doit toujours sortir d'une de ces familles. `X` = le sujet du post
(joueur, équipe, match, époque). Tutoiement, MAJUSCULES dans le `title`,
phrase courte. Le `body` (sous-titre) ajoute le **manque** ("Et ce n'est pas
une blague.").

**Moule commun (loi du hook une·deux) :** sujet + verbe d'action au passé
composé + **détail qui ne devrait pas être là**. Phrase déclarative assenée
comme un fait acquis, point final sec, zéro adjectif de remplissage. Souvent
en deux temps ("X a fait Y. Et Z.") où le second segment plante le couteau.
Jamais de "voici", "découvre", "l'histoire incroyable de" : on **affirme**, on
ne présente pas. Le hook cache toujours la moitié (le "comment"), résolue
seulement au CLIMAX.

**1. Autorité / révélation oubliée** — injustice, oubli
- "Le meilleur joueur de cette équipe n'a jamais joué une minute."
- "On a effacé X de l'histoire. Volontairement."
- "X a changé le foot. Son nom a disparu en 10 ans."
- "Le geste le plus copié du foot a été inventé par un type que personne ne cite."
- "Cette finale a été truquée. Tout le monde le sait, personne ne le dit."

**2. Polarisants** — fierté, débat
- "X n'a jamais été un génie. Il a juste eu de la chance pendant 90 minutes."
- "Le plus grand exploit de X, c'est les autres qui l'ont fait."
- "Cette équipe légendaire ? Elle a gagné par accident."
- "Le but du siècle n'aurait jamais dû compter."
- "Ton joueur préféré a volé sa place à un meilleur que lui."

**3. Storytelling** — nostalgie
- "X a dormi dans sa voiture. Six mois plus tard, il gagnait le Mondial."
- "Une blessure de rien du tout a fait basculer toute une carrière."
- "Il a raté son bus. Ça lui a coûté une Coupe du Monde."
- "X a signé son contrat sur une nappe de restaurant."
- "On l'a refusé partout. Il est devenu champion du monde."

**4. Curiosité** — on annonce le secret sans le livrer
- "X a gagné un match qu'il n'a jamais joué."
- "Il y a une raison pour laquelle on ne montre jamais cette finale en entier."
- "Le vrai héros de ce match n'est même pas sur la feuille de match."
- "Ce match a duré 90 minutes. Une seule seconde a tout décidé."
- "Personne ne sait ce qui s'est dit à la mi-temps. Sauf que ça a tout changé."

**5. Contrariants** — le fait qui semble impossible
- "Champion du monde. Jamais sélectionné. Vraie histoire."
- "X a marqué le but le plus important du foot. Il a fini ouvrier."
- "Cette équipe a perdu tous ses matchs. Et elle est entrée dans la légende."
- "Il a gagné la Coupe du Monde sans toucher le ballon."
- "Le plus grand gardien de l'histoire mesurait 1m68."

**6. Chiffre absurde / contradiction nommée** — signature une·deux (la plus forte)
- "Le premier buteur de l'histoire du Mondial était coursier chez Peugeot."
- "L'Angleterre a gagné la Coupe du Monde grâce à un chien."
- "Il a gagné le Mondial. Il a touché 2 000 francs."
- "Footballeur le week-end, ouvrier à l'usine la semaine. Et champion du monde."
- "Une équipe entière a disparu dans un crash. Le club existe encore grâce à ça."

> Choisir la famille selon l'émotion unique du post : autorité/révélation pour
> l'injustice et l'oubli ; storytelling pour la nostalgie ; contrariant et
> chiffre absurde pour la surprise ; polarisant pour la fierté/débat. Le hook
> doit promettre une **curiosité précise** (un fait nommé), jamais un teasing
> vague ("une histoire incroyable"). La famille 6 est la plus efficace pour
> une·deux : c'est d'elle que sortent les covers Laurent et Pickles.

### La mécanique du swipe (règle reine)

**Chaque slide doit créer une tension qui ne se résout qu'à la slide suivante.**
C'est le seul moteur du taux de complétion. Trois leviers, à alterner :

- **Boucle ouverte** : annoncer sans révéler. "Sauf qu'un détail change tout."
  → le détail est sur la slide d'après.
- **Compte à rebours / liste** : "3 raisons", "le pire arrive en dernier" →
  le spectateur swipe pour fermer la liste.
- **Contradiction suspendue** : poser un fait qui semble impossible, ne
  l'expliquer qu'ensuite. "Champion du monde. Jamais sélectionné. Comment ?"

Anti-règles : ne **jamais** résoudre la boucle de la cover avant le CLIMAX ;
ne jamais finir une slide TEASE sur une phrase qui se suffit à elle-même
(sinon le spectateur sort) ; une seule boucle vivante à la fois (ne pas
empiler 3 cliffhangers non tenus).

### Le « Teach a framework » (leçon transposable, juste avant l'ACTION)

S'ajoute par-dessus la grille ci-dessus, **sans la remplacer**. La formule de
référence des carrousels qui se sauvegardent est en **4 temps** :
**Hook curiosity → Tell a story → Teach a framework → End with action.**

Mapping sur une·deux :
- **Hook curiosity** = HOOK (S1)
- **Tell a story** = TRANSITION + TEASE (S2→S6) — le cœur narratif inchangé
- **Teach a framework** = un **principe à emporter**, glissé dans le CLIMAX (S7)
  ou juste avant l'ACTION
- **End with action** = ACTION (S8 / template S)

**Règle :** après le payoff de la cover, le CLIMAX doit livrer **une leçon
généralisable** que le spectateur peut réutiliser — pas seulement refermer la
boucle. C'est ce qui transforme une belle histoire foot en contenu qu'on
**sauvegarde pour s'en servir** (métrique reine = sauvegardes).

Forme : une phrase courte, sentencieuse, détachable de l'anecdote. Elle tire
de l'histoire une règle valable au-delà du cas raconté.
- Laurent → *« Les pionniers ne sont pas oubliés parce qu'ils sont petits, mais parce qu'ils ne se racontent pas. »*
- Pickles → *« Parfois, c'est le détail qu'on ne contrôle pas qui sauve tout. »*

Où la placer concrètement :
- soit en **dernière phrase du `body` du CLIMAX** (S7 / template A ou X),
  juste avant la phrase qui referme la cover ;
- soit, sur un post à 9 slides, sur une **slide dédiée** entre le CLIMAX et le
  CTA (template H « respiration » ou X « révélation »).

Anti-dérive : la leçon reste **tirée du fait vérifié**, jamais un proverbe
plaqué. Une seule leçon par post. Ne pas moraliser ni sur-jouer ; rester dans
la posture archiviste (on constate, on ne sermonne pas).

### Checklist avant livraison du script
- [ ] Le HOOK promet une curiosité précise (pas un titre vague)
- [ ] Le HOOK s'appuie sur une des 6 familles de la banque de hooks
- [ ] La boucle ouverte en S1 n'est refermée qu'au CLIMAX
- [ ] Chaque slide TEASE finit sur une relance qui appelle la suivante
- [ ] Le CLIMAX tient explicitement la promesse du HOOK
- [ ] Le CLIMAX (ou la slide juste avant l'ACTION) livre UNE leçon transposable
- [ ] L'ACTION ne propose qu'UNE seule étape suivante

## Format script.json (post carrousel — référence `script_post.json`)

> Ne s'applique **jamais** à la série L'arrêt de jeu (voir « Format spécifique
> — série L'arrêt de jeu » plus bas) — uniquement à Ce jour-là, Les oubliés et
> Portraits.

Tableau d'objets, 1 objet par slide, 8 slides dans l'ordre : A, A, H, A, G, A, A, D.

**Accents :** autorisés partout (`title`, `greenWord`, `tag`, `body`, `quote`,
`quoteAuthor`, `caption`). Pas de mise en majuscules sans accents.

### Template A (cover + faits)
```json
{
  "template": "A",
  "tag": "LE PARADOXE",
  "title": "ILS ONT INVENTÉ LE FOOT. ILS L'ONT GAGNÉ UNE FOIS.",
  "greenWord": "UNE FOIS",
  "body": "Et c'était il y a 60 ans.",
  "media": "pays_01.PNG"
}
```
- `greenWord` : mot/segment du titre à colorer (sans balise, doit apparaître tel quel dans le title)
- Cover (S1) : le sous-titre va dans `body`
- `media` : nom de fichier exact, .PNG par défaut

### Template H (slide-respiration)
```json
{
  "template": "H",
  "quote": "Sauf que non.",
  "quoteAccent": "non.",
  "quoteAuthor": "",
  "caption": ""
}
```
- `quoteAccent` : segment de la quote à colorer
- `quoteAuthor` et `caption` vides
- PAS de champ `media`

### Template G (citation réelle)
```json
{
  "template": "G",
  "quote": "Trois lions sur un maillot, et le foot qui rentre à la maison.",
  "quoteAccent": "à la maison.",
  "quoteAuthor": "Three Lions, l'hymne de 1996",
  "caption": "LE MYTHE"
}
```
- PAS de champ `media`

### Template D (CTA final — INCLUS dans le JSON)
```json
{
  "template": "D",
  "tag": "LE RECAP",
  "title": "RESTE DANS LE JEU",
  "body": "Le foot en deux touches, tous les jours.",
  "btnlabel": "FOLLOW"
}
```
- PAS de `greenWord`, PAS de `media`
- `btnlabel` toujours "FOLLOW"

### Clés INTERDITES
Ne JAMAIS utiliser : `subtitle`, `button`, `legend`, `ocreWord`, `citedName`.

### Validation
Toujours valider le JSON (parse) avant livraison. Un dossier par post :
`pays/script.json` + médias nommés.

## Format prompts photo (style presse, Workflow v7)

> Ne s'applique pas à L'arrêt de jeu : pas de prompts photo séparés pour
> cette série (sauf demande explicite de Thomas), voir « Format spécifique
> — série L'arrêt de jeu » plus bas.

Un prompt par slide illustrée (S1, S2, S4, S6, S7 — pas H ni G). Format :
```
nom_NN (LABEL) : Press photography. [sujet nommé / maillot précis] [action/émotion],
[lumière], [ambiance stade], cinematic grain. Portrait 4:5. No text.
```

**Règle nommage (obligatoire) :** chaque prompt doit identifier explicitement
- **le joueur** par son nom complet + nationalité (`Kylian Mbappé, french player`),
- **l'équipe / le maillot** précis (`with a PSG match kit`),
- **l'année** de la scène (`in 2020`).

Exemple : pour Mbappé au PSG en 2020 →
`Kylian Mbappé, french player with a PSG match kit in 2020`.

Pour les slides "archive" (fait historique), ajouter un look vintage :
`2014 vintage archival look, retro grainy film aesthetic, faded colors` +
`Realistic photograph, not illustration.`

Nom de fichier = exactement celui du champ `media` du JSON (`pays_01.PNG`, etc.).

### Visuels & droits d'image (règle)

Les livrables d'un post fournissent les **prompts photo** (texte), pas des photos
d'archive récupérées sur le web. Raison : pour les faits anciens (surtout la série
*Ce jour-là*), il n'existe quasiment **aucune vraie photo libre de droits** ; les
archives du moment sont chez Getty / AP / Wikipedia (fair use) = **copyright**,
donc **risquées à republier** sur le compte.

- **Par défaut** : livrer les prompts photo « façon presse » — Thomas génère
  lui-même les visuels dans son outil. Zéro problème de droits, visuels sur-mesure.
- **Images web** : n'intégrer que des images **réellement libres** (Wikimedia
  Commons PD/CC0/CC-BY) et seulement pour l'**ambiance/contexte** ; jamais une
  archive copyrightée dans un post publié. Toujours indiquer la licence.
- Ne pas lancer de génération d'images (Higgsfield) sans demande explicite de
  Thomas.
- Séries à faits récents (*Portraits*, *L'arrêt de jeu* quand l'hypothèse porte sur un sujet actuel) :
  davantage de sources visuelles disponibles, mais la même règle de droits
  s'applique.

## Format spécifique — série « L'arrêt de jeu »

Établi avec Thomas à partir de septembre 2026, en remplacement complet du
format `script.json` pour cette série uniquement. Les 3 autres séries (Ce
jour-là, Les oubliés, Portraits) restent sur le format décrit plus haut.

### Déclencheur

Dès que Thomas dit quelque chose comme *"on va faire un article/post arrêt de
jeu sur X"*, *"sujet : X"* (dans le contexte arrêt de jeu), ou nomme
directement un sujet après avoir établi qu'on travaille sur cette série :
produire directement le livrable complet ci-dessous, sans demander de
confirmation intermédiaire — sauf si le sujet lui-même est ambigu.

### Ton : journalisme d'investigation

L'arrêt de jeu est un **article d'investigation**, pas un post réseaux
sociaux habillé en article. Appliquer les codes du journalisme à chaque étape,
pas seulement au moment de la rédaction :

- **Récupération d'informations** : privilégier les sources primaires
  (communiqués officiels, décisions de justice/instances sportives,
  déclarations directes, documents publiés) avant les sources secondaires
  (presse spécialisée qui les reprend). Une source primaire + 2 reprises
  indépendantes valent mieux que 3 reprises du même papier. Identifier chaque
  source par son nom, sa fonction et la date de sa déclaration ou publication.
- **Vérification des faits** : la règle des 3 sources indépendantes
  (voir plus bas) s'applique avec la rigueur d'une salle de rédaction — on
  vérifie avant d'écrire, pas après. Tout fait qui ne tient pas est écarté ou
  requalifié en hypothèse, jamais arrondi pour que l'histoire fonctionne.
- **Structure** : chaque paragraphe/slide porte le fait le plus important en
  premier (logique de pyramide inversée), puis le contexte et le détail.
  L'attribution est intégrée à la phrase (« selon *L'Équipe* », « d'après le
  communiqué de la FIFA », « révèle Mediacités »), pas reléguée en fin de
  paragraphe. Le fait établi, l'allégation non tranchée et l'analyse/nuance
  de Claude restent visiblement distincts à la lecture.
- **Vocabulaire** : registre journalistique sobre, pas de ton réseaux sociaux
  dans le corps de l'article (pas de tutoiement du lecteur, pas d'emoji, pas
  de superlatif non sourcé). Conditionnel de prudence obligatoire pour tout
  fait non confirmé par une autorité ou la justice (« aurait », « serait »,
  jamais l'affirmatif tant que ce n'est pas établi). Le tutoiement et le ton
  de marque une·deux restent réservés à `LEGENDE.md`, jamais à `ARTICLE.md`.
- **Passe `humanizer` (registre adapté)** : une fois `ARTICLE.md` et
  `LEGENDE.md` rédigés, appliquer le skill `humanizer` (voir « Skills
  chaînés » en tête de ce document) pour retirer les tics d'écriture IA —
  symbolisme gonflé, langue promotionnelle, transitions creuses (« de
  plus », « en outre », « il est important de noter »), voix passive
  systématique, parallélismes « non seulement... mais aussi » artificiels,
  conclusions moralisatrices non justifiées par les faits. **Ne jamais
  laisser cette passe tirer `ARTICLE.md` vers le ton une·deux générique** :
  pas de tutoiement ajouté, pas d'emoji, pas de superlatif — le conditionnel
  de prudence et les attributions nommées restent intacts mot pour mot.
  `LEGENDE.md`, lui, garde son registre de marque habituel (tutoiement,
  ton une·deux) sans restriction particulière.

### Branche Git

Toujours développer **et pousser** sur la branche **`arrets-de-jeu`** (jamais
une autre branche sans consigne explicite de Thomas). Committer après chaque
livraison ou modification, avec un message clair.

### Dossier et fichiers

Un dossier par post, nommé `posts/AAAA-MM-JJ-slug-du-sujet/`, contenant
**exactement 2 fichiers** :
- `ARTICLE.md`
- `LEGENDE.md`

**Jamais** de `script.json`, jamais de `POST.md`, jamais de prompts photo
séparés (sauf demande explicite de Thomas) — le format script.json/prompts
photo décrit plus haut dans ce document ne doit jamais être utilisé pour
cette série.

### `ARTICLE.md` — article de fond, pas de découpage par templates

- Un vrai article de presse en Markdown : titre, chapô de 2-4 phrases qui pose
  le paradoxe ou l'hypothèse du sujet, puis le corps.
- Structuré en **10 slides** (`### SLIDE 1 — ...` à `### SLIDE 10 — ...`).
  Rester à 10 sauf besoin réel de développer davantage un sujet (ex. plusieurs
  cas/précédents à documenter) — dans ce cas, l'annoncer à Thomas et revenir à
  10 s'il le redemande, en fusionnant du contenu plutôt qu'en le coupant.
- Chaque slide = un texte **complet et dense** (paragraphe de presse), jamais
  tronqué ni réduit à des puces fragmentaires.
- Une slide-citation avec une **vraie citation vérifiée mot pour mot** à sa
  source, nommément attribuée (personne, fonction, date, média).
- Une slide « respiration » courte (une phrase choc) est acceptée pour le
  rythme.
- Une slide de **nuance** obligatoire, qui évite le verdict tranché : posture
  « on aligne les faits, on ne referme pas le débat » — y compris quand un
  sujet implique des personnes réelles (rester factuel, ne pas incriminer
  au-delà de ce que les faits vérifiés établissent).
- Dernière slide = la réponse (nuancée) + une **question de débat** ouverte.
- Section finale **« Vérification factuelle — 3 sources indépendantes par
  fait »** : tableau numéroté, chaque fait cité avec ses 3 sources
  indépendantes (liens). Ajouter une ligne **« Fait volontairement écarté »**
  ou **« Fait présenté avec prudence »** pour tout ce qui ne peut pas être
  triple-sourcé, ou qui reste une allégation/accusation non tranchée par une
  autorité ou la justice — ne jamais la présenter comme un fait acquis.
- Section finale **« Note de méthode »** : explique les choix de structure
  (fusions de slides, exceptions au format 10 slides, lien avec d'autres
  posts déjà publiés sur un sujet proche, sans le répéter).

### `LEGENDE.md` — légende Instagram au format réellement publié du compte

Ne pas utiliser le gabarit générique « 4 temps » des autres séries. Reproduire
le format effectivement publié par le compte (observé sur des posts réels) :

```
une.deux ARRÊT DE JEU - [emoji] [accroche liée à l'actu, incluant la question de l'arrêt de jeu]

[Paragraphe récit dense : les faits, chiffres, dates]

Et le plus fou ? [nuance ou leçon honnête, dans le même esprit que l'article]

Alors dis-nous : [question débat, reprise ou proche de celle de l'article]

@une.deux

.
.

#arretdejeu #[sujet1] #[sujet2] #footballhistoire #unedeux
```

- Max **5 hashtags**, toujours `#arretdejeu` en premier et `#unedeux` en
  dernier.
- Jamais de gras markdown (`**...**`) : le texte est reproduit tel qu'il
  apparaîtrait réellement sur Instagram (texte brut).

### Rigueur factuelle (spécifique à cette série)

Complète la section « Ton : journalisme d'investigation » ci-dessus.

- Vérifier chaque fait par **au moins 3 sources indépendantes** avant de
  l'utiliser (même règle que le reste du skill, appliquée systématiquement à
  chaque post arrêt de jeu, pas seulement aux éphémérides) — y compris les
  garde-fous durcis de la section « Règle des 3 sources » en tête de ce
  document (interdiction de vérifier de mémoire, vérification chiffre par
  chiffre, citations mot pour mot, fiche de sources tracée au fur et à
  mesure) et la « Passe d'audit indépendante » qui la suit, obligatoire ici
  aussi avant envoi. Le tableau « Vérification factuelle » d'`ARTICLE.md` (voir
  ci-dessous) tient lieu de fiche de sources pour cette série — il doit être
  aussi rigoureux que la fiche interne des autres séries, pas un résumé
  allégé.
- Toute allégation non confirmée par une autorité, une décision officielle ou
  la justice doit être explicitement présentée comme telle (attribuée à sa
  source, au conditionnel, jamais affirmée comme acquise) — en particulier
  pour les sujets impliquant des personnes réelles, des accusations, des
  procédures en cours ou des mineurs.
- Rester factuel et nuancé sur les personnes nommées : ne pas formuler de
  jugement sur l'usage qu'elles ont fait d'une situation au-delà de ce que les
  faits vérifiés établissent.

## Lanceur automatique de l'éphéméride (`editeurs/lanceur-ephemeride.html`)

La routine **« Éphéméride foot une·deux »** tourne automatiquement chaque
jour à 7h (Paris) et ne traite que **demain** — comportement par défaut,
non modifiable depuis le chat, pensé pour rester simple et sans surprise.

**Elle applique la règle des 3 sources durcie (voir en tête de ce document)
comme n'importe quel autre livrable** : pas de sujet retenu "de mémoire",
chaque option nécessite un vrai appel de recherche web, chiffres/dates
vérifiés chiffre par chiffre. C'est le tout premier maillon du pipeline — le
sujet validé ici nourrit ensuite le livrable quotidien "post du jour" sans
être re-vérifié depuis zéro (cf. plus bas) : une option mal vérifiée à cette
étape se propage telle quelle en aval, jusqu'au post publié. Chaque option
numérotée du brouillon (voir format ci-dessous) porte ses **3 liens de
sources**, pas une affirmation nue à valider à l'aveugle par ✅ — sans ces
liens, Thomas ne peut pas juger la fiabilité de ce qu'il valide.

Pour demander une éphéméride pour une autre date, ou pour **plusieurs
jours d'un coup** (sans passer par une session Claude Code), Thomas utilise
le lanceur statique `editeurs/lanceur-ephemeride.html` — même DA que les
autres lanceurs (panel sombre, ocre, Saira Condensed/Anton/Archivo). Il
choisit « 1 JOUR » (avec une date de début, par défaut demain) ou
« PLUSIEURS JOURS » (date de début + nombre de jours consécutifs, 2 à 31).
Le bouton « Lancer l'éphéméride » ouvre un brouillon email pré-rempli
(`mailto:` vers t.louisor@gmail.com, objet `LANCER ÉPHÉMÉRIDE — <date>` ou
`LANCER ÉPHÉMÉRIDE — MULTI (<n> jours)`) au corps :

```
DATE: <date>

— généré depuis le lanceur éphéméride Ce jour-là
```
ou, plusieurs jours :
```
DATE DE DÉBUT: <date>
NOMBRE DE JOURS: <n>
DATES: <date1>, <date2>, …, <dateN>

— généré depuis le lanceur éphéméride Ce jour-là (<n> jours)
```

La liste `DATES:` est explicite (calculée côté lanceur) — la routine qui
traite la demande n'a aucun calcul de date à faire, juste à la lire.

Une **Routine dédiée** ("Lanceur éphémérides Ce jour-là"), distincte de la
routine automatique 7h, tourne environ une fois par heure et cherche un
brouillon/thread Gmail `subject:LANCER ÉPHÉMÉRIDE` non traité. Si elle en
trouve un : recherche web + vérification 3 sources pour chaque date de la
demande — avec les mêmes garde-fous durcis que la routine automatique
(pas de mémoire, chiffre par chiffre, 3 liens par option, cf. ci-dessus) —
puis produit **un seul brouillon** « ⚽ Éphéméride foot une·deux » au même
format que la routine automatique (options numérotées, chacune avec ses 3
liens de sources, à valider par ✅ ; plusieurs jours = une section
`JOUR N — <date>` par jour, chacune avec ses propres options, validées
indépendamment). Marque ensuite la demande traitée. Aucun commit/push pour
ce livrable — uniquement le brouillon Gmail.

La routine « post du jour » (ci-dessous) lit ensuite ce brouillon éphéméride
exactement de la même façon, que ses options viennent de la routine
automatique 7h ou du lanceur — elle ne fait pas de distinction.

Pour une éphéméride immédiate, demander directement dans le chat reste plus
rapide (pas d'attente jusqu'à l'heure de vérification) — le lanceur sert
pour poser une demande à traiter en tâche de fond.

## Livrable quotidien de la routine « post du jour »

Le brouillon Gmail produit chaque jour par la routine (à partir du sujet validé
en vert dans l'éphéméride) contient, **en tête et pour le sujet retenu** :

Avant de figer ces textes, appliquer la vérification factuelle puis, une fois
rédigés, le skill `humanizer` (voir « Skills chaînés » plus haut). Ce texte
devient ensuite la version finale : le pipeline vidéo « Ce jour-là »
(`CLAUDE.md`) réutilise le CORPS / CORPS (karaoké) verbatim et ne repasse
jamais `humanizer` dessus au montage.

**Demande sur plusieurs jours à la fois** : la routine, ou une invocation
directe en chat (« prépare les posts des 5 prochains jours », « fais les
brouillons du 20 au 24 août »), peut aussi traiter une **plage de dates** en
une seule passe plutôt qu'un jour à la fois — **un brouillon Gmail distinct
par date** (même titre `POST DU JOUR — <date>`, même contenu détaillé
ci-dessous), tous produits dans la même exécution. Un brouillon = un jour =
un sujet : la plage ne change que le nombre de brouillons produits d'un
coup, jamais leur format — ne jamais fusionner plusieurs jours dans un seul
brouillon. Si un jour de la plage n'a aucun sujet validé en vert dans
l'éphéméride, le signaler explicitement pour ce jour-là (ne jamais
improviser un sujet non vérifié, ne jamais le sauter en silence) plutôt que
de bloquer la production des autres jours de la plage.

1. **Titre** au format EXACT : `JJ MOIS AAAA : <phrase percutante>`
   — la date de l'événement, deux-points, puis **une phrase courte qui claque**
   (ton une·deux : affirmation, pas de « voici / découvre »).
2. **Corps** : un paragraphe qui **explique l'événement** (faits vérifiés, règle
   des 3 sources), et dont la **dernière phrase est une punchline sentie** sur
   l'événement (elle referme, elle marque). Sert au carrousel, à la légende, et
   au reel en style Fixe (voir CLAUDE.md §4.A).
3. **Corps (karaoké)** : la **même histoire, mêmes faits déjà vérifiés du Corps
   ci-dessus** (pas de nouvelle recherche, juste une réécriture — ne jamais
   introduire un fait qui n'est pas déjà dans le Corps), mais restructurée en
   storytelling et reformatée pour le reel en style Karaoké (CLAUDE.md §4.B,
   « une ligne du CORPS = un carton affiché à l'écran »). Ajouté au workflow le
   11 août 2026 après validation du format sur le test "11 août 1984" et sa
   reprise sur l'exemple Cantona.

   **Réécriture complète le 27 septembre 2026** (retour de Thomas, à partir
   d'un guide de structure narrative détaillé qu'il a fourni) — remplace
   entièrement l'ancienne section (accroche sans spoiler + ~3 mots/ligne, puis
   sa première extension en 7 temps du même jour) par ce qui suit. Ne pas
   revenir aux anciennes formulations, ce texte-ci fait foi.

   **Principe directeur : la rétention prime sur le remplissage.** Il n'y a
   pas de durée à atteindre — la vidéo garde sa durée intégrale (§1bis de
   CLAUDE.md) mais le nombre de cartons, lui, doit rester au service de
   l'histoire, jamais gonflé pour "occuper le temps". Le spectateur doit
   apprendre quelque chose de nouveau à peu près toutes les 3-5 secondes ;
   s'il n'y a pas assez de matière vérifiée pour tenir la durée de la vidéo à
   ce rythme, c'est un signal à faire remonter (cf. CLAUDE.md §5, plancher de
   durée par carton), jamais une raison de délayer un fait sur plusieurs
   cartons creux.

   **Une seule histoire, pas tout dire.** Un événement peut contenir 20
   informations intéressantes ; ce corps n'en retient que **3 à 6**,
   celles qui servent CETTE histoire précise. Trois niveaux d'info à
   distinguer pour trier : (1) l'histoire elle-même — le fait central ; (2)
   le contexte qui lui donne son poids ; (3) le détail mémorable qui la rend
   partageable. Un bon corps (karaoké) tient sur ces trois niveaux, pas sur
   l'exhaustivité — les faits écartés ici restent disponibles pour le Corps
   long/la légende, ils ne sont pas perdus, juste pas utiles à *cette*
   narration.

   **Question invisible.** Avant de rédiger, identifier la question qui doit
   tenir le spectateur jusqu'au bout (« comment un inconnu devient-il le
   Kaiser ? », « comment le double champion d'Europe se fait-il éliminer
   dès le premier tour ? »...). Cette question n'a pas besoin d'être écrite
   explicitement dans le texte — elle doit simplement exister dans la tête
   du spectateur et guider chaque choix de rédaction.

   **TITRE (couverture) et HOOK (ce corps) ont deux fonctions différentes,
   ne pas les confondre** : le champ `TITRE` (§ ci-dessus, utilisé pour
   l'objet/couverture) sert le clic et l'identification du sujet ; le HOOK du
   Corps (karaoké), lui, sert uniquement la rétention une fois la vidéo
   lancée — il peut (et doit souvent) rester plus énigmatique que le TITRE.

   **Structure narrative obligatoire — 7 temps, dans cet ordre :**

   1. **HOOK** (les 2 premières lignes) — n'ouvre JAMAIS sur la date ou en
      nommant tout de suite le sujet complet : ouvre une boucle narrative qui
      doit provoquer un « attends, quoi ? » / « je ne savais pas » / « comment
      ça ? » / « je veux voir la suite ». Ne donne pas l'info tout de suite.
      *Mauvais* : « Le 26 septembre 1965, Beckenbauer joue son premier match… »
      *Bon* : « À 20 ans, il n'était encore personne. »
   2. **PROMESSE** — une ligne qui laisse entendre l'enjeu à venir, sans le
      nommer complètement (ce que le spectateur va découvrir, pas encore ce
      qu'il va se passer).
   3. **CONTEXTE MINIMAL** — date/lieu/situation en quelques mots seulement,
      jamais un paragraphe d'intro façon fiche Wikipédia. La date et le lieu
      sont un **prétexte**, pas le sujet : la date peut même arriver après le
      hook plutôt que d'ouvrir le texte (cohérent avec l'identité "éphéméride"
      du compte, qui n'a pas besoin d'ouvrir chaque reel sur un horodatage).
   4. **ESCALADE** — montée dramatique explicite, en paliers : situation
      normale → problème → obstacle → tension. Distiller ces paliers en
      **micro-relances toutes les 5-8 secondes environ** plutôt qu'un unique
      bloc de tension : chaque nouveau carton de cette phase doit apporter une
      petite bascule (« Liverpool domine. » puis « Mais le score ne bouge
      pas. » puis « Liverpool doit maintenant marquer. »), pas juste répéter
      "la tension monte". Le mot **« mais »** est la charnière de rupture la
      plus efficace pour amorcer ces bascules — réservé à quelques vraies
      ruptures dans tout le texte, jamais systématique (il perd son pouvoir
      s'il est sur-utilisé).
   5. **MOMENT FORT** — le but/la décision/le twist que le spectateur attend.
      **Ne jamais balancer le score/résultat/dénouement dans les premiers
      cartons** : c'est une récompense narrative qui doit arriver après la
      tension installée en 4., jamais avant — un résultat donné trop tôt tue
      une partie de la tension du reste du texte.
   6. **CONSÉQUENCE** — ce que ça change concrètement. Proscrire toute chute
      générique (« un moment marquant de l'histoire du foot », « voilà
      comment s'est déroulé cet événement ») : donner un fait ou une suite
      concrète à la place. Les faits parlent d'eux-mêmes — préférer montrer
      la conséquence (cf. « Ton et vocabulaire » ci-dessous) plutôt que la
      qualifier.
   7. **FIN QUI RELANCE L'HISTOIRE** — dernière ligne qui fait écho au hook
      d'ouverture (boucle qui se referme) : idéalement une question qui donne
      envie de rejouer mentalement l'histoire, jamais une clôture sèche du
      type « voilà ». Adapter le ton de cette relance à la nature de
      l'histoire plutôt qu'un réflexe unique du type « qu'en pensez-vous ? »
      (trop faible, à éviter) : une histoire controversée appelle un avis
      tranché, une performance appelle un souvenir, un joueur oublié appelle
      une reconnaissance, un fait méconnu peut simplement inviter à le
      partager. Rester strictement factuel dans cette relance — ne jamais
      insinuer une inexactitude, même volontairement, pour provoquer une
      réaction ou une correction en commentaire.

   **Règles d'écriture ligne par ligne :**
   - **Une ligne = une information**, jamais un carton qui empile plusieurs
     faits en une seule phrase.
   - **Alterner les longueurs de ligne pour créer du rythme** : des mots-
     percussion très courts (1-3 mots — un chiffre, un lieu, un statut :
     « 20 ANS. », « TITULAIRE. », « 2-1. ») alternés avec des lignes un peu
     plus longues qui portent l'information (viser 5-12 mots pour ces lignes-
     là, jamais une phrase-paragraphe entière). Un rythme monotone (toutes
     les lignes à la même longueur) endort l'attention — l'alternance crée un
     effet quasi musical. Ça remplace l'ancienne règle unique « ~3 mots par
     ligne » ; l'esprit ne change pas : **un carton = un battement narratif.**
     Une ligne plus longue que d'habitude peut occasionnellement passer sur 2
     lignes au rendu plutôt qu'une seule (cf. CLAUDE.md §4.B, la taille reste
     fixe à l'écran) — acceptable à l'occasion, jamais la norme.

   **Ton et vocabulaire :**
   - **Dosage journalistique** : environ 70% documentaire (faits, précision)
     / 30% storytelling (tension, rythme). Ni putaclic ("Incroyable !!! Vous
     n'allez jamais croire...") ni académique ("Le 26 septembre 1965, dans le
     cadre des éliminatoires..."). Le ton cible : sobre, précis, tendu,
     cinématographique.
   - **Montrer plutôt que qualifier** : bannir les adjectifs gratuits ("un
     match incroyable", "une histoire complètement folle", "un joueur
     légendaire"). Remplacer par les faits qui *rendent* la chose incroyable
     — les faits font le travail à la place de l'adjectif ("Liverpool est
     double champion d'Europe. Forest gagne 2-0 à l'aller. Retour à Anfield.
     0-0. Liverpool est éliminé." plutôt que "une élimination incroyable").
   - **Les chiffres au service du récit, jamais en liste.** Un chiffre doit
     avoir une fonction narrative précise à l'endroit où il apparaît (l'enjeu,
     la surprise, la preuve) — ne pas enchaîner plusieurs chiffres bruts sans
     lien narratif entre eux (année / âge / affluence / score à la suite).

   Règle déjà en place, inchangée :
   - **Mot-clé en ocre : `**mot**`** (ajouté le 13 août 2026) — encadrer d'un
     double astérisque le ou les mots à faire ressortir en couleur ocre au
     montage (chiffres, scores, noms propres, faits marquants, comme pour le
     `<b class="ocre">` du Corps en style Fixe), même mécanisme que les mots
     encadrés du champ Titre (§ ci-dessus). Optionnel — une ligne sans `**`
     reste entièrement crème. Ne pas surcharger : un ou deux mots par ligne,
     jamais toute la ligne. Voir CLAUDE.md §4.B pour le rendu.

   **Auto-vérification avant de livrer ce champ** : relire uniquement les
   lignes du Corps (karaoké), sans les images/le montage en tête, et se
   demander à chaque ligne : *si on enlève toutes les images, cette ligne
   donne-t-elle envie de lire la suivante ?* Si la réponse est non à un
   endroit, le problème est dans ce texte, pas dans le montage à venir —
   corriger avant de livrer le brouillon, pas après coup.
4. **Lien vidéo** de l'événement si un existe (match, but, reportage — YouTube ou
   archive vérifiée). Si aucune vidéo fiable n'est trouvée, écrire explicitement :
   **« Pas de lien vidéo disponible. »**
5. **Légende Instagram** prête à publier, au format de la série (voir
   `exemples/legendes-par-serie.md`).
6. **Fiche de sources** (interne, non publiée), livrée systématiquement dans
   le même brouillon Gmail — jamais en pièce séparée. Format détaillé
   (citation exacte par source, requêtes tracées) dans « Règle des 3
   sources » en tête de ce document. Obligatoire même pour ce livrable
   allégé : l'absence de `script.json` ne dispense pas de tracer la
   vérification, ni de la passe d'audit indépendante avant envoi.

**Le livrable quotidien s'arrête là (hors fiche de sources, toujours
obligatoire) : PAS de `script.json`, PAS de prompts photo.** Ces éléments
(cover/CTA éditeur séries, script.json, prompts) ne sont produits que sur
demande explicite de Thomas (« on fait le post complet »).

**Exemple (29 juin 1950) :**
> **29 JUIN 1950 : des amateurs américains ont giflé les rois du foot.**
>
> À Belo Horizonte, les États-Unis — un prof, un chauffeur de corbillard, un
> plongeur, donnés à 500 contre 1 — battent l'Angleterre 1-0. But de Joe
> Gaetjens, né en Haïti, à la 37e minute. Rentré au pays, il disparaît en 1964,
> arrêté par le régime Duvalier. *L'homme du but le plus improbable du foot, son
> propre pays l'a effacé.*
>
> 🎥 Vidéo : https://www.youtube.com/watch?v=-vqQWrrzNWU

**Même exemple, Corps (karaoké)** — mêmes faits que ci-dessus, restructurés
selon les 7 temps ci-dessus (accroche sans spoiler : les États-Unis ne sont
pas nommés avant l'affrontement, Gaetjens n'est nommé qu'à son but ; boucle
qui se referme sur l'écho de l'ouverture). Les mots encadrés par `**…**`
(« 500 contre 1 », « 37e minute », « Duvalier ») ressortiront en ocre au
montage :

> Un prof.
> Un chauffeur de corbillard.
> Un plongeur.
>
> Donnés à **500 contre 1**.
>
> Ce jour-là,
> à Belo Horizonte,
> les États-Unis
> affrontent l'Angleterre.
>
> Les rois du foot.
> Face à des amateurs.
>
> Mais à la **37e minute**,
> un but.
>
> Joe Gaetjens,
> né en Haïti.
>
> Angleterre 0,
> États-Unis 1.
>
> L'un des plus grands
> chocs de l'histoire du foot.
>
> Gaetjens rentre en Haïti.
>
> En 1964,
> il disparaît.
>
> Arrêté par le régime
> **Duvalier**.
>
> Le héros du but
> le plus improbable du foot.
>
> Son propre pays
> l'a effacé.
>
> Et si, cette fois,
> on ne l'oubliait pas ?

Repères (7 temps, pour calibrer — ne pas reproduire ces labels dans le
livrable réel) : **HOOK** = « Un prof… un plongeur. » (aucune identité, aucune
date) · **PROMESSE** = « Donnés à 500 contre 1. » · **CONTEXTE MINIMAL** =
« Ce jour-là… affrontent l'Angleterre. » · **ESCALADE** = « Les rois du
foot. Face à des amateurs. » (situation posée, tension avant bascule) ·
**MOMENT FORT** = « Mais à la 37e minute… États-Unis 1. » (le « mais » amène
la bascule, le score n'arrive qu'ici) · **CONSÉQUENCE** = de « L'un des plus
grands chocs… » à « Arrêté par le régime Duvalier. » (double conséquence :
sportive puis personnelle) · **FIN QUI RELANCE** = « Le héros du but… on ne
l'oubliait pas ? » (écho direct à l'anonymat du hook d'ouverture).

## Format légende (4 temps)

1. Accroche en gras + emoji drapeau
2. Résumé en deux touches (le récit condensé)
3. Punchline / relance ("Et le plus fou ?")
4. Question débat + `@une.deux ⚽️` + hashtags

**Règle : ne JAMAIS écrire "story à la une" ni aucun renvoi vers la story
dans la légende.**

Hashtags : série (#lesouscotés, #undestinparjour, #lachutedesgéants, #ledébat)
+ thématiques + `#lefootendeuxtouches #unedeux`.

## Séries récurrentes

### Les 4 séries (modèle éditeur — voir `planning/planning-unedeux.md`)
- **Ce jour-là** · `#cejourla` — éphéméride calendaire (socle quotidien). Carrousel 3:4, ocre / sépia chaud.
- **Les oubliés** · `#lesoubliés` — effacés de l'histoire, injustices. Carrousel 3:4, vert / N&B froid.
- **Portraits** · `#portraits` — parcours d'un joueur par l'angle méconnu. Carrousel 3:4 de 10 slides, sans voix off (skill `une-deux-portraits`), N&B studio.
- **L'arrêt de jeu** · `#arretdejeu` — mode enquête/hypothèse : on pose une question foot (« pourquoi les Bleus ne rejouent plus en rouge ? ») et on aligne les faits, sans jamais donner de réponse tranchée — on relance plutôt qu'on referme. **Livrable et workflow spécifiques, différents des 3 autres séries : voir « Format spécifique — série L'arrêt de jeu » plus haut** (article Markdown 10 slides + légende, branche `arrets-de-jeu`, jamais de `script.json` ni de prompts photo séparés).

Scénarios, prompts photo et légendes déclinés par série dans
`exemples/scenarios-par-serie.md`, `exemples/prompts-par-serie.md`,
`exemples/legendes-par-serie.md`.

### Hashtags thématiques (transverses)
- **#lesouscotés** — équipes sous-estimées
- **#undestinparjour** — portraits joueurs
- **#lachutedesgéants** — grands qui s'effondrent
- **#ledébat** — questions clivantes

## Règles permanentes
- Pas de comparaisons avec les USA (France / Europe uniquement)
- Bouton CTA toujours `FOLLOW`, rien d'autre
- Métriques reines : sauvegardes + taux de complétion (pas les vues)
- Publication du carrousel 1-3h avant le coup d'envoi de l'équipe concernée

## Fichiers de référence

Deux JSON de référence dans `exemples/`, à copier pour tout nouveau contenu :

- **`exemples/script_post.json`** — modèle canonique des **posts carrousel**
  (quand Thomas dit "on fait un post"). Structure : 8 slides A/A/H/A/G/A/A/D,
  clés par template. Fait foi pour tout doute sur une clé ou un format de post.
- **`exemples/script_reel.json`** — modèle canonique des **reels** (quand Thomas
  dit "on fait un reel"). Structure : `meta` + 5 scènes narratives. Fait foi
  pour tout doute sur le format reel.

Ces deux fichiers ne concernent pas la série **L'arrêt de jeu** : ses posts
(`ARTICLE.md` + `LEGENDE.md`) vivent sur la branche dédiée `arrets-de-jeu`
(jamais fusionnée dans `main`, jamais dans `exemples/`) — voir « Format
spécifique — série L'arrêt de jeu » plus haut pour le format et le
déclencheur, et consulter les posts déjà livrés sur cette branche
(`posts/AAAA-MM-JJ-slug/`) comme exemples concrets.

### Posts produits (cas concrets, pas des gabarits)

Sous `exemples/<slug>/`, chaque post livré sert d'exemple complet (application
réelle des règles narratives + ton + vérif factuelle). À consulter comme modèle
de raisonnement, pas à copier tel quel.

- **`exemples/lucien-laurent-1930/`** — premier buteur de l'histoire du Mondial,
  footballeur-ouvrier oublié 60 ans. Montre : choix de templates par fonction
  (K/A/H/C/G/A/X/S, pas le gabarit par défaut A/A/H/A/G/A/A/D), mécanique de
  boucle cover→climax, et retrait d'un détail non vérifiable. Contient
  `script.json` (prêt éditeur) + `POST.md` (structure, prompts photo, légende,
  ton, vérif factuelle).

### Format reel (`script_reel.json`)

Ce format sert au **Reel-promo** (images fixes générées par Thomas). Pour un
reel "Ce jour-là" à partir d'une vraie vidéo de match, voir `CLAUDE.md` à la
racine du repo (pipeline HyperFrames, format distinct).

`meta` porte les réglages verrouillés :
- `cadence_subs` : **2** (sous-titres toutes les 2 sec)
- `parallaxe` : **2.4**
- `vitesse_animation` : **4**
- `ratio` : `9:16`, `duree_par_scene` : 8

`scenes` : 5 scènes (accroche → contexte → exploit → détail fou → chute 2026).
Par scène : `media`, `titre`, `slideTitle`, `titleAccent` (sous-chaîne littérale
du slideTitle à colorer), `kicker`, `subs`, `mix`, `duo` (palette 2 couleurs).

**Règle subs : maximum 2 lignes par scène.** Le `subs` est le cœur narratif —
garder les 2 phrases les plus fortes.
