# Épisode 6 — C'est quoi, la matière noire ?

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : une galaxie et son halo. Le spectateur est représenté par `chat.png` : la tête du chat choisi par l'utilisateur, avec un corps en costume dessiné pour lui, sans contour.

**Ce qui a changé avant cette version**

| Première version, refusée | Version validée |
|---|---|
| une étoile et un nuage de gaz comparés pendant plus d'une minute | la matière noire dès la première phrase |
| le sujet expliqué à 1 min 21 | ce que c'est, avant 20 s ; comment on le sait, ensuite |
| un calcul sur une seule galaxie | un résultat typique des 175 galaxies de la base SPARC |

**Couleurs**
- `CYAN` : la matière visible
- `AMBER` : la matière noire
- `EMERALD` : la vitesse mesurée, la bonne vitesse
- `CORAL` : la vitesse attendue, les essais ratés

**Vérification des faits**
- « Cinq fois plus » : 0,120 / 0,0224 = 5,4 (Planck 2018, arXiv 1807.06209).
- « Deux fois plus grande » : médiane de 1,8 à 2,0 au dernier point mesuré des 175 galaxies de SPARC (arXiv 1606.09251), selon la masse attribuée aux étoiles.
- « Presque chaque galaxie » : NGC 1052-DF2 semble en manquer (arXiv 1803.10237).
- « On ne sait pas encore » : le signal annoncé par LZ en septembre 2026 est à 2,6 sigmas, loin d'une découverte (arXiv 2609.02823).

**Simplifications assumées**
- « Sans doute » dans l'accroche : ce n'est vrai que si la matière noire est faite de particules.
- Une étoile un peu trop lente change d'orbite sans tomber tout droit ; elle ne s'échappe qu'au-delà de 1,4 fois la bonne vitesse. À deux fois, elle s'échappe bien.
- La formule est exacte pour une masse en boule et une orbite ronde, approchée pour un disque.
- Loin du centre, c'est surtout la vitesse du gaz qu'on mesure.
- Quelques chercheurs préfèrent modifier la loi de la gravité : ce n'est pas dit.

---

## ACTE 1 — L'accroche

### Beat 01 — Elle te traverse
> En ce moment même, une matière invisible traverse sans doute ton corps : la matière noire.

- **Visuel :** le chat en costume, en grand, traversé par des grains `AMBER` qui ne dévient pas. Le nom s'écrit en grand.
- **SFX :** `whoosh_soft`, `pop`

---

## ACTE 2 — Ce que c'est

### Beat 02 — Cinq fois plus
> Dans l'Univers, il y en aurait cinq fois plus{plusse} que de matière ordinaire : celle des étoiles et de ton corps.

- **Visuel :** le chat rapetisse et se pose sur un bloc `CYAN`. Cinq blocs `AMBER` tombent à côté. **Préparation silencieuse :** ce sont les blocs du calcul.
- **SFX :** `swish`, `tick`, `pop`

### Beat 03 — Transparente, mais lourde
> Elle n'est pas vraiment noire : elle est transparente. Mais comme toute matière, elle a une masse, et sa gravité attire ce qui l'entoure.

- **Visuel :** un nuage sombre cache les étoiles et arrête la lumière, puis la laisse passer. Des étoiles proches glissent vers lui.
- **SFX :** `pop`, `whoosh_soft`

### Beat 04 — Vera Rubin
> C'est ce qui la trahit. Dans les années soixante-dix, l'astronome Vera{véra} Rubin{roubine} mesure la rotation des galaxies : au bord, les étoiles vont trop vite.

- **Visuel :** la galaxie tourne. Au bord, les flèches de vitesse s'allongent.
- **SFX :** `swish`, `tick`

---

## ACTE 3 — La règle générale

### Beat 05 — La bonne vitesse
> Trop vite, ça veut dire quoi ? La gravité attire chaque étoile vers le centre de sa galaxie. Trop lente, elle tombe. Trop rapide, elle s'échappe. Il lui faut la bonne vitesse.

- **Visuel :** une étoile fait trois essais : elle plonge, elle file, puis son orbite se referme.
- **SFX :** `thud`, `swish`, `lock_click`

### Beat 06 — La masse et la distance
> Plus il y a de masse à l'intérieur de l'orbite, plus ça attire, et plus il faut aller vite. Et à masse égale, plus on est loin, moins ça attire, et moins il faut aller vite.

- **Visuel :** l'intérieur de l'orbite se remplit et la flèche de vitesse s'allonge. Puis l'orbite s'élargit et la flèche raccourcit. En haut : « masse ↑ vitesse ↑ », puis « distance ↑ vitesse ↓ ».
- **SFX :** `pop`, `swish`

### Beat 07 — La formule
> En formule : la vitesse au carré égale une constante, G{gé}, fois cette masse, divisée par la distance au centre.

- **Visuel :** `v`, `M` et `r` quittent le dessin et montent dans la formule. Équation : `v² = G M / r`.
- **SFX :** `pop`, `clack`

---

## ACTE 4 — Application pas à pas et généralisation

### Beat 08 — La vitesse attendue
> Appliquons-la à une galaxie : on compte toute sa matière visible, ses étoiles et son gaz, et on obtient la vitesse attendue.

- **Visuel :** les étoiles, puis le gaz s'allument et montent dans le `M`. Une flèche `CORAL` se pose : « attendue ».
- **SFX :** `tick`, `clack`

### Beat 09 — La vitesse mesurée
> Sauf que loin du centre, on mesure souvent une vitesse deux fois plus grande. Les étoiles devraient s'échapper, mais une masse invisible les retient.

- **Visuel :** une flèche `EMERALD` deux fois plus longue. Les étoiles partent, puis un halo `AMBER` les ramène.
- **SFX :** `thud`, `swish`

### Beat 10 — Le calcul
> Deux fois plus vite, à la même distance : au carré, ça fait quatre. Il faut donc quatre fois la masse visible. Ici, les trois quarts sont invisibles : c'est la matière noire.

- **Visuel :** `(2v)² = 4v²`, puis `4v² = G × 4M / r`. Le bloc `M` devient quatre blocs, dont trois `AMBER`, qui se dispersent autour de la galaxie.
- **SFX :** `tick`, `pop`, `chime_warm`

### Beat 11 — Le halo
> Presque chaque galaxie baigne dans un immense halo de matière noire. La nôtre aussi, et nous avec : voilà pourquoi il en passe à travers toi.

- **Visuel :** d'autres galaxies apparaissent dans leur halo, une seule n'en a pas. Un point s'allume dans la nôtre : « nous ». Le chat en sort, traversé par les grains.
- **SFX :** `whoosh_soft`, `pop`

### Beat 12 — De quoi est-elle faite ?
> De quoi est faite la matière noire ? On ne sait pas encore. Peut-être de particules inconnues, qui traversent presque tout sans rien toucher.

- **Visuel :** trois grains marqués « ? ». Puis un flot de grains traverse la Terre et un détecteur enterré.
- **SFX :** `pop`, `swish`

### Beat 13 — Image finale
> Pourtant, sans sa gravité, les galaxies n'auraient sans doute pas eu le temps de se former. Pas de Soleil, pas de Terre, et pas de toi.

- **Visuel :** le halo s'éteint et la galaxie se défait. Le Soleil, la Terre, puis le chat disparaissent. Il ne reste que les grains de la première image : la vidéo boucle.
- **SFX :** `whoosh_soft`, `thud`, `chime_warm`
