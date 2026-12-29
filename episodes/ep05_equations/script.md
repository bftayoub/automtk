# Épisode 5 — Résoudre une équation

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : une balance, avec l'achat à gauche et l'argent à droite. Son pivot est le signe « = » de l'équation. Seule la conclusion montre un nouvel objet, une étiquette de prix.

**La balle** : `balle.png`, l'oiseau en balle de tennis choisi par l'utilisateur, détouré avec un contour `CYAN`.

**Ce qui a changé avant cette version** (relectures de la voix seule par un agent neuf)

| Premiers jets | Version validée |
|---|---|
| « allège les deux côtés pareil » | la balance est nommée : « Fais la même chose des deux côtés, elle reste en équilibre » |
| « Raté ! » après la mauvaise réponse | « Tu as dit un euro ? », puis ce que ça donnerait |
| l'astuce du changement de signe contredite avant d'avoir été préparée | la règle d'abord, puis « en fait, c'est cette soustraction » |
| « On en soustrait autant à gauche qu'à droite » | trois x à gauche, un x à droite, on en retire un de chaque côté |

**Couleurs**
- `CYAN` : le contour de la balle, puis x
- `AMBER` : le 10 ajouté, et les opérations
- `EMERALD` : la solution, l'équilibre retrouvé
- `CORAL` : la mauvaise réponse, le faux passage de l'autre côté

**Simplifications assumées**
- Le premier degré est résumé par « x n'est pas au carré », sans parler du cube ni de 1/x.
- On divise par un nombre différent de zéro : c'est écrit à l'écran, pas dit.
- Avec un carré, il peut aussi y avoir une seule solution, ou aucune : « parfois deux ».

---

## ACTE 1 — L'accroche

### Beat 01 — La devinette
> Une raquette et une balle coûtent onze euros en tout. La raquette coûte dix euros de plus{plusse} que la balle. Combien coûte la balle ?

- **Visuel :** la balle rebondit dès la frame 1, la raquette arrive. Accolade commune « 11 € ». Étiquette « balle + 10 € » sur la raquette, « ? » sur la balle. **Préparation silencieuse :** ce sont les futurs `x`, `x + 10` et `11`.
- **SFX :** `pop`, `swish`, `tick`

---

## ACTE 2 — L'idée, avec les mêmes objets

### Beat 02 — Une équation
> Derrière cette question, il y a une équation : une égalité, avec un nombre à trouver.

- **Visuel :** les objets se rangent : raquette + balle = 11 €. Le « = » se pose, puis le « ? » bat.
- **SFX :** `whoosh_soft`, `clack`, `pop`

### Beat 03 — Le test raté
> Tu as dit un euro ? Alors la raquette coûte onze euros, et le total fait douze.

- **Visuel :** sous les objets, les prix se posent : 1 €, puis 11 €, puis 12 € `CORAL`. Le « = » se barre.
- **SFX :** `pop`, `tick`, `thud`

### Beat 04 — La balance
> Pour trouver le bon prix, imagine une balance : la raquette et la balle à gauche, onze euros à droite. Fais la même chose des deux côtés, elle reste en équilibre.

- **Visuel :** le « = » devient le pivot d'une balance. Une pièce ajoutée d'un seul côté la fait pencher ; ajoutée aussi de l'autre, elle se redresse.
- **SFX :** `whoosh_soft`, `clack`, `thud`, `lock_click`

---

## ACTE 3 — La règle générale

### Beat 05 — L'inconnue et les solutions
> En maths, le nombre à trouver s'appelle l'inconnue, souvent notée x{ixe}. Les solutions, ce sont toutes les valeurs de x{ixe} qui rendent l'égalité vraie.

- **Visuel :** la balle devient un bloc `x`, le reste devient des blocs sans nom. Le bloc `x` change de taille : trop petit, trop grand, puis juste. La balance suit et finit en équilibre.
- **SFX :** `pop`, `swish`, `lock_click`

### Beat 06 — Isoler
> Pour les trouver, on isole x{ixe} : on le laisse seul d'un côté. Et chaque opération faite à gauche, on la fait aussi à droite.

- **Visuel :** l'autre bloc quitte le plateau, la balance penche. La même part est retirée à droite : elle se redresse.
- **SFX :** `swish`, `thud`, `clack`

### Beat 07 — Le changement de signe
> Si un nombre est ajouté à x{ixe}, on le soustrait des deux côtés. On dit souvent qu'il change de côté et de signe : en fait, c'est cette soustraction.

- **Visuel :** `x + a = b`. « − a » se pose des deux côtés. Un fantôme `CORAL` du « + a » tente de sauter par-dessus le « = » et rebondit. Puis « + a − a » s'annule : `x = b − a`.
- **SFX :** `pop`, `clack`, `thud`, `lock_click`

### Beat 08 — L'opération contraire
> Si un nombre multiplie x{ixe}, on divise les deux côtés par ce nombre. À chaque fois, on fait l'opération contraire.

- **Visuel :** `a` blocs `x` à gauche, le bloc `b` coupé en `a` parts à droite. Il en reste un de chaque : `x = b/a`. Puis deux cartes : `+ ⇄ −` et `× ⇄ ÷`.
- **SFX :** `tick`, `swish`, `pop`

---

## ACTE 4 — Application pas à pas et généralisation

### Beat 09 — Écrire l'équation
> Revenons à la balle : elle coûte x{ixe}. La raquette, x{ixe} plus{plusse} dix. En tout, deux fois x{ixe}, plus{plusse} dix : c'est égal à onze.

- **Visuel :** la balle devient un bloc `x`, la raquette un bloc `x` et une pile de dix pièces. Les deux `x` se rejoignent. Équation : `x + x + 10`, puis `2x + 10 = 11`.
- **SFX :** `pop`, `clack`

### Beat 10 — Soustraire dix
> On commence par le dix : il est ajouté, donc on le soustrait des deux côtés. Il reste deux fois x{ixe} à gauche, un euro à droite.

- **Visuel :** dix pièces quittent chaque plateau en même temps. Équation : `2x + 10 − 10 = 11 − 10`, puis `2x = 1`.
- **SFX :** `tick`, `swish`

### Beat 11 — Diviser par deux
> Le deux multiplie x{ixe}, donc on divise les deux côtés par deux. La balle coûte cinquante centimes !

- **Visuel :** la pièce de 1 € se coupe en deux pièces de 50 centimes, une pour chaque `x`. Le bloc `x` redevient la balle, avec son prix `EMERALD`.
- **SFX :** `tick`, `clack`, `chime_warm`

### Beat 12 — Vérifier
> On vérifie, en remplaçant x{ixe} : une balle à cinquante centimes, une raquette à dix euros cinquante. Ça fait bien onze.

- **Visuel :** onze euros à droite, la balle à gauche : la balance penche. La raquette arrive avec son prix, l'équilibre revient. Équation : `0,50 + 10,50 = 11`.
- **SFX :** `clack`, `tick`, `lock_click`

### Beat 13 — Des x des deux côtés
> Et s'il y a trois x{ixe} à gauche, et un x{ixe} à droite ? On retire un x{ixe} de chaque côté : il reste deux x{ixe} à gauche.

- **Visuel :** trois blocs `x` face à un bloc `x` et une pièce. Un bloc part de chaque côté. Équation : `3x = x + 1`, puis `2x = 1`.
- **SFX :** `pop`, `swish`

### Beat 14 — Le premier degré
> Ces équations sont du premier degré : x{ixe} n'est pas au carré. Avec un carré, il faut d'autres outils, et il y a parfois deux solutions.

- **Visuel :** un petit 2 essaie de se poser sur `x` et tombe. Puis les blocs deviennent un grand carré, face à neuf pièces : `x² = 9`. Deux réponses : `x = 3` et `x = −3`.
- **SFX :** `thud`, `whoosh_soft`, `pop`

### Beat 15 — Image finale
> Quand un nombre te manque, comme un prix avant une remise, appelle-le x{ixe}, écris une égalité, et isole-le.

- **Visuel :** une étiquette de magasin : ancien prix caché, « −20 % », 40 €. Le prix caché devient `x`. Équation : `0,8x = 40`, puis `x = 50`. Le prix d'avant apparaît : 50 €.
- **SFX :** `swish`, `pop`, `tick`, `chime_warm`
