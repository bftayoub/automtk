# Épisode 11 — L'effet Doppler, de la sirène d'ambulance à l'expansion de l'Univers

Durée visée : environ 1 min 15, respirations comprises. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : des vagues en cercles autour d'une source, d'abord l'ambulance, puis une galaxie.

**Le conducteur** : `conducteur.png`, le chat barbu choisi par l'utilisateur, détouré sans contour. Il sort la tête par la vitre, en petit : l'ambulance garde sa taille.

**Ce qui a changé avant cette version**

| Version de 1 min 59, jugée « trop dense en informations » | Version courte |
|---|---|
| 16 textes, 1 967 caractères, presque sans silence | 12 textes, environ 1 000 caractères, et une seconde de respiration entre deux idées |
| la formule, le calcul des 10 %, l'hydrogène, 30 000 km/s, la loi de Hubble-Lemaître | coupés : on comprend l'expansion sans eux |
| les galaxies annoncées, puis retour à la sirène | une seule ligne : sirène, vagues, lumière, galaxies, expansion |
| jusqu'à sept éléments à l'écran | la source, ses vagues, et deux ou trois mots |

**Couleurs**
- `CYAN` : les vagues serrées, le son aigu, la lumière bleue
- `CORAL` : les vagues espacées, le son grave, la lumière rouge. Dans cet épisode, ce n'est pas une erreur
- `AMBER` : la source, et l'espace qui grandit
- `EMERALD` : le résultat

**Prononciations** : « Doppler » (do-plère) et « Big Bang » sont à vérifier en premier sur la vraie voix. Tous les « plus » se disent « plu ».

**Vérification des faits**
- « Presque toutes » : hors de nos proches voisines, environ cent galaxies s'approchent, sur un million mesurées ([Karachentsev et Nasonova, 2010](https://www.arxiv.org/abs/1007.1580)).
- « Presque quatorze milliards d'années » : 13,8 milliards ([télescope ACT](https://news.uchicago.edu/story/new-view-natures-oldest-light-adds-fresh-twist-debate-over-universes-age)).
- « Un décalage spectral » : il va vers le rouge si la source s'éloigne, vers le bleu si elle s'approche.

**Simplifications assumées**
- Les vagues dessinées sont bien plus serrées et espacées qu'en vrai : à la vitesse d'une ambulance, on verrait à peine la différence. Le son de la sirène, lui, est calculé pour environ 120 km/h.
- « L'espace étire leur lumière » est la description courante. Certains physiciens y voient une somme de petits effets Doppler ([Bunn et Hogg](https://ar5iv.labs.arxiv.org/html/0808.1081)) : le script n'oppose pas les deux.
- « Tout ce qu'on voit » : l'Univers entier est peut-être bien plus grand que la partie visible.

---

## ACTE 1 — L'accroche

### Beat 01 — La sirène
> Une ambulance te dépasse, et d'un coup, tu entends sa sirène plus grave.

- **Visuel :** l'ambulance traverse l'écran dès la frame 1. Ses vagues sont `CYAN` devant, `CORAL` derrière.
- **SFX :** `sirene_doppler`

### Beat 02 — La définition
> C'est l'effet Doppler : le même son t'arrive plus aigu quand sa source s'approche, plus grave quand elle s'éloigne.

- **Visuel :** l'ambulance, étiquetée « source », repasse lentement. En haut : « plus aigu », puis « plus grave ».
- **SFX :** `pop`, `sirene_doppler`

---

## ACTE 2 — L'idée, avec la même ambulance

### Beat 03 — Une onde
> Le son est une onde : la sirène envoie des vagues dans l'air, à un rythme régulier.

- **Visuel :** ambulance à l'arrêt, cercles réguliers, un « tick » à chaque départ.
- **SFX :** `tick`

### Beat 04 — Serrées
> Si elle s'approche, chaque vague part de plus près : vagues serrées, son aigu.

- **Visuel :** un point `AMBER` reste au sol à chaque départ de vague. Les vagues arrivent serrées, `CYAN`.
- **SFX :** `tick`, `pop`

### Beat 05 — Espacées
> Si elle s'éloigne, vagues espacées, son grave.

- **Visuel :** l'ambulance fait demi-tour et repart. Les vagues arrivent espacées, `CORAL`.
- **SFX :** `swish`, `tick`, `pop`

---

## ACTE 3 — La règle générale

### Beat 06 — La lumière aussi
> La lumière aussi est une onde. Serrée, elle est bleue. Espacée, elle est rouge.

- **Visuel :** l'ambulance devient une galaxie. Son onde se serre en bleu, puis s'étire jusqu'au rouge.
- **SFX :** `whoosh_soft`, `swish`

### Beat 07 — Le décalage spectral
> Donc si une galaxie s'éloigne, sa lumière se décale vers le rouge : c'est un décalage spectral.

- **Visuel :** même tableau qu'au beat 5, avec la galaxie : elle recule, ses vagues arrivent espacées, `CORAL`.
- **SFX :** `swish`, `pop`

---

## ACTE 4 — Les galaxies, puis l'expansion

### Beat 08 — Elles s'éloignent
> Et c'est ce qu'on voit pour presque toutes les galaxies : elles s'éloignent de nous.

- **Visuel :** un quadrillage de galaxies, « nous » au milieu. Toutes s'écartent.
- **SFX :** `whoosh_soft`

### Beat 09 — L'expansion
> On est au centre de l'Univers, alors ? Non : l'espace grandit partout entre les galaxies. C'est l'expansion de l'Univers.

- **Visuel :** l'anneau autour de « nous » tombe. Le quadrillage passe en `AMBER` : ce sont les cases qui grandissent.
- **SFX :** `thud`, `whoosh_soft`, `pop`

### Beat 10 — D'où vient le rouge
> Et en grandissant, l'espace étire leur lumière : c'est de là que vient le rouge.

- **Visuel :** deux galaxies fixes sur leurs cases, et une onde entre elles. Les cases s'étirent, l'onde passe du bleu au rouge.
- **SFX :** `swish`

### Beat 11 — Remonter le temps
> En remontant le temps, tout se rapproche.

- **Visuel :** le quadrillage se resserre, un compteur recule dans le temps.
- **SFX :** `whoosh_soft`

### Beat 12 — Image finale
> Il y a presque quatorze milliards d'années, tout ce qu'on voit tenait dans un espace minuscule : c'est le Big Bang.

- **Visuel :** tout se réduit à un point, qui éclate. Puis les vagues et les galaxies remplissent l'écran, sans voix.
- **SFX :** `thud`, `chime_warm`
