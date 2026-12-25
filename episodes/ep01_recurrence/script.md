# Épisode 1 — Le raisonnement par récurrence

Script validé par l'utilisateur. La voix ci-dessous fait foi **au mot près**.
Dans `audio_text`, un `n` isolé est écrit `ènne` pour la prononciation ; à l'écran et dans les sous-titres, il reste `n`.

**Couleurs**
- `CYAN` : rang `n`, hypothèse de récurrence, carré de départ `n × n`
- `AMBER` : 1er domino, terme ajouté `2n + 1` (bandes + coin), déclic
- `EMERALD` : validation `✓`, rang `n+1`, réaction en chaîne prouvée
- `CORAL` : exception, cadenas, écart vide, blocage « on triche ? »

> **Couleur de l'équerre (beat 02).** Elle arrive entièrement en `AMBER` (bande droite, bande haut, coin), puis tout le carré passe en `CYAN` une fois formé. C'est la règle de `CLAUDE.md` : le terme ajouté est `AMBER` dans le dessin comme dans l'équation, exactement comme le `2n + 1` de l'Acte 4.

---

## ACTE 1 — Le mystère concret

### Beat 01 — Hook
> Si le raisonnement par récurrence t'a toujours paru flou, cette image va tout débloquer.

- **Visuel :** un domino stylisé (`CYAN`, coins arrondis, léger relief 2.5D) s'incline dès la frame 1, puis se fige au ralenti. Titre court en haut (`y ≈ 4.5`) : **La récurrence, enfin claire**.
- **SFX :** `whoosh_soft`

### Beat 02 — Les nombres impairs en carreaux
> Regarde cette curiosité avec les nombres impairs. Un, c'est un au carré. Un plus trois, ça fait quatre : deux au carré. Un plus trois plus cinq, ça fait neuf : trois au carré.

- **Visuel :** construction centrée (`y ≈ -0.6`), addition au-dessus (`y ≈ 2.2`).
  1. `1` carreau `AMBER` → `1 = 1²`
  2. Une équerre de `3` carreaux (1 à droite, 1 en haut, 1 coin) s'emboîte et forme un carré `2×2` → `1 + 3 = 4 = 2²`
  3. Une équerre de `5` carreaux (2 à droite, 2 en haut, 1 coin) forme un carré `3×3` → `1 + 3 + 5 = 9 = 3²`
- **Préparation silencieuse :** l'équerre arrive en 3 morceaux (bande droite, bande haut, coin). C'est le `2n + 1` de l'Acte 4, sans en parler encore.
- **SFX :** `pop` à chaque emboîtement

### Beat 03 — Limite de la vérification finie
> On dirait qu'additionner les premiers nombres impairs donne toujours un carré parfait. Mais comment prouver que c'est vrai pour toujours ? Même si un ordinateur vérifiait dix milliards de cas, une seule exception cachée plus loin suffirait à tout casser.

- **Visuel :** le carré grandit vite pendant qu'un compteur défile (`4`, `100`, `1 000 000`, `10 000 000 000`) avec des coches `EMERALD`, puis `10 000 000 001` clignote en `CORAL` avec une croix `✗` qui fissure et secoue le carré.
- **SFX :** `tick` accélérés, puis `thud` sourd

---

## ACTE 2 — L'analogie pure des dominos (zéro lettre `n`)

### Beat 04 — File infinie de dominos
> Pour prouver une infinité de cas d'un coup, les maths utilisent une idée toute simple : celle des dominos. Imagine une file infinie de dominos numérotés : un, deux, trois, quatre... Chaque domino représente un nombre. Quand il tombe, ça veut simplement dire que ta formule marche pour ce nombre-là.

- **Visuel :** transition fluide vers une file de dominos 2.5D alignés vers la droite et un symbole `∞`, numérotés `1`, `2`, `3`, `4`, `5`… L'un des dominos s'incline et s'allume en `EMERALD` avec un badge `✓ Vrai`.
- **SFX :** `swish`, puis `clack`

### Beat 05 — Les deux règles des dominos
> Pour faire tomber toute la file, tu n'as besoin que de deux règles. Un : pousser le tout premier domino. Deux : t'assurer que si n'importe quel domino tombe, il fait forcément tomber le suivant.

- **Visuel, règle 1 :** focus sur le domino `1` entouré d'un halo `AMBER`, une flèche `AMBER` le pousse. Badge en haut : **1. Pousser le premier**.
- **Visuel, règle 2 :** focus sur deux dominos voisins au milieu de la file ; un arc fléché montre le premier qui touche et fait basculer le suivant. Badge en haut : **2. Chacun entraîne le suivant**.
- **SFX :** `pop`, `clack`

---

## ACTE 3 — Traduction générale en maths (zéro calcul d'exemple)

### Beat 06 — Initialisation, règle générale
> Dans une vraie démonstration en maths, le raisonnement par récurrence traduit exactement ces deux règles. Pousser le premier domino, c'est l'initialisation : tu vérifies simplement que ta formule marche au tout premier rang.

- **Visuel :** carte `SURFACE` en haut, **1. Initialisation** (`AMBER`) et `Vérifier au 1er rang`, reliée par un trait fin au domino `1` qui passe en `EMERALD ✓`.
- **SFX :** `pop`

### Beat 07 — Hérédité, règle générale
> Et garantir qu'un domino fait tomber le suivant, c'est l'hérédité. En maths, ça veut dire une chose très précise : tu dois montrer que si ta formule est vraie à un rang quelconque, qu'on note n, alors elle est automatiquement vraie au rang suivant, n plus un.

- **Visuel :** carte `SURFACE` en haut, **2. Hérédité** (`CYAN → EMERALD`). Toute la file passe en `MUTED` et un cadre isole deux dominos : à gauche (`CYAN`) **Rang n** (`SI vrai`), une flèche lumineuse **⇒**, à droite (`EMERALD`) **Rang n+1** (`ALORS vrai`).
- **SFX :** `whoosh_soft`

### Beat 08 — Démonter le blocage « on triche ? »
> C'est souvent là qu'on bloque : on a l'impression de tricher en supposant que c'est vrai au rang n. Pas du tout ! Tu n'affirmes pas que ta formule marche partout. Tu testes juste le passage d'une étape à la suivante : si celle-là marche, est-ce que la prochaine suit forcément ?

- **Visuel :** un badge `CORAL` **« On triche ? »** apparaît, puis se raye proprement. Un halo se déplace du domino `n` vers la flèche `⇒` : c'est le *lien* qu'on prouve.
- **SFX :** `pop`

---

## ACTE 4 — Application sur l'exemple et conclusion

### Beat 09 — Initialisation sur l'exemple
> Voyons ce que ça donne concrètement sur notre exemple des nombres impairs. D'abord, l'initialisation : pour le premier nombre impair, un égale bien un au carré. Le départ est validé.

- **Visuel :** carte `SURFACE` en haut, **Initialisation (n = 1)** ; `1 = 1² ✓` (`EMERALD`) avec 1 carreau `AMBER` au centre.
- **SFX :** `pop`, puis `chime_warm` discret

### Beat 10 — Hérédité : poser l'hypothèse
> Ensuite, l'hérédité. On suppose que la formule est vraie à un rang n quelconque : la somme des n premiers impairs vaut donc n au carré — autrement dit, elle forme un carré de côté n. C'est ce qu'on appelle l'hypothèse de récurrence.

- **Visuel :** en haut, bandeau `SURFACE` bordé `CYAN` : **Hypothèse :** `1 + 3 + ... + (2n-1) = n²`. Au centre, carré `CYAN` étiqueté `n` en largeur, `n` en hauteur, `n²` au centre.
- **SFX :** `whoosh_soft`

### Beat 11 — Passer au rang n+1 et substituer (moment clé)
> Maintenant, on passe au rang d'après, n plus un, en ajoutant le nombre impair suivant, qui vaut deux n plus un. Grâce à notre hypothèse, tout le début de la somme vaut déjà n au carré : on le remplace directement. Il reste donc n au carré, plus deux n, plus un.

- **Visuel :**
  - En haut à droite, en `MUTED` : `Cible : (n+1)²`.
  - Ligne d'équation unique (`y ≈ 2.2`) : `1 + 3 + ... + (2n-1)` (`CYAN`) `+ (2n + 1)` (`AMBER`).
  - En bas, deux bandes `AMBER` de taille `n` (droite et haut) et 1 coin `AMBER` s'approchent du carré `CYAN`, avec le label `n + n + 1 = 2n + 1`.
  - Une accolade `CYAN` encadre `1 + 3 + ... + (2n-1)`, qui se transforme physiquement en `n²` pendant qu'une flèche discrète descend du bandeau Hypothèse. La ligne devient `n² + 2n + 1`.
- **SFX :** `swish`, puis `pop` net sur la substitution

### Beat 12 — Le déclic géométrique et l'identité remarquable
> Et regarde : en dessin, un carré de côté n, deux bandes de taille n et un petit coin, ça forme exactement le carré d'après. Et en calcul, c'est l'identité remarquable : n plus un, le tout au carré. On vient donc de prouver le lien : si la formule est vraie au rang n, elle est forcément vraie au rang n plus un.

- **Visuel :** `n²` pulse sur le carré `CYAN`, `2n` sur les deux bandes `AMBER`, `+1` sur le coin. Tout s'emboîte d'un coup en un carré `(n+1) × (n+1)` qui passe en `EMERALD`, pendant que l'équation se replie en `(n + 1)² ✓` (`EMERALD`), comme la `Cible`.
- **SFX :** 3 `tick` doux, puis `chime_warm`

### Beat 13 — Réaction en chaîne finale
> Maintenant, on relie tout : c'est vrai pour un, donc c'est vrai pour deux, donc pour trois, et la réaction en chaîne prouve la formule jusqu'à l'infini.

- **Visuel :** plan large sur la file ; le domino `1` tombe et déclenche une cascade fluide et lumineuse (`1 → 2 → 3 → 4 → ... → ∞`) où chaque domino s'illumine en `EMERALD`.
- **SFX :** cascade de `clack`

### Beat 14 — Split-screen des 2 échecs et clôture
> Sans l'initialisation, rien ne démarre. Sans l'hérédité, la chaîne s'arrête net. Mais ensemble, deux vérifications finies suffisent à prouver une infinité de cas.

- **Visuel :** deux cartes `SURFACE` empilées.
  - Haut (**Sans initialisation**) : file bien espacée, mais un cadenas `CORAL` devant le domino `1` ; rien ne bouge.
  - Bas (**Sans hérédité**) : les 3 premiers tombent, puis un grand écart `CORAL` stoppe net la chaîne.
  - Clôture : **Initialisation** (`AMBER`) et **Hérédité** (`CYAN`) convergent au centre et forment un **∞** (`EMERALD`) lumineux.
- **SFX :** `lock_click`, `thud`, puis `chime_warm` final
