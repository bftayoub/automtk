# Épisode 11 — L'effet Doppler, de la sirène d'ambulance à l'expansion de l'Univers

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : des vagues en cercles autour d'une source, d'abord l'ambulance, puis une galaxie.

**Le conducteur** : `conducteur.png`, le chat barbu choisi par l'utilisateur, détouré sans contour. Il sort la tête par la vitre, en petit : l'ambulance garde sa taille.

**Ce qui a changé avant cette version** (cinq lectures de la voix seule par un agent neuf)

| Premiers jets | Version validée |
|---|---|
| « sa sirène devient plus grave : c'est l'effet Doppler » : un exemple, pas une définition | « le même son t'arrive plus aigu quand sa source s'approche, plus grave quand elle s'éloigne » |
| « elle avance dix fois moins que la vague » : pendant quel temps ? | « pendant qu'une vague avance d'un mètre, l'ambulance s'éloigne de dix centimètres » |
| la lumière « courte vers le bleu, longue vers le rouge » | les mots déjà vus avec le son : « serrée, elle est bleue. Espacée, elle est rouge. » |
| « deux fois plus loin, deux fois plus vite », affirmé sans raison | « deux fois plus d'espace grandit » |
| « les galaxies ne foncent pas comme l'ambulance » : le calcul était donc faux ? | « dans l'espace : c'est lui qui s'étire » |

**Couleurs**
- `CYAN` : les vagues serrées, le son aigu, la lumière bleue
- `CORAL` : les vagues espacées, le son grave, la lumière rouge. Dans cet épisode, ce n'est pas une erreur
- `AMBER` : la source, son déplacement, et l'espace ajouté
- `EMERALD` : le résultat

**Prononciations** : « Doppler » (do-plère) et « Big Bang » sont à vérifier en premier sur la vraie voix. Tous les « plus » se disent « plu ».

**Vérification des faits**
- « Dix fois moins vite que le son » : 34 m/s sur 340 m/s, soit environ 120 km/h.
- « Presque toutes » : hors de nos proches voisines, environ cent galaxies s'approchent, sur un million mesurées ([Karachentsev et Nasonova, 2010](https://www.arxiv.org/abs/1007.1580)).
- « Trente mille kilomètres par seconde » : 29 300 km/s pour un décalage de 10 %, par le calcul complet.
- « Presque quatorze milliards d'années » : 13,8 milliards ([télescope ACT](https://news.uchicago.edu/story/new-view-natures-oldest-light-adds-fresh-twist-debate-over-universes-age)).
- Les traits de l'hydrogène sont à leurs vraies places : 410, 434, 486 et 656 nanomètres, puis 10 % plus loin.

**Simplifications assumées**
- Les vagues dessinées autour de l'ambulance sont bien plus serrées et espacées qu'en vrai : à 10 % de la vitesse du son, on verrait à peine la différence. Seul le calcul du beat 7 est à l'échelle.
- La règle « décalage = vitesse divisée par celle de la lumière » ne vaut que pour les petits décalages : c'est écrit à l'écran, et la voix dit « à peu près ».
- « L'espace s'étire » est la description courante. Certains physiciens y voient une somme de petits effets Doppler ([Bunn et Hogg](https://ar5iv.labs.arxiv.org/html/0808.1081)) : le script n'oppose pas les deux.
- « Tout ce qu'on voit » : l'Univers entier est peut-être bien plus grand que la partie visible.

---

## ACTE 1 — L'accroche

### Beat 01 — La sirène
> Une ambulance te dépasse, et d'un coup, tu entends sa sirène plus grave.

- **Visuel :** l'ambulance traverse l'écran dès la frame 1. Ses vagues sont `CYAN` devant, `CORAL` derrière. En haut, le son reçu, qui s'espace quand elle passe.
- **SFX :** `sirene_doppler`

### Beat 02 — La définition
> C'est l'effet Doppler : le même son t'arrive plus aigu quand sa source s'approche, plus grave quand elle s'éloigne.

- **Visuel :** l'ambulance, étiquetée « source », repasse. Le son envoyé reste le même, le son reçu change : « plus aigu », puis « plus grave ».
- **SFX :** `pop`, `sirene_doppler`

### Beat 03 — Les galaxies
> Le même genre d'effet, dans la lumière des galaxies, a montré que l'Univers grandit.

- **Visuel :** les mêmes vagues partent d'une galaxie. D'autres apparaissent et s'écartent. **Préparation silencieuse :** c'est le quadrillage de la fin.
- **SFX :** `whoosh_soft`

---

## ACTE 2 — L'idée, avec la même ambulance

### Beat 04 — Une onde
> Le son est une onde : la sirène envoie des vagues dans l'air, à un rythme régulier.

- **Visuel :** ambulance à l'arrêt, cercles réguliers. En haut, chaque départ de vague laisse un point `AMBER` sur une ligne de temps.
- **SFX :** `tick`

### Beat 05 — Serrées, espacées
> Si elle s'approche, chaque vague part de plus près : vagues serrées, son aigu. Si elle s'éloigne, vagues espacées, son grave.

- **Visuel :** un point `AMBER` reste au sol à chaque départ de vague. Les vagues arrivent serrées, `CYAN`. Puis l'ambulance repart dans l'autre sens : `CORAL`.
- **SFX :** `tick`, `swish`

---

## ACTE 3 — La règle générale

### Beat 06 — La longueur d'onde
> L'écart entre deux vagues, c'est la longueur d'onde. Quand l'ambulance s'éloigne, divise sa vitesse par celle du son : tu sais de combien l'écart augmente.

- **Visuel :** double flèche entre deux vagues : λ. L'ambulance recule, un morceau `AMBER` s'ajoute : Δλ. Équation : `Δλ/λ = v ambulance / v son`.
- **SFX :** `pop`, `clack`

### Beat 07 — Dix pour cent
> Disons qu'elle roule dix fois moins vite que le son. Pendant qu'une vague avance d'un mètre, l'ambulance s'éloigne de dix centimètres : l'écart augmente de dix pour cent.

- **Visuel :** une règle graduée tous les dix centimètres. La vague avance de dix graduations, l'ambulance recule d'une : l'écart passe à 1,10 m. Équation : `10 cm / 1 m = 10 %`.
- **SFX :** `swish`, `tick`, `lock_click`

### Beat 08 — La lumière aussi
> La lumière aussi est une onde : serrée, elle est bleue. Espacée, elle est rouge.

- **Visuel :** l'ambulance devient une galaxie. Une onde s'étire et passe du bleu au rouge, pendant qu'un curseur glisse sur l'arc-en-ciel.
- **SFX :** `whoosh_soft`, `swish`

### Beat 09 — Le décalage spectral
> Même effet : si une galaxie s'approche, sa lumière se décale vers le bleu. Si elle s'éloigne, vers le rouge : c'est le décalage spectral.

- **Visuel :** même tableau qu'au beat 5, avec la galaxie. Le curseur glisse vers le bleu, puis vers le rouge.
- **SFX :** `swish`, `pop`

---

## ACTE 4 — Application pas à pas et généralisation

### Beat 10 — Le code-barres
> Pour le mesurer, on étale sa lumière en arc-en-ciel. L'hydrogène des étoiles y laisse toujours le même motif de traits sombres, comme un code-barres.

- **Visuel :** la lumière de la galaxie se déplie en une bande. Les quatre traits de l'hydrogène s'y posent, à leurs vraies places.
- **SFX :** `whoosh_soft`, `tick`

### Beat 11 — Vers le rouge
> Chez presque toutes les galaxies, ce motif a glissé vers le rouge : elles s'éloignent de nous.

- **Visuel :** deux bandes, « sur Terre » et « galaxie ». Les traits de la deuxième glissent vers le rouge. En bas, une rangée de galaxies s'éloigne, sauf une : Andromède.
- **SFX :** `swish`

### Beat 12 — La vitesse
> La même règle, à l'envers, donne à peu près leur vitesse. Dix pour cent de décalage, c'est dix pour cent de la vitesse de la lumière : trente mille kilomètres par seconde !

- **Visuel :** « +10 % » entre les deux bandes. Équation : `Δλ/λ ≈ v galaxie / v lumière`, puis `10 % × 300 000`, puis `30 000 km/s`. Mention « pour un petit décalage ».
- **SFX :** `clack`, `tick`, `chime_warm`

### Beat 13 — Pas de centre
> Si tout s'éloigne, on est au centre de l'Univers ? Non : l'espace grandit partout entre les galaxies. Depuis une autre, on verrait la même chose.

- **Visuel :** un quadrillage de galaxies s'étire autour de la nôtre. On recommence depuis une autre, et c'est « nous » qui s'éloigne : même image.
- **SFX :** `thud`, `whoosh_soft`

### Beat 14 — L'espace s'étire
> Les galaxies ne foncent donc pas dans l'espace : c'est lui qui s'étire, et leur lumière avec lui.

- **Visuel :** chaque galaxie reste sur sa case, et les cases grandissent. Entre deux galaxies, l'onde s'allonge et passe au rouge. En haut : « chacune reste sur sa case », puis « espace étiré → onde étirée ».
- **SFX :** `swish`

### Beat 15 — Deux fois plus loin
> Et pour une galaxie deux fois plus loin, deux fois plus d'espace grandit : elle s'éloigne deux fois plus vite.

- **Visuel :** une case, puis deux. Chaque case gagne le même morceau `AMBER` : « distance × 2 → ajout × 2 ». Équation : `v = H₀ × d`. Titre : **Loi de Hubble-Lemaître**.
- **SFX :** `tick`, `lock_click`

### Beat 16 — Image finale
> En remontant le temps, tout se rapproche. Il y a presque quatorze milliards d'années, tout ce qu'on voit tenait dans un espace minuscule : c'est le Big Bang, début de l'expansion.

- **Visuel :** le film se rembobine, un compteur remonte jusqu'à 13,8 milliards d'années, et le quadrillage se resserre en un éclat. Puis il repart et remplit l'écran.
- **SFX :** `whoosh_soft`, `thud`, `chime_warm`
