# Épisode 8 — Calculer vite de tête

Durée visée : moins de 2 minutes, avec deux comptes à rebours de 5 secondes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : un rectangle de carreaux, dont les côtés sont les deux nombres. La voix n'en parle jamais : elle ne dit que les calculs, l'image montre pourquoi ils marchent.

**Ce qui a changé avant cette version**

| Première version, refusée | Version validée |
|---|---|
| « Combien font trente-cinq fois dix-huit ? » dès la première seconde | le sujet et la promesse d'abord : « tu n'as juste pas la bonne technique » |
| un premier calcul trop dur | 14 × 12, puis son astuce, puis la technique |
| « dix-huit rangées de trente-cinq carreaux » | les carreaux à l'image seulement |
| 35 × 20 = 700 donné tout fait | à l'image, 35 × 2 × 10, avec le zéro en couleur |

**Couleurs**
- `CYAN` : le rectangle, les dizaines
- `AMBER` : les unités, la moitié déplacée, et le zéro d'une multiplication par dix
- `CORAL` : ce qui est en trop
- `EMERALD` : le résultat

**Prononciations** : « plus » d'une addition se dit « pluSS » (beats 3 et 4) ; « plus rapide » garde « plu ».

**Simplifications assumées**
- On n'arrondit qu'au-dessus : 21 se décompose en 20 et 1.
- « Moitié et double » marche dès qu'un nombre est pair. On le conseille quand l'autre finit par cinq, parce que son double finit par zéro.
- L'échange d'un pourcentage est toujours vrai, mais il n'aide que si l'autre nombre est facile (50, 25, 10).

---

## ACTE 1 — L'accroche

### Beat 01 — La promesse
> Tu n'es pas nul en calcul mental, tu n'as juste pas la bonne technique.

- **Visuel :** des calculs tombent en vrac. « nul » se barre en `CORAL`. Les calculs se valident un par un en `EMERALD`.
- **SFX :** `pop`, `thud`, `tick`

### Beat 02 — Cinq secondes
> Par exemple, quatorze fois douze : tu as cinq secondes.

- **Visuel :** la carte « 14 × 12 » grandit. Un anneau se vide : 5, 4, 3, 2, 1.
- **SFX :** `whoosh_soft`, `pop`, `tick`

---

## ACTE 2 — L'idée, avec le même calcul

### Beat 03 — L'astuce
> Cent soixante-huit. L'astuce : tu fais quatorze fois dix, cent quarante, plus{plusse} deux fois quatorze, vingt-huit.

- **Visuel :** 168 remplace le point d'interrogation. Dix rangées de quatorze carreaux se posent, puis deux rangées `AMBER`. Équation : `14 × 10 + 2 × 14`.
- **SFX :** `clack`, `tick`, `pop`

### Beat 04 — Pourquoi ça marche
> Douze, c'est dix plus{plusse} deux. Donc au lieu de tout faire d'un coup, tu décomposes le calcul en deux calculs faciles.

- **Visuel :** le côté du rectangle passe de 12 à 10 et 2. Le rectangle redevient entier, puis se coupe. Équation : `12 = 10 + 2`.
- **SFX :** `pop`, `swish`

---

## ACTE 3 — Les techniques

### Beat 05 — Décomposer
> Voilà la première technique : décomposer. On coupe un des nombres en dizaines et en unités. On multiplie chaque morceau par l'autre nombre, puis on additionne.

- **Visuel :** « dizaines » et « unités » se posent sur les deux morceaux, puis deviennent 140 et 28. Équation : `140 + 28 = 168`.
- **SFX :** `pop`, `tick`, `lock_click`

### Beat 06 — Arrondir
> Deuxième technique : arrondir au-dessus, puis enlever ce qu'on a en trop. Pour trente-cinq fois dix-huit, fais trente-cinq fois vingt : sept cents.

- **Visuel :** un rectangle de 35 sur 18. Deux rangées `CORAL` s'ajoutent, et 18 devient 20. Équation : `35 × 20`, puis `35 × 2 × 10`, `70 × 10` et `700`, pendant que les rangées s'allument deux par deux. Le zéro garde sa couleur `AMBER` du début à la fin.
- **SFX :** `whoosh_soft`, `clack`, `tick`

### Beat 07 — Enlever le trop
> Mais vingt fois, c'est deux fois de trop. On enlève donc deux fois trente-cinq, soixante-dix : il reste six cent trente.

- **Visuel :** « 700 − 2 » est refusé. Les deux rangées entières partent. Équation : `700 − 2 × 35`, puis `700 − 70 = 630`.
- **SFX :** `thud`, `swish`, `lock_click`

### Beat 08 — Moitié et double
> Troisième technique : si un nombre est pair, prends sa moitié, et double l'autre. L'un est divisé par deux, l'autre multiplié par deux : le résultat ne change pas.

- **Visuel :** le rectangle se coupe à mi-hauteur, et la moitié du bas, `AMBER`, vient se poser à droite de celle du haut. Deux cartes arrivent dessous : `18 ÷ 2`, puis `35 × 2`. L'équation reste `35 × 18` : le résultat ne change pas.
- **SFX :** `swish`, `clack`, `pop`

### Beat 09 — Encore 630
> La moitié de dix-huit, neuf. Le double de trente-cinq, soixante-dix. Soixante-dix fois neuf, encore six cent trente.

- **Visuel :** les cartes se complètent, `= 9` et `= 70`, et les côtés du rectangle aussi. Équation : `70 × 9`, puis `63` et le zéro `AMBER`.
- **SFX :** `tick`, `chime_warm`

---

## ACTE 4 — Application

### Beat 10 — Choisir
> Laquelle choisir ? Si un nombre finit par cinq et l'autre est pair : moitié et double. Si un nombre est juste sous un nombre rond, comme vingt-huit : arrondis. Sinon, décompose.

- **Visuel :** trois cartes, une par technique, avec un exemple : `45 × 16 = 90 × 8`, `23 × 28 = 23 × 30 − 46`, `14 × 13 = 140 + 42`.
- **SFX :** `pop`

### Beat 11 — À toi
> À toi : vingt-cinq fois seize. Tu as cinq secondes.

- **Visuel :** même anneau qu'au début.
- **SFX :** `whoosh_soft`, `pop`, `tick`

### Beat 12 — 400
> Quatre cents. Le plus rapide, c'est moitié et double : cinquante fois huit.

- **Visuel :** le rectangle 25 × 16 se coupe et se recolle. Équation : `50 × 8 = 400`, avec le zéro `AMBER`.
- **SFX :** `clack`, `swish`, `chime_warm`

### Beat 13 — Les remises
> Dernière astuce, pour les remises. Dix-huit pour cent de cinquante euros, c'est dix-huit fois cinquante, divisé par cent.

- **Visuel :** une étiquette de prix : 50 €, « −18 % ». Un rectangle de 18 sur 50 prend sa place. Équation : `18 % de 50`, puis `18 × 50 ÷ 100`.
- **SFX :** `swish`, `pop`

### Beat 14 — Image finale
> Et l'ordre ne change rien : c'est aussi cinquante pour cent de dix-huit. La moitié : neuf euros de remise, quarante et un à payer.

- **Visuel :** le rectangle fait un quart de tour. Équation : `50 % de 18`, puis `18 ÷ 2 = 9`. L'étiquette revient et passe de 50 € à 41 €.
- **SFX :** `whoosh_soft`, `lock_click`, `chime_warm`
