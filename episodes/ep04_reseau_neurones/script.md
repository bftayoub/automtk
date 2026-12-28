# Épisode 4 — C'est quoi, un réseau de neurones ?

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : le réseau lui-même, en couches de taille quelconque (« ⋮ »). Pas d'histoire à côté, pas de petit réseau particulier présenté comme la règle.

**Ce qui a changé avant cette version** (à éviter dès le premier jet)

| Versions refusées | Version validée |
|---|---|
| un « 7 » de neuf pixels, avec des poids choisis pour l'exemple | l'architecture générale, sans nombres inventés |
| un neurone qui « compte des points » pour reconnaître un tigre | le vrai vocabulaire : poids, biais, activation, rétropropagation |
| des vidéos transformées en points verts et rouges | le réseau à l'écran dès la première phrase |
| trois perceptrons qui dessinent un triangle, « voilà un vrai réseau » | le perceptron à sa place : l'ancêtre |

**Couleurs**
- `CYAN` : les nombres qui circulent
- `AMBER` : les poids et les biais
- `EMERALD` : la bonne réponse
- `CORAL` : l'erreur

**Simplifications assumées**
- L'apprentissage montré est supervisé, dans un réseau entièrement connecté (« le modèle classique »). Les outils de traduction et de dialogue actuels y ajoutent d'autres mécanismes.
- La marche du perceptron ne permet pas la descente de gradient : l'entraînement montré vaut pour la rampe d'aujourd'hui.
- L'activation de la dernière couche est souvent différente de celle des couches cachées.
- Le compteur s'arrête à 405 milliards, la taille de Llama 3.1 405B, un réseau dont le nombre de poids est public.

---

## ACTE 1 — L'accroche

### Beat 01 — À quoi ça sert
> Reconnaître un visage, traduire un texte, répondre à une question : derrière, il y a un réseau de neurones. Voici comment il est construit.

- **Visuel :** trois cartes apparaissent l'une après l'autre : un visage (`visage.png`, le chat barbu choisi par l'utilisateur), une traduction, une question. Elles montent, et le même réseau se dessine derrière elles.
- **SFX :** `pop`, `whoosh_soft`

---

## ACTE 2 — L'architecture

### Beat 02 — Un grand calcul
> C'est un grand calcul : des nombres entrent d'un côté, une réponse sort de l'autre. Entre les deux, des neurones, rangés en couches.

- **Visuel :** le réseau est caché dans une boîte « calcul ». Des nombres `CYAN` entrent à gauche, une réponse `EMERALD` sort à droite. La boîte s'ouvre : des ronds, en colonnes.
- **SFX :** `swish`, `clack`

### Beat 03 — Les couches
> La couche d'entrée reçoit les données, comme les pixels d'une photo. La couche de sortie donne la réponse. Au milieu, ce sont les couches cachées.

- **Visuel :** les pixels de la photo descendent dans la couche d'entrée. Puis la couche de sortie, puis les couches cachées, chacune encadrée et nommée. Des « ⋮ » montrent que leur taille est libre.
- **SFX :** `pop`, `tick`

---

## ACTE 3 — Ce que calcule un neurone

### Beat 04 — Les poids
> Que fait un neurone ? Il reçoit les nombres de la couche précédente. Chacun arrive par un lien, et chaque lien a un poids : son importance.

- **Visuel :** zoom sur un neurone. Les nombres `x₁, x₂, … xₙ` arrivent par les liens, qui s'épaississent ou s'amincissent selon leur poids `AMBER`.
- **SFX :** `whoosh_soft`, `tick`

### Beat 05 — Le total et le biais
> Le neurone multiplie chaque nombre par son poids, puis additionne tout. Il ajoute un nombre à lui, le biais, qui relève ou abaisse le total.

- **Visuel :** chaque nombre rencontre son poids, les produits tombent dans le neurone et la jauge monte. Le biais `b` la relève, puis l'abaisse. Équation : `w₁x₁ + … + wₙxₙ + b`.
- **SFX :** `clack`, `pop`

### Beat 06 — Le perceptron
> Enfin, la fonction d'activation décide ce qu'il transmet. Dans le perceptron, l'ancêtre de ces réseaux, c'est un si le total est positif, zéro sinon.

- **Visuel :** le total entre dans une courbe en marche d'escalier : positif, il en sort 1 ; sinon, 0.
- **SFX :** `tick`, `lock_click`

### Beat 07 — L'activation aujourd'hui
> Aujourd'hui, on transmet souvent le total lui-même s'il est positif, et zéro sinon. Sans cette étape, toutes les couches se réduiraient à une seule.

- **Visuel :** la marche devient une rampe. Puis on retire l'activation : les couches s'écrasent en une seule. Équation : `w₂(w₁x) = (w₂w₁)x`.
- **SFX :** `swish`, `thud`

---

## ACTE 4 — Le réseau entier, puis l'entraînement

### Beat 08 — Le trajet complet
> Dans le modèle classique, chaque neurone envoie son résultat à toute la couche suivante. Et ainsi de suite, jusqu'à la sortie.

- **Visuel :** les couches se redéploient. Un neurone envoie son résultat à toute la couche suivante, puis une vague traverse le réseau jusqu'à la sortie.
- **SFX :** `swish`, `tick`

### Beat 09 — Des poids au hasard
> Mais au départ, les poids sont tirés au hasard, donc la réponse est fausse. Il faut entraîner le réseau.

- **Visuel :** les liens changent d'épaisseur au hasard. La photo du visage donne « chat » : `CORAL`.
- **SFX :** `tick`, `thud`

### Beat 10 — L'erreur
> On lui donne un exemple dont on connaît la réponse, et on mesure son erreur. Puis on remonte les couches, de la sortie vers l'entrée.

- **Visuel :** la bonne réponse se place à côté, la barre d'erreur se remplit. Une vague `CORAL` repart de la sortie vers l'entrée.
- **SFX :** `tick`, `whoosh_soft`

### Beat 11 — La rétropropagation
> Pour chaque poids et chaque biais, on calcule dans quel sens{sanse} le bouger pour que l'erreur baisse : c'est la rétropropagation.

- **Visuel :** au passage de la vague, un « + » ou un « − » se pose sur les liens.
- **SFX :** `tick`, `pop`

### Beat 12 — La descente de gradient
> On les bouge tous{tousse} d'un petit pas dans ce sens{sanse} : c'est la descente de gradient. Et on recommence, sur des millions d'exemples.

- **Visuel :** les liens s'ajustent pendant qu'une bille descend la courbe de l'erreur, pas à pas. La sortie passe à `EMERALD`.
- **SFX :** `tick`, `lock_click`

### Beat 13 — Toutes les tailles
> Le nombre de couches et de neurones change selon la tâche. Les plus grands réseaux ont des centaines de milliards de poids.

- **Visuel :** le réseau change plusieurs fois de forme, puis grandit jusqu'à déborder de l'écran. Un compteur de poids s'emballe.
- **SFX :** `whoosh_soft`

### Beat 14 — Image finale
> Mais le principe reste le même : multiplier, additionner, activer. Et tout ce que le réseau a appris est dans ses poids et ses biais.

- **Visuel :** un seul neurone refait ses trois gestes : multiplier, additionner, activer. Puis le réseau revient, tous ses poids et ses biais illuminés, sous les trois cartes du début.
- **SFX :** `clack`, `chime_warm`
