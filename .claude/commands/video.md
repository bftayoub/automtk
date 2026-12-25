---
description: Lance un nouvel épisode TikTok / Reels / Shorts, du plan jusqu'à l'export prod
argument-hint: "<sujet de la vidéo>"
---

Sujet de l'épisode : **$ARGUMENTS**

Si le sujet ci-dessus est vide, demande-le et arrête-toi là.

Suis ce protocole dans l'ordre, sans sauter d'étape.

## 1. Relire les règles

Relis `CLAUDE.md` en entier avant toute chose. Ses règles priment sur tes habitudes.

Avant d'écrire tout nouveau script, relire `episodes/ep01_recurrence/script.md` comme modèle de référence (étalon de clarté, de rythme, de séparation des 4 actes et d'accessibilité).

## 2. Proposer le plan et le script (dans la conversation, sans créer de fichier)

Applique toutes les règles d'accessibilité du bloc 2 de `CLAUDE.md` et présente :

1. **Le plan en 4 actes**, une phrase par acte :
   - Acte 1, hook et mystère concret ;
   - Acte 2, analogie intuitive pure ;
   - Acte 3, règle mathématique générale, avec le blocage mental classique que tu désamorces ;
   - Acte 4, application pas à pas sur l'exemple et image finale.
2. **Les ingrédients semés** : chaque élément utilisé dans la preuve finale, et l'endroit de l'Acte 1 où il apparaît déjà à l'écran.
3. **Le script complet prêt pour ElevenLabs** : le texte exact de chaque `audio_text`, nombres et formules en toutes lettres, phrases courtes et bien ponctuées.
4. **Le tableau beat par beat** :

   | Beat | Acte | Voix (`audio_text`) | Visuel Manim (objets, couleurs, mouvement) | Équation à l'écran | SFX |
   |---|---|---|---|---|---|

   N'utilise que les SFX présents dans `assets/sfx/`. S'il en faut un autre, signale-le.

## 3. Passe critique « œil d'élève en difficulté »

Avant de soumettre un script, relis chaque phrase en te mettant strictement à la place d'un élève ou d'un spectateur qui a des difficultés en maths. Vérifie impérativement :

1. Aucun saut logique ni mélange entre une métaphore et un calcul dans la même phrase.
2. La règle mathématique générale est toujours expliquée simplement *avant* de l'appliquer à un exemple chiffré.
3. Chaque blocage mental classique des élèves est nommé et démonté explicitement.
4. Tout ingrédient qui apparaît dans une preuve finale a été semé visuellement dès l'exemple du début.
5. Zéro jargon ou notation intimidante prononcée à l'oral avant d'avoir été vue à l'écran.

Si une seule phrase peut perdre un débutant, réécris-la avant de me présenter le script.

Vérifie aussi que chaque phrase tient en une seule respiration. Montre le résultat beat par beat pour les points qui posent problème.

Corrige le script, puis montre la version corrigée. Ne te contente pas d'écrire « tout est bon » : cite au moins la phrase la plus fragile et explique pourquoi elle tient ou ce que tu as changé.

**Demande ensuite ma validation et arrête-toi.** Ne crée aucun fichier dans `episodes/` avant mon accord.

## 4. Produire l'épisode (seulement après ma validation)

1. Regarde les dossiers de `episodes/`, prends le numéro suivant et crée `episodes/epXX_<nom>/script.md` avec le script validé, sans le réécrire.
2. Code `episodes/epXX_<nom>/scene.py` : une classe qui hérite de `ShortScene`, une méthode par beat (`beat_01_...`, `beat_02_...`), avec `SHOW_SAFE_ZONE = True`. Pars du squelette donné dans `CLAUDE.md`.
3. Lance le rendu dev sans définir `AUDIO_MODE` (gTTS, 0 crédit), puis lis les avertissements `HORS SAFE ZONE` et `CHEVAUCHEMENT` du terminal.
4. Extrais 8 à 12 images dans `debug_frames/` avec la commande de `CLAUDE.md`, et **ouvre chaque image** pour la regarder.
5. Corrige tout débordement, chevauchement ou texte trop petit, puis relance le rendu et l'extraction jusqu'à ce que tout soit propre.
6. Montre-moi la vidéo dev et les images clés, avec la liste de ce que tu as corrigé.

**Demande mon feu vert explicite avant l'export prod, et arrête-toi.** C'est la seule étape qui dépense des crédits ElevenLabs. Indique le nombre de caractères à facturer, affiché à la fin du rendu dev.

Après mon feu vert : `SHOW_SAFE_ZONE = False`, puis rendu avec `AUDIO_MODE=prod` et `config/manim_prod.cfg`.
