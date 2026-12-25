# Épisode 1 — Le raisonnement par récurrence

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
Un `n` isolé est lu `ènne`, et `mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Ce qui a changé entre la première version et celle-ci** (à imiter dès le premier jet)

| Première version | Version finale |
|---|---|
| 3 070 caractères, 2 min 48 | 1 837 caractères, 1 min 58 |
| « cette image va tout débloquer. » puis « Regarde cette curiosité… » | une passerelle : « Mais d'abord, prenons un exemple. » |
| « tu vérifies que ta formule marche au tout premier rang », sans dire ce qu'est un rang | « le numéro d'un domino s'appelle le rang », puis on s'en sert |
| « le nombre impair suivant, qui vaut deux n plus un » | « n carreaux à droite, n carreaux en haut, et un dans le coin. Ça fait deux n plus un. » |
| « C'est souvent là qu'on bloque : on a l'impression de tricher en supposant… » | « Mais supposer que c'est vrai au rang n, ce n'est pas tricher ? Non ! » |
| « tous » lu « tout » par la voix | `tous{tousse}` |

**Couleurs**
- `CYAN` : rang `n`, hypothèse de récurrence, carré de départ `n × n`
- `AMBER` : 1er domino, terme ajouté `2n + 1` (bandes + coin), déclic
- `EMERALD` : validation `✓`, rang `n+1`, réaction en chaîne prouvée
- `CORAL` : exception, cadenas, écart vide, blocage « on triche ? »
- Le terme ajouté est `AMBER` dans le dessin comme dans l'équation, puis rejoint le carré `CYAN` une fois emboîté.

---

## ACTE 1 — Le mystère concret

### Beat 01 — Hook
> La récurrence te paraît floue ? Cette image va tout débloquer.

- **Visuel :** un domino `CYAN` en 2.5D s'incline dès la frame 1, se fige au ralenti et s'illumine en `AMBER`. Titre : **La récurrence, enfin claire**.
- **SFX :** `whoosh_soft`, `clack`

### Passerelle — Du domino au premier carreau
> Mais d'abord, prenons un exemple.

- **Visuel :** le domino tombe et sort. Un carreau `AMBER` marqué **1** apparaît, titre **Prenons un exemple**. C'est lui qui devient le premier carreau du beat 02.
- **SFX :** `clack`, `pop`

### Beat 02 — Les nombres impairs en carreaux
> Additionne les nombres impairs. Un, c'est un au carré. Un plus trois, quatre : deux au carré. Un plus trois plus cinq, neuf : trois au carré.

- **Visuel :** addition au-dessus (`y ≈ 2.2`), carreaux au centre. `1 = 1²`, puis `1 + 3 = 4 = 2²`, puis `1 + 3 + 5 = 9 = 3²`. **Préparation silencieuse :** l'équerre arrive en 3 morceaux (bande droite, bande haut, coin), c'est le futur `2n + 1`.
- **SFX :** `pop` à chaque emboîtement

### Beat 03 — Limite de la vérification finie
> À chaque fois, un carré. Mais cette formule marche-t-elle toujours ? Même après dix milliards de vérifications, une seule exception pourrait tout casser.

- **Visuel :** le carré grandit d'équerre en équerre (`1 + 3 + 5 + 7 + … = ?²`). Le compteur défile (`4`, `100`, `1 000 000`, `10 000 000 000 ✓`), puis `10 000 000 001 ✗` en `CORAL` fend le carré.
- **SFX :** `tick` accélérés, `thud`

---

## ACTE 2 — L'analogie pure des dominos (zéro lettre `n`)

### Beat 04 — File infinie de dominos
> Pour prouver une infinité de cas d'un coup, imagine une file infinie de dominos. Chaque domino, c'est un nombre. S'il tombe, la formule marche pour ce nombre.

- **Visuel :** les carreaux brisés se changent en dominos, `∞` file au bout de la rangée. Les numéros s'allument, un domino bascule en `EMERALD` : **✓ Vrai**.
- **SFX :** `swish`, `clack`

### Beat 05 — Les deux règles
> Pour tous{tousse} les faire tomber, deux règles suffisent. Un : pousser le premier. Deux : s'assurer que chaque domino entraîne le suivant.

- **Visuel :** badge **1. Pousser le premier** : halo et flèche `AMBER`. Badge **2. Chacun entraîne le suivant** : un cadre saute d'une paire à l'autre, puis un domino renverse son voisin.
- **SFX :** `pop`, `clack`

---

## ACTE 3 — Traduction générale en maths (zéro calcul d'exemple)

### Beat 06 — Le rang et l'initialisation
> En maths, le numéro d'un domino s'appelle le rang. Pousser le premier, c'est l'initialisation : tu vérifies la formule au premier rang.

- **Visuel :** les numéros grossissent l'un après l'autre : **Rang = numéro du domino**. Puis carte **1. Initialisation**, *Vérifier au 1er rang*, reliée au domino `1` qui passe en `EMERALD ✓`.
- **SFX :** `pop`

### Beat 07 — L'hérédité
> Entraîner le suivant, c'est l'hérédité : si la formule est vraie à un rang n, n'importe lequel, alors elle est vraie au rang suivant, n plus un.

- **Visuel :** un cadre isole deux voisins, zoom : **Rang n** (`CYAN`, *SI vrai*) `⇒` **Rang n+1** (`EMERALD`, *ALORS vrai*). Carte **2. Hérédité**.
- **SFX :** `clack`, `whoosh_soft`

### Beat 08 — Démonter le blocage « on triche ? »
> Mais supposer que c'est vrai au rang n, ce n'est pas tricher ? Non ! Tu ne dis pas que c'est vrai partout. Tu prouves le lien : si ça marche ici, alors ça marche juste après.

- **Visuel :** badge `CORAL` **On triche ?**, rayé sur « Non ! ». Le halo quitte le domino `n` pour la flèche `⇒` : **On prouve le lien**.
- **SFX :** `pop`

---

## ACTE 4 — Application sur l'exemple et conclusion

### Beat 09 — Initialisation sur l'exemple
> Retour à nos nombres impairs. Initialisation : un égale un au carré. C'est validé.

- **Visuel :** le carré `3×3` de l'Acte 1 revient et se replie en un carreau `AMBER`. Carte **Initialisation (n = 1)**, `1 = 1² ✓` en `EMERALD`.
- **SFX :** `pop`, `chime_warm`

### Beat 10 — Poser l'hypothèse
> Hérédité : on suppose que c'est vrai au rang n. Les n premiers impairs forment donc un carré de côté n : leur somme vaut n au carré.

- **Visuel :** bandeau **Hypothèse** bordé `CYAN`. Les équerres s'empilent, fusionnent en un carré `CYAN` de côté `n`, et la formule `1 + 3 + … + (2n-1) = n²` s'écrit.
- **SFX :** `whoosh_soft`

### Beat 11 — Ajouter l'impair suivant et substituer (moment clé)
> On ajoute l'impair suivant : n carreaux à droite, n carreaux en haut, et un dans le coin. Ça fait deux n plus un. Par hypothèse, tout le début vaut n au carré : on le remplace.

- **Visuel :** `Cible : (n+1)²` en haut à droite. Les carreaux `AMBER` arrivent un morceau à la fois, avec leur décompte `n + n + 1 = 2n + 1`. Une accolade `CYAN` encadre `1 + 3 + … + (2n-1)`, une flèche descend de l'hypothèse, et tout le bloc se transforme en `n²` : il reste `n² + 2n + 1`.
- **SFX :** `swish`, `tick`, `pop`

### Beat 12 — Le déclic
> Et là, tout s'emboîte ! C'est exactement le carré d'après : n plus un, au carré. Le lien est prouvé.

- **Visuel :** tout s'emboîte d'un coup en un carré `EMERALD` de côté `n+1`, pendant que l'équation se replie en `(n+1)² ✓`. Le bandeau devient **Rang n ⇒ Rang n+1**.
- **SFX :** `chime_warm`

### Beat 13 — Réaction en chaîne
> C'est vrai pour un, donc pour deux, donc pour trois... et la réaction en chaîne file jusqu'à l'infini.

- **Visuel :** le domino `1` tombe, la cascade s'emballe et la caméra la suit. `1 → 2 → 3 → 4 → … → ∞`.
- **SFX :** cascade de `clack`

### Beat 14 — Les 2 échecs et la clôture
> Sans initialisation, rien ne démarre. Sans hérédité, tout s'arrête. Avec les deux, tu prouves une infinité de cas.

- **Visuel :** deux cartes : cadenas `CORAL` devant le domino `1` ; chaîne coupée par un écart `CORAL`. Puis **Initialisation** (`AMBER`) et **Hérédité** (`CYAN`) convergent et tracent un `∞` `EMERALD`.
- **SFX :** `lock_click`, `thud`, `chime_warm`
