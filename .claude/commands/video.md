---
description: Lance un nouvel épisode TikTok / Reels / Shorts, du plan jusqu'à l'export prod
argument-hint: "<sujet de la vidéo>"
---

Sujet de l'épisode : **$ARGUMENTS**

Si le sujet ci-dessus est vide, demande-le et arrête-toi là.

Suis ce protocole dans l'ordre, sans sauter d'étape.

## 1. Relire les règles

Relis `CLAUDE.md` en entier avant toute chose, en commençant par le bloc 0 (retours déjà reçus). Ses règles priment sur tes habitudes.

Avant d'écrire tout nouveau script, relire `episodes/ep02_vecteurs/script.md`, le modèle de référence, et le script le plus proche du sujet (« Référence de qualité », bloc 2 de `CLAUDE.md`).

## 2. Proposer le plan et le script (dans la conversation, sans créer de fichier)

Applique toutes les règles d'accessibilité du bloc 2 de `CLAUDE.md` et présente :

1. **Le plan en 4 actes**, une phrase par acte :
   - Acte 1, accroche concrète, si possible une question ;
   - Acte 2, idée intuitive avec l'objet déjà à l'écran (un seul support visuel dans tout l'épisode) ;
   - Acte 3, règle mathématique générale, avec le blocage mental classique que tu désamorces ;
   - Acte 4, application pas à pas sur l'exemple, généralisation et image finale.
2. **Le script, une seule fois, dans un tableau** : la voix y est le texte exact envoyé à ElevenLabs, nombres et formules en toutes lettres, avec les prononciations imposées (`tous{tousse}`). Le début de chaque beat vient de `controle.py --script`. Indique au-dessus la durée mesurée et le nombre de caractères.

   | Début | Voix (`audio_text`) | À l'écran (objets, couleurs, mouvement) | Équation | SFX |
   |---|---|---|---|---|

   N'utilise que les SFX présents dans `assets/sfx/`. S'il en faut un autre, signale-le.
3. **Les ingrédients semés** : chaque élément utilisé dans la preuve finale, et l'endroit du début où il apparaît déjà à l'écran.
4. **La phrase la plus fragile**, et pourquoi elle tient.

Si je demande une correction, ne remontre que les lignes qui changent.

## 3. Passe critique « œil d'élève en difficulté »

Avant de soumettre un script, relis chaque phrase en te mettant strictement à la place d'un élève ou d'un spectateur qui a des difficultés en maths. Vérifie impérativement :

1. Aucun saut logique ni mélange entre une métaphore et un calcul dans la même phrase.
2. La règle mathématique générale est toujours expliquée simplement *avant* de l'appliquer à un exemple chiffré.
3. Chaque blocage vraiment répandu est nommé et démonté explicitement, et aucun n'est inventé.
4. Tout ingrédient qui apparaît dans une preuve finale a été semé visuellement dès l'exemple du début.
5. Zéro jargon ou notation intimidante prononcée à l'oral avant d'avoir été vue à l'écran.
6. Chaque « le », « il » ou « les trois » désigne une chose évidente.
7. Chaque opération faite sur l'exemple a été annoncée dans la règle générale.

Si une seule phrase peut perdre un débutant, réécris-la avant de me présenter le script.

Vérifie aussi que chaque phrase tient en une seule respiration, et que le lien entre deux beats s'entend à la lecture, sans l'image. Relis les tableaux du bloc 0 de `CLAUDE.md` ligne par ligne.

Lance ensuite le contrôle automatique du texte. Écris le script au format de `episodes/ep02_vecteurs/script.md` (titres `## ACTE 1` à `## ACTE 4`, voix sur les lignes `> …`) dans un dossier temporaire, puis `python scripts/controle.py <dossier> --script`, qui mesure aussi la durée. Corrige jusqu'à « Aucun défaut détecté », et vérifie chaque prononciation signalée.

Fais ensuite la **lecture à l'aveugle** par un agent neuf (bloc 2 de `CLAUDE.md`), réécris, et recommence jusqu'à ce qu'il ne soit plus perdu. Remesure la durée après chaque réécriture.

Fais cette passe avant de me montrer quoi que ce soit : je ne veux voir que la version corrigée.

**Demande ensuite ma validation et arrête-toi.** Ne crée aucun fichier dans `episodes/` avant mon accord.

## 4. Produire l'épisode (seulement après ma validation)

1. Regarde les dossiers de `episodes/`, prends le numéro suivant et crée `episodes/epXX_<nom>/script.md` avec le script validé, sans le réécrire.
2. Code `episodes/epXX_<nom>/scene.py` : une classe qui hérite de `ShortScene`, une méthode par beat (`beat_01_...`, `beat_02_...`), avec `SHOW_SAFE_ZONE = True`. Pars du squelette donné dans `CLAUDE.md`.
3. Lance `python scripts/controle.py episodes/epXX_<nom>` (rendu dev gratuit). Corrige et relance jusqu'à « Aucun défaut détecté ».
4. **Ouvre toutes les planches** de `debug_frames/` et regarde-les, surtout les passages d'un beat à l'autre. Corrige ce que le contrôle automatique ne voit pas : objet qui reste ou qui clignote, écran vide, textes superposés, texte trop petit.
5. Montre-moi la vidéo dev et les planches, avec la liste de ce que tu as corrigé.

**Demande mon feu vert explicite avant toute génération de voix, et arrête-toi.** C'est la seule étape qui dépense des crédits ElevenLabs. Indique le nombre de caractères à facturer, affiché à la fin du rendu dev. Si je t'ai déjà donné un feu vert conditionnel et que sa condition est remplie, continue sans redemander.

Après mon feu vert, suis les étapes 6 à 9 du bloc 5 de `CLAUDE.md` : vraie voix d'abord en petit format, contrôle avec `--vraie-voix`, rendu final sans clé, `python scripts/export_final.py`, puis la description à publier.

## 5. Retenir mes retours

Quand je signale un défaut, corrige-le, puis ajoute la règle qui l'aurait évité au bloc 0 de `CLAUDE.md`. Si le défaut peut être détecté automatiquement, ajoute-le aussi à `scripts/controle.py`.
