# Épisode 3 — Comment fonctionne vraiment un LLM, l'IA derrière ChatGPT, Claude ou Gemini ?

Durée visée : moins de 2 minutes. La voix ci-dessous fait foi **au mot près**.
`mot{prononciation}` impose une prononciation ; à l'écran et dans les sous-titres, le texte reste normal.

**Un seul support visuel** : la phrase « Le chat boit du ___ », sa case vide et ses dix points. La conclusion ne la rejoue pas : elle montre les réponses de ChatGPT, Claude et Gemini qui s'écrivent.

**Prononciations** : « LLM » se dit d'un seul souffle, et « ChatGPT » commence par « ch », pas « tch ». Aux beats 7 et 11, « LLM » vient de la prise réussie du beat 3 : lancer `python episodes/ep03_llm/montage_voix.py` avant un rendu avec la vraie voix.

**Couleurs**
- `CYAN` : les mots déjà écrits, et leurs vecteurs
- `AMBER` : le mot deviné et les points des mots candidats
- `EMERALD` : la probabilité, la bonne réponse
- `CORAL` : l'erreur pendant l'entraînement

**Simplifications assumées** : les points 7, 2 et 1 sont inventés (« Disons que »). Les humains qui notent ensuite les réponses du LLM ne sont pas évoqués.

---

## ACTE 1 — L'accroche

### Beat 01 — La phrase à compléter
> Complète cette phrase : le chat boit du… quoi ? Du lait ! Tu viens de deviner le mot suivant, comme ChatGPT{chatte-gé-pé-té}.

- **Visuel :** la phrase `CYAN` bouge dès la frame 1, la case vide clignote. « café » et « jus » passent en gris, puis « lait » `AMBER` tombe dans la case. Une grande carte avec le logo de ChatGPT apparaît.
- **SFX :** `pop`, `tick`, `clack`

---

## ACTE 2 — L'idée, avec la même phrase

### Beat 02 — C'est quoi, un LLM ?
> Derrière ChatGPT{chatte-gé-pé-té}, Claude ou Gemini{gémini}, il y a un LLM, un grand modèle de langage. Il devine un mot, l'ajoute, et recommence.

- **Visuel :** trois cartes avec les logos de ChatGPT, Claude et Gemini se rejoignent dans une carte « LLM », elle-même dans un grand cadre « IA ». Puis « lait » devient `CYAN`, la case avance, et « dans », « la », « cuisine » tombent. Équation : deviner → ajouter → recommencer.
- **SFX :** `pop`, `clack`, `swish`

### Beat 03 — Répondre à une question
> Tu poses une question ? Le LLM devine le premier mot de la réponse, puis le suivant, jusqu'à la fin.

- **Visuel :** une bulle « Que boit le chat ? ». La même phrase s'écrit dessous, mot par mot : c'est la réponse.
- **SFX :** `pop`, `tick`

---

## ACTE 3 — La règle générale

### Beat 04 — Des points pour chaque mot
> Mais comment fait-il pour deviner ? Il regarde tous les mots déjà écrits, puis donne des points à chaque mot qui pourrait suivre.

- **Visuel :** un faisceau balaie les mots `CYAN`. Sous la phrase, des barres `AMBER` faites de petits blocs grandissent, encore sans chiffre.
- **SFX :** `whoosh_soft`, `tick`

### Beat 05 — Le tirage au sort
> Ensuite, il tire un mot au sort. Plus un mot a de points, plus il a de chances de sortir. Cette chance s'appelle sa probabilité : ses points, divisés par le total des points.

- **Visuel :** les blocs se mettent bout à bout en une bande. Un curseur y court et s'arrête sur la partie la plus longue. Équation : probabilité = points du mot / total des points.
- **SFX :** `swish`, `tick`, `pop`

### Beat 06 — D'où viennent les points
> Ces points viennent d'un calcul : chaque mot déjà écrit devient un vecteur, en gros une liste de nombres. Ces vecteurs sont combinés à des milliards de réglages internes.

- **Visuel :** chaque mot `CYAN` donne un vecteur, une colonne de nombres entre parenthèses. Les vecteurs traversent une grille de petits curseurs, et les points `AMBER` ressortent en dessous. Équation : mots → vecteurs → points.
- **SFX :** `swish`, `tick`, `pop`

### Beat 07 — L'entraînement
> Ces réglages se font pendant l'entraînement. Le LLM lit le début de milliards de phrases, et devine le mot suivant. À chaque erreur, on corrige un peu les réglages.

- **Visuel :** les curseurs sont déréglés. Le LLM propose « jus », puis « café » : `CORAL`. À chaque erreur les curseurs bougent, et des points passent vers « lait », qui finit en `EMERALD`.
- **SFX :** `thud`, `tick`, `lock_click`

---

## ACTE 4 — Application pas à pas et généralisation

### Beat 08 — Le calcul
> Reprends notre phrase. Disons que lait a sept points, café deux, et jus un seul. Sept points sur un total de dix : lait a soixante-dix pour cent de chances.

- **Visuel :** les blocs se comptent (7, 2, 1), puis s'alignent en une bande de dix. La part de « lait » s'allume. Équation : 7 + 2 + 1 = 10, puis 7/10 = 70 %.
- **SFX :** `tick`, `chime_warm`

### Beat 09 — Deux réponses différentes
> Au tirage, lait sort souvent, mais pas toujours : c'est pour ça que la même question peut donner deux réponses différentes.

- **Visuel :** le curseur court sur la bande (70 %, 20 %, 10 %) : lait, puis café. La même question donne deux réponses, l'une sous l'autre.
- **SFX :** `swish`, `tick`, `pop`

### Beat 10 — Changer un seul mot
> Maintenant, change un seul mot : le prof boit du… Les points bougent, et café passe en tête ! Chaque mot déjà écrit compte.

- **Visuel :** « chat » pivote et devient « prof ». Les blocs de « lait » déménagent vers « café ». Un trait relie chaque mot aux points. Équation : 8/10 = 80 %.
- **SFX :** `swish`, `clack`

### Beat 11 — Un vrai LLM
> Ici, on compare trois mots. Un vrai LLM{elle-elle-emme} en compare des dizaines de milliers, à chaque étape. Recette, traduction, poème : tout s'écrit comme ça.

- **Visuel :** trois barres, puis une forêt de barres et un compteur, avec la mention « et morceaux de mots ». Trois textes s'écrivent mot par mot.
- **SFX :** `whoosh_soft`, `tick`

### Beat 12 — Sous tes yeux
> Voilà pourquoi la réponse de ChatGPT{chatte-gé-pé-té}, Claude ou Gemini{gémini} s'affiche petit à petit : chaque mot est choisi sous tes yeux.

- **Visuel :** les trois fiches restent et deviennent les réponses de ChatGPT, Claude et Gemini : leur logo, et des lignes de mots qui s'écrivent. Puis les logos montent, et la phrase « Chaque mot est choisi sous tes yeux » s'écrit en grand, au rythme de la voix.
- **SFX :** `pop`, `tick`, `clack`, `chime_warm`
