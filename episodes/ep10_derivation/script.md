# Épisode 10 — C'est quoi, une dérivée ?

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : une courbe, un point qui la parcourt et la droite qui la touche. Le compteur de vitesse ne sert qu'à la première phrase : son aiguille devient cette droite.

**Ce qui a changé avant cette version**

| Versions refusées ou corrigées | Version validée |
|---|---|
| une voiture, son compteur et sa distance pendant plus d'une minute | le compteur dans la première phrase, puis la courbe |
| le calcul fait sur la voiture à trois secondes | le calcul fait sur x², au point trois |
| « de combien on monte quand on avance de un » : faux sur une courbe (x² monte de 7 entre 3 et 4, pas de 6) | « de combien la courbe **monterait** en avançant de un, **si elle continuait tout droit** » |
| une fin sur l'inflation, « pas pertinente » | la fin reste sur la courbe de x² |

**Couleurs**
- `CYAN` : la courbe, les hauteurs `f(a)` et `f(a+h)`
- `AMBER` : l'écart `h`, et la droite qui relie les deux points
- `EMERALD` : la dérivée, la tangente, une pente positive
- `CORAL` : la division par zéro, une pente négative

**Prononciations** : `h` se dit « hache », `f` « effe », `x` « ixe » ; « plus » d'une addition se dit « pluSS », « un peu plus loin » garde « plu ». « Six » se dit « siss » avant « plus » et en fin de phrase.

**Simplifications assumées**
- `h` peut aussi être négatif : ce n'est pas dit.
- « À un moment précis » : une dérivée ne dépend pas toujours du temps. La courbe élargit l'idée à « un point » dès le beat 4.
- Toutes les fonctions n'ont pas de dérivée partout : c'est le « si » du beat 10.

---

## ACTE 1 — L'accroche

### Beat 01 — Le compteur
> Tu as déjà lu une dérivée : sur le compteur de vitesse d'une voiture.

- **Visuel :** un grand compteur, dont l'aiguille `EMERALD` bouge dès la frame 1. Titre : **C'est quoi, une dérivée ?**
- **SFX :** `whoosh_soft`, `pop`

### Beat 02 — Ce que c'est
> Une dérivée, c'est la vitesse à laquelle une valeur change, à un moment précis.

- **Visuel :** l'aiguille quitte le compteur et se pose sur une courbe. Le point monte avec la courbe, puis s'arrête net.
- **SFX :** `swish`, `clack`

---

## ACTE 2 — L'idée, sur la courbe

### Beat 03 — Grande, zéro, négative
> Sur une courbe, ça se voit. Là où elle monte fort, la dérivée est grande. À plat, la dérivée vaut zéro. Et si la courbe descend, elle est négative.

- **Visuel :** le point parcourt la courbe avec sa petite droite : raide, à plat, puis `CORAL` vers le bas. En haut : « dérivée grande », « dérivée = 0 », « dérivée négative ».
- **SFX :** `swish`, `tick`, `thud`

### Beat 04 — La pente en un point
> La dérivée, c'est donc la pente en un point : de combien la courbe monterait en avançant de un, si elle continuait tout droit.

- **Visuel :** le point s'arrête. La droite part tout droit, la courbe s'efface derrière elle. Une marche se dessine : 1 vers la droite, puis la montée.
- **SFX :** `whoosh_soft`, `tick`

---

## ACTE 3 — La formule

### Beat 05 — Il faut deux points
> Mais pour calculer une pente, il faut deux points : on divise ce qu'on a monté par ce qu'on a avancé.

- **Visuel :** avec un seul point, la droite bascule dans tous les sens. Le deuxième se pose et la bloque. Équation : `pente = ?`, puis `montée / avancée`.
- **SFX :** `swish`, `clack`, `tick`

### Beat 06 — a et h
> Alors prends une fonction f{effe}, un point a, et un autre un peu plus loin : h{hache}, c'est l'écart entre les deux.

- **Visuel :** la courbe prend son nom, `a` et `a + h` se posent sous les points. L'écart `h` s'étire et se resserre. Dans la fraction, « avancée » devient `h`.
- **SFX :** `pop`, `tick`

### Beat 07 — Le taux d'accroissement
> La hauteur d'arrivée, moins la hauteur de départ, le tout divisé par h{hache} : c'est le taux d'accroissement, la pente entre les deux points.

- **Visuel :** les deux hauteurs s'allument et montent dans la formule. Équation : `(f(a+h) − f(a)) / h`.
- **SFX :** `tick`, `clack`, `lock_click`

### Beat 08 — Démonter le blocage « h = 0 »
> Mais on veut la pente au point a. Pourquoi ne pas choisir h{hache} égal à zéro ? On aurait zéro divisé par zéro, et ça ne donne rien.

- **Visuel :** le second point tombe sur le premier : la droite perd son appui, tourne et disparaît. Équation : `0 / 0` en `CORAL`.
- **SFX :** `swish`, `thud`

### Beat 09 — La tangente
> Donc on rapproche h{hache} de zéro, sans l'atteindre. La droite qui relie les deux points pivote, et devient la tangente à la courbe.

- **Visuel :** le second point revient, puis se rapproche par étapes. La droite pivote et passe d'`AMBER` à `EMERALD`.
- **SFX :** `swish`, `tick`, `lock_click`

### Beat 10 — La limite
> Si le taux s'approche d'un nombre, on l'appelle sa limite : c'est la dérivée au point a, la pente de la tangente.

- **Visuel :** la marche de 1 revient : sa hauteur est le taux, qui se rapproche d'un repère. Équation : `f'(a) = lim (f(a+h) − f(a)) / h`, avec `h → 0`.
- **SFX :** `tick`, `lock_click`, `chime_warm`

---

## ACTE 4 — Application à x²

### Beat 11 — Remplacer x
> Essayons avec x{ixe} au carré, au point trois. On remplace x{ixe} par trois : neuf. Puis par trois plus{plusse} h{hache} : trois plus{plusse} h{hache}, le tout au carré.

- **Visuel :** la courbe devient celle de x². Un point se pose à 3, puis l'autre à 3 + h. Équation : `f(x) = x²`, `f(3) = 3² = 9`, `f(3+h) = (3+h)²`, puis le taux `((3+h)² − 9) / h`.
- **SFX :** `whoosh_soft`, `tick`, `pop`

### Beat 12 — Le calcul
> On développe, on enlève neuf, on divise par h{hache} : ça donne six plus{plusse} h{hache}. Quand h{hache} s'approche de zéro, il reste six.

- **Visuel :** chaque étape s'écrit : `(9 + 6h + h² − 9) / h`, `(6h + h²) / h`, `h(6 + h) / h`, `6 + h`. Puis `h` fond pendant que les deux points se rejoignent : `f'(3) = 6`.
- **SFX :** `tick`, `swish`, `clack`, `lock_click`

### Beat 13 — La fonction dérivée
> À n'importe quel point x{ixe}, le même calcul donne deux x{ixe}. Cette formule, qui donne la pente partout, c'est la fonction dérivée.

- **Visuel :** le 3 devient `x` : `((x+h)² − x²) / h`, `2x + h`, puis `f'(x) = 2x`. La tangente glisse sur la courbe et affiche sa pente : 2, 4, puis 6, comme dans le calcul.
- **SFX :** `swish`, `tick`, `lock_click`

### Beat 14 — Image finale
> À gauche de zéro, deux x{ixe} est négatif : la courbe descend. En zéro, elle est à plat. À droite, deux x{ixe} est positif : elle monte.

- **Visuel :** la tangente balaie toute la courbe et laisse sa trace : `CORAL` à gauche, à plat en zéro, `EMERALD` à droite. À la fin, les tangentes seules dessinent la courbe. Équation : `2x < 0`, `2x = 0`, `2x > 0`, puis `f'(x) = 2x`.
- **SFX :** `thud`, `tick`, `chime_warm`
